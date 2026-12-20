"""SDF ray-marched Apollo shots on the GPU. Writes clean frames to r3/NN.mp4; make.py draws the labels on top."""
import sys, math, subprocess, os
import torch, numpy as np
from cams import cam_for, sep_for, W, H, FOC
dev='cuda'; torch.set_grad_enabled(False)
_C={}
def V(*a):
    t=_C.get(a)
    if t is None: t=_C[a]=torch.tensor(a,dtype=torch.float32,device=dev)
    return t
def norm(v): return v/(v.norm(dim=-1,keepdim=True)+1e-9)
L=norm(V(.45,.7,.55))
# ---------- primitives (x is the long axis) ----------
def frust(p,x0,x1,r0,r1):
    h=(x1-x0)/2; q0=torch.sqrt(p[:,1]**2+p[:,2]**2+1e-9); q1=p[:,0]-(x0+x1)/2
    cax=q0-torch.minimum(q0,torch.where(q1<0,r0,r1)*torch.ones_like(q0)); cay=q1.abs()-h
    k2x,k2y=r1-r0,2*h
    f=(((r1-q0)*k2x+(h-q1)*k2y)/(k2x*k2x+k2y*k2y)).clamp(0,1)
    cbx=q0-r1+k2x*f; cby=q1-h+k2y*f
    s=torch.where((cbx<0)&(cay<0),-1.0,1.0)
    return s*torch.sqrt(torch.minimum(cax**2+cay**2,cbx**2+cby**2)+1e-12)
def octa(p,x0,x1,r):
    y,z=p[:,1].abs(),p[:,2].abs()
    d2=torch.maximum(torch.maximum(y,z),(y+z)*.7071)-r
    return torch.maximum(d2,(p[:,0]-(x0+x1)/2).abs()-(x1-x0)/2)-.03
def capsule(p,a,b,r):
    pa=p-a; ba=b-a; h=((pa*ba).sum(1)/(ba*ba).sum()).clamp(0,1)
    return (pa-ba*h[:,None]).norm(dim=1)-r
def sphere(p,c,r): return (p-c).norm(dim=1)-r
def box(p,c,s,rad=.02):
    q=(p-c).abs()-s+rad
    return q.clamp(min=0).norm(dim=1)+torch.minimum(q.max(dim=1).values,torch.zeros_like(q[:,0]))-rad
# materials: colour, metalness, gloss
MAT=[((.74,.76,.80),.75,60),((.93,.94,.96),.2,30),((.30,.32,.37),.8,40),((.45,.48,.55),.9,90),((.04,.07,.13),.9,200),
     ((.50,.52,.55),.55,30),((.92,.62,.16),.85,45),((.70,.73,.78),.8,80),((1.0,.36,.10),.3,40)]
