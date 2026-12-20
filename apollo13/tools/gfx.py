import numpy as np, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1920,1080
ORANGE=(245,124,31); CYAN=(95,227,255); WHITE=(255,255,255); RED=(255,72,56); AMBER=(255,190,90)
F={}
def font(n,s):
    if (n,s) not in F: F[n,s]=ImageFont.truetype(f'C:/Windows/Fonts/{n}.ttf',s)
    return F[n,s]
def cl(v): return max(0.0,min(1.0,v))
def ease(v): return 1-(1-cl(v))**3
def text(d,xy,s,sz,a=1,f='arialbd',col=WHITE,anchor='mm',stroke=None):
    a=int(255*cl(a)); st=max(2,sz//16) if stroke is None else stroke
    d.text(xy,s,font=font(f,sz),fill=col+(a,),anchor=anchor,stroke_width=st,stroke_fill=(0,0,0,int(a*.75)))
def chip(d,x,y,s,p,sz=40,col=ORANGE,center=False):
    p=ease(p)
    if p<=0: return
    w=font('arialbi',sz).getlength(s)+52
    if center: x-=w/2
    d.rectangle([x,y,x+w*p,y+sz+30],fill=col+(235,)); d.rectangle([x,y,x+8,y+sz+30],fill=WHITE+(255,))
    if p>.6: text(d,(x+30,y+(sz+30)/2),s,sz,(p-.6)*2.5,'arialbi',anchor='lm',stroke=0)
def panel(d,box,a,outline=CYAN):
    d.rounded_rectangle(box,14,fill=(8,18,34,int(215*a)),outline=outline+(int(200*a),),width=3)

# ---------- low-poly 3D ----------
rnd=random.Random(7)
L3=np.array((.45,.7,.55)); L3=L3/np.linalg.norm(L3)
STARS=[(rnd.random()*W,rnd.random()*H,rnd.random()) for _ in range(420)]
def face(M,v,c,tag=''): M.append((np.array(v,float),c,tag))
def frust(M,x0,x1,r0,r1,c,n=18,tag='',cap=True,arc=(0,1),oy=0,oz=0):
    ring=lambda x,r:[(x,oy+r*math.cos(2*math.pi*(arc[0]+(arc[1]-arc[0])*i/n)),oz+r*math.sin(2*math.pi*(arc[0]+(arc[1]-arc[0])*i/n))) for i in range(n+1)]
    a,b=ring(x0,r0),ring(x1,r1)
    for i in range(n): face(M,[a[i],a[i+1],b[i+1],b[i]],c,tag)
    if cap and arc==(0,1):
        face(M,a[:-1][::-1],tuple(int(k*.55) for k in c),tag); face(M,b[:-1],tuple(int(k*.55) for k in c),tag)
def box(M,cx,cy,cz,sx,sy,sz,c,tag=''):
    x0,x1,y0,y1,z0,z1=cx-sx/2,cx+sx/2,cy-sy/2,cy+sy/2,cz-sz/2,cz+sz/2
    for q in ([(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),(x1,y0,z0)],[(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],
              [(x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0)],[(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),(x1,y0,z1)],
              [(x0,y1,z0),(x0,y1,z1),(x1,y1,z1),(x1,y1,z0)],[(x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1)]): face(M,q,c,tag)
def sphere(M,c0,r,c,tag='',n=10,m=14):
    p=lambda i,j:(c0[0]+r*math.cos(math.pi*i/n),c0[1]+r*math.sin(math.pi*i/n)*math.cos(2*math.pi*j/m),c0[2]+r*math.sin(math.pi*i/n)*math.sin(2*math.pi*j/m))
    for i in range(n):
        for j in range(m): face(M,[p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)],c,tag)
SILVER=(196,203,212); GOLD=(206,150,54); GREY=(168,174,182); DARK=(74,80,92)
def service(M,dx=0,cut=False,tag='sm'):
    arc=(.17,.83) if cut else (0,1)   # cut: the side facing +y is left open
    arc=(.0,1.0) if not cut else (.125,.875)
    if cut:
        frust(M,-3+dx,1+dx,1.2,1.2,SILVER,20,tag,False,arc)
        for x in (-3+dx,1+dx): frust(M,x,x+.08,1.2,1.2,(225,228,232),24,tag,False)
    else:
        frust(M,-3+dx,1+dx,1.2,1.2,SILVER,24,tag)
    for x in (-2.95,-2.6):
        frust(M,x+dx,x+.12+dx,1.23,1.23,(232,235,240),24,tag,False,arc)
    frust(M,-3.5+dx,-3+dx,.55,.3,DARK,16,tag)
    frust(M,-4.3+dx,-3.5+dx,.95,.5,(128,134,146),18,tag)
def command(M,dx=0,tag='cm'):
    frust(M,1.05+dx,2.55+dx,1.2,.3,(150,158,172),24,tag)
    frust(M,2.55+dx,2.85+dx,.3,.3,DARK,14,tag)
    box(M,1.7+dx,.0,.9,.28,.22,.08,(40,60,90),tag)
def lander(M,dx=0,tag='lm'):
    frust(M,3.0+dx,3.3+dx,.34,.34,DARK,14,tag)
    frust(M,3.3+dx,4.45+dx,.85,.95,GREY,8,tag)
    frust(M,4.45+dx,5.25+dx,1.1,1.1,GOLD,8,tag)
    frust(M,5.25+dx,5.55+dx,.35,.55,DARK,12,tag)
    for a in range(4):
        t=math.pi/4+a*math.pi/2; cy,cz=math.cos(t),math.sin(t)
        for k in range(9):
            u=k/8; box(M,4.7+dx+1.25*u,cy*(1.0+.85*u),cz*(1.0+.85*u),.2,.13,.13,GOLD,tag)
        box(M,6.02+dx,cy*1.9,cz*1.9,.08,.46,.46,SILVER,tag)
    for s in (-1,1): box(M,3.85+dx,.55,s*.62,.3,.3,.3,(40,60,90),tag)
def camera(az,el,dist,tgt):
    az,el=math.radians(az),math.radians(el); tgt=np.array(tgt,float)
    eye=tgt+dist*np.array((math.cos(el)*math.sin(az),math.sin(el),math.cos(el)*math.cos(az)))
    f=tgt-eye; f/=np.linalg.norm(f); r=np.cross(f,(0,1,0)); r/=np.linalg.norm(r); u=np.cross(r,f)
    return eye,np.stack([r,u,f])
FOC=1650
def proj(p,cam,S=1):
    eye,R=cam; q=(np.asarray(p,float)-eye)@R.T
    return np.stack([W*S/2+FOC*S*q[:,0]/q[:,2],H*S/2-FOC*S*q[:,1]/q[:,2]],1),q[:,2]
def render(M,cam,hi=(),S=2):
    im=Image.new('RGB',(W*S,H*S),(5,9,20)); d=ImageDraw.Draw(im)
    for x,y,b in STARS: d.ellipse([x*S,y*S,x*S+1+b*4,y*S+1+b*4],fill=(int(90+140*b),)*3)
    vis=[]; eye=cam[0]
    for v,c,tag in M:
        xy,z=proj(v,cam,S)
        if z.min()<.5: continue
        n=np.cross(v[1]-v[0],v[2]-v[0]); ln=np.linalg.norm(n)
        if ln<1e-9: n=np.cross(v[2]-v[0],v[-1]-v[0]); ln=np.linalg.norm(n) or 1
        n=n/ln
        if n@(eye-v.mean(0))<0: n=-n
        sh=.3+.82*max(0,n@L3)
        if hi:
            if tag in hi: c=tuple(int(k*.45+o*.55) for k,o in zip(c,ORANGE))
            else: sh*=.6
        vis.append((z.mean(),[tuple(p) for p in xy],tuple(int(min(255,k*sh)) for k in c)))
    for _,poly,col in sorted(vis,key=lambda a:-a[0]): d.polygon(poly,fill=col,outline=col)
    return im.resize((W,H),Image.LANCZOS)
def callout(d,cam,p3,xy,title,sub,a):
    if a<=0: return
    a=ease(a); p,_=proj([p3],cam); px,py=p[0]; x,y=xy
    w=max(font('arialbd',40).getlength(title),font('arialbd',28).getlength(sub))+48
    d.rounded_rectangle([x,y,x+w,y+112],12,fill=(14,22,36,int(225*a)))
    d.text((x+24,y+16),title,font=font('arialbd',40),fill=WHITE+(int(255*a),))
    d.text((x+24,y+68),sub,font=font('arialbd',28),fill=AMBER+(int(255*a),))
    sx=x+w if px>x+w else (x if px<x else x+w/2); sy=y+112 if py>y+112 else (y if py<y else y+56)
    ex,ey=sx+(px-sx)*a,sy+(py-sy)*a
    d.line([sx,sy,ex,ey],fill=AMBER+(int(255*a),),width=5)
    d.ellipse([ex-11,ey-11,ex+11,ey+11],fill=WHITE+(int(255*a),),outline=ORANGE+(int(255*a),),width=4)
