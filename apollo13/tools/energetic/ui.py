"""Design system: one type family, hairlines, glass panels, glow, write-on animation. All labels and infographics."""
import os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1920,1080
INK=(236,242,250); DIM=(140,160,188); AMBER=(255,176,62); ICE=(104,214,255); ALERT=(255,82,66); BG=(5,9,18)
LOCAL=os.environ['LOCALAPPDATA'].replace('\\','/')+'/Microsoft/Windows/Fonts/'
F={}
def font(kind,size):
    k=(kind,size)
    if k not in F:
        if kind in ('num','numl'):
            p=LOCAL+('Rajdhani-Bold.ttf' if kind=='num' else 'Rajdhani-Light.ttf')
            if not os.path.exists(p): p='C:/Windows/Fonts/'+os.path.basename(p)
            F[k]=ImageFont.truetype(p,size)
        else:
            f=ImageFont.truetype('C:/Windows/Fonts/bahnschrift.ttf',size)
            f.set_variation_by_name({'head':'Bold Condensed','label':'SemiBold Condensed','body':'SemiLight Condensed','thin':'Light'}[kind])
            F[k]=f
    return F[k]
def cl(v): return max(0.0,min(1.0,v))
def out(v): return 1-(1-cl(v))**4
def inout(v): v=cl(v); return 4*v*v*v if v<.5 else 1-(-2*v+2)**3/2
def width(s,kind,size,track=0): return font(kind,size).getlength(s)+track*max(0,len(s)-1)
def type_(d,x,y,s,kind,size,col=INK,a=1.0,track=0,anchor='l',p=1.0,shadow=True):
    """tracked text; p<1 reveals letter by letter, each letter rising into place. y is the vertical centre."""
    if a<=0 or p<=0: return
    f=font(kind,size); w=width(s,kind,size,track)
    if anchor=='m': x-=w/2
    elif anchor=='r': x-=w
    n=len(s)
    for i,ch in enumerate(s):
        q=out(p*(n+5)/5-i/5)
        if q>0:
            al=int(255*cl(a*q)); yy=y+(1-q)*size*.35
            if shadow: d.text((x+2,yy+3),ch,font=f,fill=(0,0,0,int(al*.55)),anchor='lm')
            d.text((x,yy),ch,font=f,fill=col+(al,),anchor='lm')
        x+=f.getlength(ch)+track
def rule(d,x0,y,x1,col,a=1.0,w=3): 
    if x1!=x0 and a>0: d.line([(x0,y),(x1,y)],fill=col+(int(255*cl(a)),),width=w)
def glass(base,d,box,a=1.0,edge=ICE):
    """frosted panel: blurs what is behind it"""
    if a<=0: return
    x0,y0,x1,y1=[int(v) for v in box]
    if base is not None:
        x0c,y0c,x1c,y1c=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
        reg=base.crop((x0c,y0c,x1c,y1c)).filter(ImageFilter.GaussianBlur(16))
        reg=Image.blend(reg,Image.new('RGB',reg.size,(6,13,26)),.58)
        base.paste(Image.blend(base.crop((x0c,y0c,x1c,y1c)),reg,cl(a)),(x0c,y0c))
    d.rectangle([x0,y0,x1,y1],outline=(255,255,255,int(34*a)),width=1)
    c=18
    for px,py,dx,dy in [(x0,y0,1,1),(x1,y0,-1,1),(x0,y1,1,-1),(x1,y1,-1,-1)]:
        d.line([(px+dx*c,py),(px,py),(px,py+dy*c)],fill=edge+(int(230*a),),width=3)
def kicker(base,d,x,y,title,sub,t,col=AMBER,anchor='l'):
    """lower-third: accent bar grows, title writes on, small line under it"""
    if t<=0: return
    w=max(width(title,'head',66,1),width(sub or '','label',33,4))+48
    if anchor=='r': x-=w
    if anchor=='m': x-=w/2
    g=out(t*2.2); h=132 if sub else 86
    glass(base,d,[x,y,x+w*g,y+h],g,col)
    d.rectangle([x,y,x+6,y+h*g],fill=col+(255,))
    type_(d,x+24,y+44,title,'head',66,p=(t-.15)*1.4,track=1)
    if sub: type_(d,x+25,y+101,sub,'label',33,col,p=(t-.55)*1.5,track=4)