SILVER,WHITE,DARK,CONE,GLASS,GREY,GOLD,TANK,HOT=range(9)
def parts(p,sc):
    out=[]   # (distance, material, tag)
    def add(d,m,tag): out.append((d,m,tag))
    kind=sc['kind']; sep=sc.get('sep',0.0)
    if kind in ('stack','tunnel','two'):
        if kind!='two':
            s=p.clone(); s[:,0]=s[:,0]+sep
            add(frust(s,-3,1,1.2,1.2),SILVER,'sm')
            for x in (-2.95,-2.6,.82): add(frust(s,x,x+.14,1.235,1.235),WHITE,'sm')
            add(frust(s,-3.5,-3,.55,.3),DARK,'sm'); add(frust(s,-4.3,-3.5,.95,.5),CONE,'sm')
            for a in range(4):
                t=a*math.pi/2+math.pi/4; cy,cz=math.cos(t),math.sin(t)
                add(box(s,V(-.6,cy*1.27,cz*1.27),V(.16,.1,.1)),GREY,'sm')
                for dx in (-.24,.24): add(capsule(s,V(-.6+dx,cy*1.33,cz*1.33),V(-.6+dx*1.7,cy*1.45,cz*1.45),.055),DARK,'sm')
            add(capsule(s,V(-3.2,.9,.6),V(-3.9,1.9,1.0),.03),GREY,'sm'); add(frust(s-V(-3.9,1.9,1.0),-.05,.05,.34,.34),WHITE,'sm')
            add(frust(p,1.05,2.55,1.2,.32),CONE,'cm'); add(frust(p,2.55,2.85,.3,.3),DARK,'cm')
            for z in (-.42,.42): add(box(p,V(1.62,.62,z*1.6),V(.13,.08,.12)),GLASS,'cm')
            add(box(p,V(1.55,0,.93),V(.2,.17,.06)),GLASS,'cm')
        m=p.clone(); m[:,0]=m[:,0]-(sc.get('lmx',0.0) if kind=='two' else sep)
        add(frust(m,3.0,3.3,.34,.34),DARK,'lm'); add(octa(m,3.3,4.45,.9),GREY,'lm'); add(octa(m,4.45,5.25,1.08),GOLD,'lm')
        add(frust(m,5.25,5.6,.3,.55),CONE,'lm')
        for z in (-.38,.38): add(box(m,V(3.34,.42,z),V(.09,.2,.2)),GLASS,'lm')
        add(box(m,V(3.9,.93,0),V(.34,.14,.34),.05),GREY,'lm')
        for s1 in (-1,1): add(box(m,V(3.85,.55,s1*.86),V(.3,.22,.14),.05),GREY,'lm')
        add(capsule(m,V(3.7,.9,.5),V(3.4,1.7,.8),.025),DARK,'lm'); add(frust(m-V(3.4,1.7,.8),-.04,.04,.24,.24),WHITE,'lm')
        for a in range(4):
            t=math.pi/4+a*math.pi/2; cy,cz=math.cos(t),math.sin(t)
            foot=V(6.0,cy*1.95,cz*1.95)
            add(capsule(m,V(4.8,cy*1.05,cz*1.05),foot,.075),GOLD,'lm')
            add(capsule(m,V(4.5,cy*1.0,cz*1.0),V(5.6,cy*1.62,cz*1.62),.04),GREY,'lm')
            add(box(m,foot+V(.07,0,0),V(.05,.27,.27),.04),SILVER,'lm')
    else:  # service module, cut open
        r=torch.sqrt(p[:,1]**2+p[:,2]**2+1e-9)
        shell=torch.maximum((r-1.2).abs()-.035,(p[:,0]+1).abs()-2)
        wedge=p[:,1]-p[:,2].abs()
        add(torch.maximum(shell,wedge*.7071),SILVER,'sm')
        for x in (-2.95,1.0): add(torch.maximum(torch.sqrt((r-1.215)**2+(p[:,0]-x)**2+1e-9)-.05,wedge*.7071),WHITE,'sm')
        add(frust(p,-3.5,-3,.55,.3),DARK,'sm'); add(frust(p,-4.3,-3.5,.95,.5),CONE,'sm'); add(frust(p,-3.04,-2.96,1.18,1.18),DARK,'sm')
        add(box(p,V(-1,-.55,0),V(2,.03,.8)),GREY,'sm')
        for n,(x,z) in enumerate([(-1.9,-.5),(-1.9,.5),(-.3,-.5),(-.3,.5)]):
            mat=HOT if (n==1 and sc.get('hot')) else TANK
            add(sphere(p,V(x,.1,z),.46),mat,'t2' if n==1 else 'sm')
            add(capsule(p,V(x,.56,z),V(x+.55,.72,z*.6),.035),GOLD if n%2 else GREY,'sm')
            add(capsule(p,V(x,-.36,z),V(x,-.55,z),.07),DARK,'sm')
        add(capsule(p,V(-2.7,.2,0),V(.8,.2,0),.05),GREY,'sm')
        if kind=='panel':
            q=p-V(-1,1.2+sc['off'],sc['off']*.7); c,s=math.cos(sc['ang']),math.sin(sc['ang'])
            q=torch.stack([q[:,0]*c+q[:,1]*s,-q[:,0]*s+q[:,1]*c,q[:,2]],1)+V(-1,1.2,0)
            rr=torch.sqrt(q[:,1]**2+q[:,2]**2+1e-9)
            d=torch.maximum(torch.maximum((rr-1.2).abs()-.035,(q[:,0]+1).abs()-2),(q[:,2].abs()-q[:,1])*.7071)
            add(d,SILVER,'p')
        else:
            add(frust(p,1.05,2.55,1.2,.32),CONE,'cm') if False else None
        if kind=='panel':
            add(frust(p,1.05,2.55,1.2,.32),CONE,'cm'); add(frust(p,2.55,2.85,.3,.3),DARK,'cm')
    return out
def bounds(sc):
    sep=sc.get('sep',0.0)
    if sc['kind']=='two': x=sc.get('lmx',0.0); return [(3.0+x,6.2+x,2.5)]
    if sc['kind'] in ('stack','tunnel'): return [(-4.5-sep,1.0-sep,2.3),(1.0,2.9,1.4),(3.0+sep,6.2+sep,2.5)]
    return None
def scene(p,sc):
    bs=bounds(sc)
    if bs is None: return torch.stack([d for d,_,_ in parts(p,sc)],1).min(1).values
    r=torch.sqrt(p[:,1]**2+p[:,2]**2+1e-9)
    bd=torch.stack([torch.maximum(r-rr,torch.maximum(x0-p[:,0],p[:,0]-x1)) for x0,x1,rr in bs],1).min(1).values
    out=bd+.12
    near=torch.nonzero(bd<.12).squeeze(1)
    if len(near): out[near]=torch.stack([d for d,_,_ in parts(p[near],sc)],1).min(1).values
    return out
def normals(p,sc,e=.002):
    k=V(1,-1,-1),V(-1,-1,1),V(-1,1,-1),V(1,1,1)
    return norm(sum(ki*scene(p+ki*e,sc)[:,None] for ki in k))
def vnoise(p):
    i=torch.floor(p); f=p-i; f=f*f*(3-2*f)
    def h(o):
        q=i+o; return torch.frac(torch.sin(q[:,0]*127.1+q[:,1]*311.7+q[:,2]*74.7)*43758.5453)
    c=[h(V(x,y,z)) for z in (0,1) for y in (0,1) for x in (0,1)]
    lerp=lambda a,b,t:a+(b-a)*t
    return lerp(lerp(lerp(c[0],c[1],f[:,0]),lerp(c[2],c[3],f[:,0]),f[:,1]),lerp(lerp(c[4],c[5],f[:,0]),lerp(c[6],c[7],f[:,0]),f[:,1]),f[:,2])
def sky(ro,rd,f,r,u):
    n=rd.shape[0]
    col=V(.004,.007,.018).repeat(n,1)+V(.010,.016,.034)*((rd*u).sum(1,keepdim=True)+.4).clamp(0,1)
    s=torch.floor(rd*420)
    h=torch.frac(torch.sin(s[:,0]*12.9898+s[:,1]*78.233+s[:,2]*37.719)*43758.5453)
    col=col+((h>.9975).float()*(h-.9975)*330)[:,None]
    # a large Earth below the frame, fixed to the view
    C=norm(f-u*1.62+r*.35)*100.0; R=83.0
    b=(rd*C).sum(1); disc=b*b-(C*C).sum()+R*R
    dist=torch.sqrt(((rd*b[:,None]-C)**2).sum(1)+1e-9)
    col=col+V(.12,.38,.85)*torch.exp(-((dist-R).clamp(min=0))/1.6)[:,None]*(b>0)[:,None]*.75
    hit=(disc>0)&(b>0)
    if hit.any():
        t=b[hit]-torch.sqrt(disc[hit]); pos=rd[hit]*t[:,None]-C; nr=norm(pos); q=nr*9
        land=vnoise(q*.9)*.65+vnoise(q*2.3)*.35; cl=vnoise(q*1.6+7)*.6+vnoise(q*5.5)*.4
        base=V(.015,.10,.27).repeat(len(t),1)
        m=((land-.56)*14).clamp(0,1)[:,None]; base=base*(1-m)+V(.09,.16,.07)*m
        c=((cl-.52)*4).clamp(0,1)[:,None]; base=base*(1-c)+V(.72,.76,.82)*c
        lit=((nr*L).sum(1)*.8+.45).clamp(.08,1)[:,None]
        rim=(1-(-(rd[hit]*nr).sum(1)).clamp(0,1))[:,None]**3
        col[hit]=base*lit*.75+V(.2,.5,1.0)*rim*.8
    return col
def env(d,u):
    up=(d*u).sum(1,keepdim=True)
    return V(.03,.04,.07)+V(.16,.30,.55)*(-up).clamp(0,1)+V(.20,.22,.28)*up.clamp(0,1)+((d*L).sum(1,keepdim=True).clamp(0,1)**14)*V(1.3,1.2,1.0)