def title_card(d,y,title,sub,t,hold=1.0):
    if t<=0: return
    g=inout(t*1.3); spread=26-18*out(t*.8)
    type_(d,W/2,y,title,'head',190,track=spread,anchor='m',p=t*1.1)
    rule(d,W/2-520*g,y+125,W/2-90,AMBER,g,3); rule(d,W/2+90,y+125,W/2+520*g,AMBER,g,3)
    d.polygon([(W/2,y+112),(W/2+13,y+125),(W/2,y+138),(W/2-13,y+125)],fill=AMBER+(int(255*g),))
    type_(d,W/2,y+185,sub,'label',46,INK,track=10,anchor='m',p=(t-.6)*1.2)
def big_number(d,x,y,number,unit,caption,t,col=INK,anchor='m'):
    if t<=0: return
    a=out(t*3); nw=width(number,'num',230); uw=width(unit,'label',60,2)+(24 if unit else 0); total=nw+uw
    x0=x-total/2 if anchor=='m' else x
    type_(d,x0,y,number,'num',230,col,a)
    type_(d,x0+nw+24,y+42,unit,'label',60,AMBER,a,track=2)
    for n_ in range(10):
        m=n_*16; d.ellipse([x0-190+m,y-190+m*.8,x0+total+190-m,y+320-m*.8],fill=(2,5,12,int(19*a)))
    type_(d,x0,y,number,'num',230,col,a); type_(d,x0+nw+24,y+42,unit,'label',60,AMBER,a,track=2)
    g=inout(t*1.6); rule(d,x0,y+122,x0+total*g,AMBER,1,4)
    type_(d,x0,y+168,caption,'label',40,INK,track=7,p=(t-.4)*1.3)
def leader(base,d,p3,xy,title,sub,t,col=AMBER):
    """3D callout: pulsing target ring, elbow line draws out, then the label writes on"""
    if t<=0: return
    px,py=p3; x,y=xy
    w=max(width(title,'head',44,1),width(sub,'label',25,3))+36
    left=x+w/2<px
    sx=x+w+4 if left else x-4; sy=y+78; ex=sx+(60 if left else -60)
    q=out(t*2.6); pulse=(t*1.1)%1
    d.ellipse([px-9,py-9,px+9,py+9],fill=INK+(int(255*q),))
    for r,a in ((18,230),(18+34*pulse,int(200*(1-pulse)))):
        d.ellipse([px-r,py-r,px+r,py+r],outline=col+(int(a*q),),width=3)
    ux,uy=ex-px,sy-py; n=math.hypot(ux,uy) or 1; st=(px+ux/n*20,py+uy/n*20)
    k=out((t-.15)*2.4)
    a_=(st[0]+(ex-st[0])*min(1,k*1.4),st[1]+(sy-st[1])*min(1,k*1.4))
    d.line([st,a_],fill=INK+(int(200*q),),width=2)
    if k>.72:
        u=(k-.72)/.28; d.line([(ex,sy),(ex+(sx-ex)*u,sy)],fill=INK+(200,),width=2)
    if t>.45:
        glass(base,d,[x,y,x+w,y+92],out((t-.45)*3),col)
        type_(d,x+18,y+32,title,'head',44,p=(t-.5)*1.8,track=1)
        type_(d,x+19,y+70,sub,'label',25,col,p=(t-.75)*1.8,track=3)
def quote(d,y,text_,who,t):
    if t<=0: return
    a=out(t*2)
    type_(d,W/2-width(text_,'head',76,1)/2-58,y-8,'\u201c','num',150,AMBER,a)
    type_(d,W/2,y,text_,'head',76,anchor='m',p=t*.9,track=1)
    rule(d,W/2-150*a,y+62,W/2+150*a,AMBER,a,3)
    type_(d,W/2,y+102,who,'label',30,DIM,anchor='m',track=6,p=(t-1)*1.2)