def shade(p,rd,sc,u):
    pr=parts(p,sc); ds=torch.stack([d for d,_,_ in pr],1); idx=ds.argmin(1)
    mats=torch.tensor([m for _,m,_ in pr],device=dev)[idx]
    n=normals(p,sc)
    colt=torch.tensor([m[0] for m in MAT],device=dev)[mats]; metal=torch.tensor([m[1] for m in MAT],device=dev)[mats][:,None]
    gloss=torch.tensor([m[2] for m in MAT],device=dev)[mats]
    gold=(mats==GOLD)
    if gold.any():
        q=p[gold]*7; j=torch.stack([vnoise(q),vnoise(q+19),vnoise(q+41)],1)-.5; n[gold]=norm(n[gold]+j*.26)
    # panel seams on the silver skin
    sil=(mats==SILVER)
    if sil.any():
        q=p[sil]; ang=torch.atan2(q[:,2],q[:,1])
        seam=((torch.frac(q[:,0]*1.45)<.022)|(torch.frac(ang*12/6.2832)<.018)).float()[:,None]
        colt[sil]=colt[sil]*(1-.38*seam)*(0.93+.14*vnoise(q*3.1))[:,None]
    hi=sc.get('hi',())
    dim=torch.ones(len(p),1,device=dev); glow=torch.zeros(len(p),3,device=dev)
    if hi:
        names=[t for _,_,t in pr]; on=torch.tensor([t in hi for t in names],device=dev)[idx]
        colt=torch.where(on[:,None],colt*.68+V(1.0,.45,.08)*.32,colt); dim=torch.where(on[:,None],1.0,.34)
        rim=(1-(-(rd*n).sum(1)).clamp(0,1))[:,None]**2.5
        glow=torch.where(on[:,None],V(1.0,.5,.1)*(rim*1.1+.02),glow)
    # soft shadow
    sh=torch.ones(len(p),device=dev); t=torch.full((len(p),),.04,device=dev); o=p+n*.012
    for _ in range(16):
        d=scene(o+L*t[:,None],sc); sh=torch.minimum(sh,(11*d/t).clamp(0,1)); t=t+d.clamp(.06,.6)
    ao=torch.zeros(len(p),device=dev); w=1.0
    for k in (1,2,3,4):
        h=.07*k; ao+=w*(h-scene(p+n*h,sc)).clamp(min=0); w*=.62
    ao=(1-2.2*ao).clamp(.25,1)[:,None]
    nl=(n*L).sum(1).clamp(0,1); h=norm(L-rd); spec=((n*h).sum(1).clamp(0,1)**gloss)*(gloss+8)/60
    sun=V(1.22,1.15,1.04)
    diff=colt*(1-.55*metal)*(sun*(nl*sh)[:,None]+env(n,u)*.95*ao)
    refl=rd-2*(rd*n).sum(1,keepdim=True)*n
    fres=.25+.75*(1-(-(rd*n).sum(1)).clamp(0,1))[:,None]**4
    spc=(env(refl,u)*metal*(.55+fres)*ao+sun*(spec*sh)[:,None]*(.35+metal))*colt
    rimb=V(.15,.34,.7)*((1-(-(rd*n).sum(1)).clamp(0,1))**3)[:,None]*((-(n*u).sum(1,keepdim=True))*.5+.6).clamp(0,1)
    out=(diff+spc+rimb)*dim+glow
    out=torch.where((mats==HOT)[:,None],V(2.2,.6,.12),out)
    return out,mats,n
def trace(ro,rd,sc):
    n=rd.shape[0]; hit=torch.zeros(n,dtype=torch.bool,device=dev); tt=torch.zeros(n,device=dev)
    # bounding sphere
    c=V(sc.get('bx',.5),0.3,0); R=sc.get('br',7.6); oc=ro-c
    b=(rd*oc).sum(1); disc=b*b-(oc*oc).sum()+R*R
    idx=torch.nonzero(disc>0).squeeze(1); t=(-b[idx]-torch.sqrt(disc[idx])).clamp(min=0); tmax=-b[idx]+torch.sqrt(disc[idx])
    for _ in range(90):
        if len(idx)==0: break
        d=scene(ro+rd[idx]*t[:,None],sc)
        done=d<.0022
        if done.any(): hit[idx[done]]=True; tt[idx[done]]=t[done]
        keep=(~done)&(t<tmax)
        idx,t,tmax,d=idx[keep],t[keep],tmax[keep],d[keep]
        t=t+d*.92
    return hit,tt
def rays(px,py,cam):
    eye,R=cam
    return norm(R[0]*((px-W/2)/FOC)[:,None]+R[1]*((H/2-py)/FOC)[:,None]+R[2])
RW,RH=1280,720
YY,XX=torch.meshgrid((torch.arange(RH,device=dev,dtype=torch.float32)+.5)*H/RH,(torch.arange(RW,device=dev,dtype=torch.float32)+.5)*W/RW,indexing='ij')
def render(sc,cam):
    eye=V(*cam[0].tolist()); R=torch.tensor(cam[1],dtype=torch.float32,device=dev); cam=(eye,R)
    px,py=XX.reshape(-1),YY.reshape(-1); rd=rays(px,py,cam)
    img=sky(eye,rd,R[2],R[0],R[1]); ids=torch.full((RH*RW,),-1,device=dev,dtype=torch.long)
    hit,t=trace(eye,rd,sc); hi=torch.nonzero(hit).squeeze(1)
    for chunk in hi.split(350000):
        c,m,n=shade(eye+rd[chunk]*t[chunk][:,None],rd[chunk],sc,R[1]); img[chunk]=c; ids[chunk]=m
    g=ids.reshape(RH,RW); e=torch.zeros(RH,RW,dtype=torch.bool,device=dev)
    dx=g[:,1:]!=g[:,:-1]; dy=g[1:]!=g[:-1]
    e[:,1:]|=dx; e[:,:-1]|=dx; e[1:]|=dy; e[:-1]|=dy
    ei=torch.nonzero(e.reshape(-1)).squeeze(1)
    if len(ei):
        r2=rays(px[ei]+.45,py[ei]+.35,cam); c2=sky(eye,r2,R[2],R[0],R[1]); h2,t2=trace(eye,r2,sc)
        sel=torch.nonzero(h2).squeeze(1)
        if len(sel):
            c,_,_=shade(eye+r2[sel]*t2[sel][:,None],r2[sel],sc,R[1]); c2[sel]=c
        img[ei]=(img[ei]+c2)/2
    x=img.clamp(min=0)
    x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14)
    x=(x.clamp(0,1)**(1/2.2)).reshape(RH,RW,3).permute(2,0,1)[None]
    x=torch.nn.functional.interpolate(x,(H,W),mode='bicubic',align_corners=False).clamp(0,1)
    return (x[0].permute(1,2,0)*255).byte().cpu().numpy()
if __name__=='__main__':
    from make import V as VIS, SEG, START, FPS
    os.makedirs('r3',exist_ok=True)
    kinds=('two','stack','tank','panel','tunnel')
    if sys.argv[1:2]==['test']:
        from PIL import Image
        sheet=Image.new('RGB',(1920,1620))
        for n,i in enumerate([int(a) for a in sys.argv[2:]]):
            t=SEG[i]*.7; sc,cam=cam_for(VIS[i][0],VIS[i][1],t,SEG[i],START[i]-START[7])
            import time; a=time.time(); im=Image.fromarray(render(sc,cam)); print(i,round(time.time()-a,2),flush=True)
            sheet.paste(im.resize((960,540)),((n%2)*960,(n//2)*540))
        sheet.save('r3test.png')
    else:
        for i,(kind,arg,off) in enumerate(VIS):
            if sys.argv[2:] and str(i) not in sys.argv[2:]: continue
            if kind not in kinds or os.path.exists(f'r3/{i:02d}.done'): continue
            p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',f'r3/{i:02d}.mp4'],stdin=subprocess.PIPE)
            for k in range(int(round(SEG[i]*FPS))):
                t=k/FPS; sc,cam=cam_for(kind,arg,t,SEG[i],START[i]+t-START[7]); p.stdin.write(render(sc,cam).tobytes())
            p.stdin.close(); p.wait(); open(f'r3/{i:02d}.done','w').close(); print('shot',i,flush=True)