# ---------- infographics ----------
_sp={}
def backdrop(t,tint=(14,34,64)):
    """deep blue field with a soft centre light, slowly drifting perspective grid and dust"""
    if tint not in _sp:
        yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
        r=np.sqrt(((xx-W/2)/(W*.62))**2+((yy-H*.46)/(H*.72))**2)
        g=np.clip(1-r,0,1)[...,None]**1.6
        _sp[tint]=Image.fromarray((np.array(BG,np.float32)+g*np.array(tint,np.float32)).astype(np.uint8))
    im=_sp[tint].copy(); d=ImageDraw.Draw(im,'RGBA'); hz=690
    for i in range(-16,17):
        d.line([(W/2+i*46,hz),(W/2+i*330,H)],fill=(90,150,220,26),width=2)
    for k in range(11):
        u=((k+t*.55)%11)/11; y=hz+(H-hz)*u*u
        d.line([(0,y),(W,y)],fill=(90,150,220,int(8+38*u)),width=2)
    r=random.Random(5)
    for _ in range(90):
        x,y,s,v=r.random()*W,r.random()*H,r.random()*2.4+.6,r.random()*14+4
        y=(y-t*v)%H
        d.ellipse([x,y,x+s,y+s],fill=(170,200,240,int(40+90*r.random())))
    return im
def glow_on(im,layer,strength=1.0):
    """add a blurred copy of a light layer (RGB on black) to the frame"""
    small=layer.resize((W//4,H//4),Image.BILINEAR)
    a=np.array(small.filter(ImageFilter.GaussianBlur(4)).resize((W,H),Image.BILINEAR),np.float32)
    b=np.array(small.filter(ImageFilter.GaussianBlur(14)).resize((W,H),Image.BILINEAR),np.float32)
    f=np.array(im,np.float32); g=np.clip((a*.9+b*.9)*strength,0,255)
    f=255-(255-f)*(255-g)/255
    res=Image.fromarray(f.astype(np.uint8))
    m=layer.convert('L').point(lambda v:min(255,v*3))
    res.paste(layer,(0,0),m)
    return res
def layer():
    im=Image.new('RGB',(W,H)); return im,ImageDraw.Draw(im)
def arc_ring(d,c,r,a0,a1,col,w): d.arc([c[0]-r,c[1]-r,c[0]+r,c[1]+r],a0,a1,fill=col,width=w)

def g_oxygen(t,L):
    im=backdrop(t); d=ImageDraw.Draw(im,'RGBA'); li,g=layer(); c=(960,520)
    v=1-inout((t-.15)/(L*.85))*.84; col=ALERT if v<.45 else ICE; a=out(t*2)
    for i in range(72):
        ang=math.radians(135+i*270/71); on=i/71<=v*a
        r0,r1=330,378 if i%6==0 else 366
        p0=(c[0]+math.cos(ang)*r0,c[1]+math.sin(ang)*r0); p1=(c[0]+math.cos(ang)*r1,c[1]+math.sin(ang)*r1)
        d.line([p0,p1],fill=(60,82,112,255),width=7)
        if on: g.line([p0,p1],fill=col,width=7)
    arc_ring(g,c,296,135,135+270*v*a,col,10); arc_ring(d,c,296,135,405,(60,82,112,160),2)
    for k,(rr,sp) in enumerate(((250,22),(420,-9))):
        for j in range(3): arc_ring(d,c,rr,t*sp+j*120,t*sp+j*120+46,(120,170,230,90),3)
    num=str(int(round(v*100)))
    type_(d,c[0]+14,c[1]-24,num,'num',250,INK,a,anchor='m')
    type_(d,c[0]+width(num,'num',250)/2+22,c[1]+16,'%','label',64,col,a)
    type_(d,c[0],c[1]+132,'OXYGEN','label',52,DIM,a,track=16,anchor='m')
    if v<.45 and int(t*3)%2==0:
        g.rectangle([c[0]-150,862,c[0]+150,866],fill=ALERT)
    type_(d,c[0],905,'TANK PRESSURE FALLING','label',34,col,a,track=9,anchor='m',p=(t-.4))
    return glow_on(im,li)

def _icon(g,d,kind,x,y,col,a):
    c=tuple(int(v*a) for v in col)
    if kind=='O2':
        for dx,dy,r in ((-20,8,26),(24,-14,18),(20,30,12)): g.ellipse([x+dx-r,y+dy-r,x+dx+r,y+dy+r],outline=c,width=5)
    elif kind=='CELL':
        for i in range(3): g.rounded_rectangle([x-40+i*30,y-34,x-20+i*30,y+34],5,outline=c,width=5)
    elif kind=='AIR':
        for i,dy in enumerate((-22,0,22)): g.line([(x-36+k*8,y+dy+math.sin(k*.9+i)*7) for k in range(10)],fill=c,width=5)
    elif kind=='POWER':
        g.polygon([(x+8,y-42),(x-24,y+6),(x-2,y+6),(x-10,y+42),(x+24,y-8),(x+2,y-8)],outline=c,width=5)
    elif kind=='WATER':
        g.line([(x,y-40),(x-24,y+6)],fill=c,width=5); g.line([(x,y-40),(x+24,y+6)],fill=c,width=5)
        g.arc([x-26,y-14,x+26,y+38],0,180,fill=c,width=5)
def g_flow(t,L):
    im=backdrop(t); d=ImageDraw.Draw(im,'RGBA'); li,g=layer()
    nodes={'O2':((360,540),'OXYGEN',ICE,0),'CELL':((900,540),'FUEL CELLS',AMBER,.6),
           'AIR':((1520,250),'AIR TO BREATHE',INK,1.2),'POWER':((1520,540),'ELECTRICITY',AMBER,1.6),'WATER':((1520,830),'WATER',ICE,2.0)}
    def bez(p0,p1,u):
        m=(p0[0]+p1[0])/2; q=1-u
        return tuple(q**3*p0[i]+3*q*q*u*(m,p0[1])[i]+3*q*u*u*(m,p1[1])[i]+u**3*p1[i] for i in (0,1))
    for a_,b_,at,col in (('O2','CELL',.35,ICE),('O2','AIR',.9,INK),('CELL','POWER',1.3,AMBER),('CELL','WATER',1.7,ICE)):
        p0=(nodes[a_][0][0]+(92 if b_!='AIR' else 30),nodes[a_][0][1]-(0 if b_!='AIR' else 90)); p1=(nodes[b_][0][0]-96,nodes[b_][0][1])
        k=inout((t-at)/.8)
        if k<=0: continue
        pts=[bez(p0,p1,k*i/50) for i in range(51)]
        d.line(pts,fill=(90,130,180,150),width=3)
        if k>=1:
            for j in range(7):
                u=(t*.42+j/7)%1; x,y=bez(p0,p1,u); r=3+3*math.sin(math.pi*u)
                g.ellipse([x-r,y-r,x+r,y+r],fill=col)
    for key,(c,name,col,at) in nodes.items():
        q=out((t-at)*2)
        if q<=0: continue
        r=88*q
        d.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],fill=(9,20,38,235))
        arc_ring(g,c,r,-90,-90+360*inout((t-at)*1.3),col,4)
        arc_ring(d,c,r+16,t*30+at*90,t*30+at*90+80,col+(140,),2)
        _icon(g,d,key,c[0],c[1],col,q)
        type_(d,c[0],c[1]+132,name,'label',34,INK,q,track=5,anchor='m',p=(t-at-.2)*1.6)
    type_(d,90,110,'ONE TANK FEEDS EVERYTHING','head',62,track=2,p=t*.8)
    rule(d,92,160,92+360*inout(t*.8),AMBER,1,4)
    return glow_on(im,li)

def g_three(t,L):
    im=backdrop(t,(34,18,30)); d=ImageDraw.Draw(im,'RGBA'); li,g=layer()
    type_(d,W/2,130,'LOSE ONE, LOSE ALL THREE','head',74,anchor='m',track=4,p=t*.9)
    for n,(name,key) in enumerate((('AIR','AIR'),('POWER','POWER'),('WATER','WATER'))):
        c=(480+n*480,540); at=.15+n*.25; q=out((t-at)*2)
        v=1-inout((t-.7-n*.3)/1.8)*.86; col=ALERT if v<.45 else ICE; R=175
        if q<=0: continue
        d.ellipse([c[0]-R,c[1]-R,c[0]+R,c[1]+R],fill=(8,18,34,235))
        # liquid level with a moving surface
        level=c[1]+R-2*R*v
        wave=[(c[0]-R+i*R/30,level+math.sin(i*.33+t*4+n)*9) for i in range(61)]
        liq=Image.new('L',(2*R,2*R),0); ld=ImageDraw.Draw(liq)
        ld.polygon([(x-c[0]+R,y-c[1]+R) for x,y in wave]+[(2*R,2*R),(0,2*R)],fill=255)
        mask=Image.new('L',(2*R,2*R),0); ImageDraw.Draw(mask).ellipse([10,10,2*R-10,2*R-10],fill=255)
        mask=Image.fromarray(np.minimum(np.array(liq),np.array(mask)))
        ramp=np.linspace(.95,.35,2*R)[:,None,None]*np.array(col,np.float32)[None,None,:]
        im.paste(Image.fromarray(np.repeat(ramp,2*R,1).astype(np.uint8)),(c[0]-R,c[1]-R),mask)
        d=ImageDraw.Draw(im,'RGBA')
        arc_ring(g,c,R+4,-90,-90+360*inout((t-at)*1.2),col,4)
        for i in range(48):
            ang=math.radians(i*7.5); d.line([(c[0]+math.cos(ang)*(R+18),c[1]+math.sin(ang)*(R+18)),(c[0]+math.cos(ang)*(R+28),c[1]+math.sin(ang)*(R+28))],fill=(150,180,220,int(90*q)),width=2)
        type_(d,c[0],c[1],f'{int(round(v*100))}%','num',104,INK,q,anchor='m')
        type_(d,c[0],c[1]+R+84,name,'label',46,INK,q,track=14,anchor='m')
    return glow_on(im,li,.9)

def g_crew(t,L):
    im=backdrop(t); d=ImageDraw.Draw(im,'RGBA'); li,g=layer()
    type_(d,W/2,140,'BUILT FOR TWO. NEEDED FOR THREE.','head',70,anchor='m',track=3,p=t*.9)
    for n in range(3):
        x=640+n*320; q=out((t-.2-n*.3)*2); col=ICE if n<2 else AMBER
        if q<=0: continue
        y=430+(1-q)*60
        g.ellipse([x-50,y-160,x+50,y-60],outline=col,width=5)
        g.arc([x-105,y-40,x+105,y+200],180,360,fill=col,width=5)
        g.line([(x-105,y+80),(x-105,y+130)],fill=col,width=5); g.line([(x+105,y+80),(x+105,y+130)],fill=col,width=5); g.line([(x-105,y+130),(x+105,y+130)],fill=col,width=5)
        type_(d,x,y+185,('SEAT 1','SEAT 2','NO SEAT')[n],'label',34,col,q,track=7,anchor='m')
    x0,x1,y=360,1560,800
    rule(d,x0,y,x1,(70,100,140),1,4)
    k=inout((t-.9)/(L-1.2))*4
    g.line([(x0,y),(x0+(x1-x0)*min(k,2)/4,y)],fill=ICE,width=8)
    if k>2: g.line([(x0+(x1-x0)/2,y),(x0+(x1-x0)*k/4,y)],fill=AMBER,width=8)
    for i in range(5):
        x=x0+(x1-x0)*i/4; d.line([(x,y-16),(x,y+16)],fill=(150,180,220,200),width=3)
        if i: type_(d,x-150,y+56,f'DAY {i}','label',32,INK if k>=i-.5 else DIM,track=5,anchor='m')
    type_(d,x0+(x1-x0)/4,y-44,'WHAT IT WAS BUILT FOR','label',26,ICE,out(t-1),track=5,anchor='m')
    type_(d,x0+(x1-x0)*3/4,y-44,'WHAT THEY NEEDED','label',26,AMBER,out(k-2),track=5,anchor='m')
    return glow_on(im,li)

def _globe(R,kind):
    if (R,kind) not in _sp:
        rng=np.random.default_rng(8 if kind=='earth' else 3)
        def noise(n):
            a=Image.fromarray((rng.random((n,n))*255).astype(np.uint8)).resize((2*R,2*R),Image.BICUBIC)
            return np.array(a,np.float32)/255
        yy,xx=np.mgrid[0:2*R,0:2*R].astype(np.float32); nx=(xx-R)/R; ny=(yy-R)/R
        r2=nx*nx+ny*ny; nz=np.sqrt(np.clip(1-r2,0,1)); light=np.clip(nx*-.45+ny*-.5+nz*.74,0,1)
        if kind=='earth':
            land=noise(9)*.6+noise(23)*.4; cloud=noise(14)*.5+noise(48)*.5
            col=np.zeros((2*R,2*R,3),np.float32)+np.array((24,88,170),np.float32)
            col[land>.57]=(62,118,66); col+=np.clip((cloud-.53)*5,0,1)[...,None]*(np.array((235,240,250))-col)
            col*= (light*.95+.08)[...,None]; col+=((1-nz)**3)[...,None]*np.array((70,160,255))*.9
        else:
            m=noise(8)*.5+noise(26)*.3+noise(90)*.2
            col=(m*210+40)[...,None]*np.array((1.0,.99,.96))
            for _ in range(70):
                cx,cy,cr=rng.random()*2*R,rng.random()*2*R,rng.random()**2*R*.17+2
                dd=np.sqrt((xx-cx)**2+(yy-cy)**2)/cr
                col*=(1-.28*np.clip(1-dd,0,1)+.22*np.clip(1-np.abs(dd-1.05)*5,0,1))[...,None]
            col*=(light*.95+.05)[...,None]
        alpha=np.clip((1-np.sqrt(r2))*R,0,1)*255
        _sp[(R,kind)]=Image.fromarray(np.dstack([np.clip(col,0,255),alpha]).astype(np.uint8),'RGBA')
    return _sp[(R,kind)]
def g_map(t,L):
    im=backdrop(t,(10,22,48)); li,g=layer()
    E=(420,600); M=(1520,500)
    for c,R,k in ((E,170,'earth'),(M,95,'moon')):
        sp=_globe(R,k); im.paste(sp,(c[0]-R,c[1]-R),sp)
    d=ImageDraw.Draw(im,'RGBA')
    def bez(a,b,c,e,u): return tuple((1-u)**3*a[j]+3*(1-u)**2*u*b[j]+3*(1-u)*u*u*c[j]+u**3*e[j] for j in (0,1))
    go=[bez((520,455),(850,230),(1380,720),(1610,590),u/90) for u in range(91)]
    back=[bez((1610,590),(1860,430),(1690,250),(1470,370),u/60) for u in range(61)]+[bez((1470,370),(1130,560),(880,860),(520,730),u/90) for u in range(91)]
    for i in range(0,len(back)-2,4): d.line(back[i:i+2],fill=(110,150,200,110),width=3)
    k0=inout(t/1.3); n0=max(2,int(len(go)*k0)); g.line(go[:n0],fill=AMBER,width=5)
    k1=inout((t-1.3)/(L-1.6)); n1=int(len(back)*k1)
    if n1>1: g.line(back[:n1],fill=ICE,width=6)
    head=back[max(0,n1-1)] if n1>1 else go[n0-1]
    for r in (12,22+(t*30)%34): g.ellipse([head[0]-r,head[1]-r,head[0]+r,head[1]+r],outline=INK,width=4)
    im=glow_on(im,li); d=ImageDraw.Draw(im,'RGBA')
    type_(d,E[0],E[1]+230,'EARTH','label',40,INK,1,track=12,anchor='m')
    type_(d,M[0],M[1]+165,'MOON','label',40,INK,1,track=12,anchor='m')
    type_(d,90,110,'THE WAY HOME GOES AROUND THE MOON','head',62,track=2,p=t*.8)
    rule(d,92,160,92+360*inout(t*.8),AMBER,1,4)
    type_(d,92,205,'FREE-RETURN PATH  \u2022  NOT TO SCALE','label',28,DIM,track=6,p=(t-.8))
    return im

def hud(base,d,x,y,rows,a):
    if a<=0: return
    glass(base,d,[x,y,x+430,y+286],a)
    type_(d,x+22,y+30,'MISSION STATUS','label',24,ICE,a,track=7)
    rule(d,x+22,y+52,x+408,(90,130,180),a,1)
    for n,(k,v,col,frac) in enumerate(rows):
        yy=y+84+n*52
        type_(d,x+22,yy,k,'label',24,DIM,a,track=4)
        type_(d,x+408,yy,v,'num',38,col,a,anchor='r')
        rule(d,x+22,yy+24,x+408,(50,72,102),a,2); rule(d,x+22,yy+24,x+22+386*cl(frac),col,a*.9,2)
    type_(d,x+408,y+306,'approximate values','body',22,DIM,a,anchor='r')
