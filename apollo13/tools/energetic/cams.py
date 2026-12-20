import math, numpy as np
W,H,FOC=1920,1080,1650
def cl(v): return max(0.0,min(1.0,v))
def sm(v): v=cl(v); return v*v*(3-2*v)
def camera(az,el,dist,tgt):
    az,el=math.radians(az),math.radians(el); tgt=np.array(tgt,float)
    eye=tgt+dist*np.array((math.cos(el)*math.sin(az),math.sin(el),math.cos(el)*math.cos(az)))
    f=tgt-eye; f/=np.linalg.norm(f); r=np.cross(f,(0,1,0)); r/=np.linalg.norm(r); u=np.cross(r,f)
    return eye,np.stack([r,u,f])
def sep_for(T): return sm((T-.3)/2.2)*.9
def mix(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
def cam_for(kind,arg,t,L,T):
    k=cl(t/L)
    if kind=='two':
        return {'kind':'two','lmx':-4.4,'bx':.3,'br':4.2}, camera(-48+62*sm(k),20-8*k,8.4-1.4*sm(k),(.1,0,0))
    if kind=='stack':
        sep=sep_for(T)
        sc={'kind':'stack','sep':sep,'hi':{0:(),1:('cm',),2:('sm',),3:('lm',)}[arg],'br':8.6}
        # whole ship first, then the camera travels to each part
        views={0:(34,14,14.5,(.6,0,0)),1:(46,20,9.0,(1.6,0,0)),2:(-30,24,10.5,(-1.9,0,0)),3:(52,14,9.2,(5.2,0,0))}
        a=views[max(0,arg-1)] if arg else (12,8,16.5,(.6,0,0)); b=views[arg]
        u=sm(t/1.5)
        az=a[0]+(b[0]-a[0])*u+5*t; el=a[1]+(b[1]-a[1])*u; d=a[2]+(b[2]-a[2])*u-.18*t; tg=mix(a[3],b[3],u)
        return sc, camera(az,el,d,tg)
    if kind=='tank':
        return {'kind':'tank','hot':t>L*.45,'bx':-1.6,'br':4.4}, camera(34-44*sm(k),50-6*k,9.6-3.0*sm(k),(-1.3,0,0))
    if kind=='panel':
        return {'kind':'panel','off':t*.22,'ang':t*.9,'bx':-1,'br':6.5}, camera(4+34*sm(k),30-6*k,11+1.6*k,(-.6,.7,0))
    if kind=='tunnel':
        return {'kind':'tunnel','sep':0.0,'hi':('lm',) if k>.5 else ('cm','lm'),'br':8.0}, camera(30-30*sm(k),14-4*k,12.5-3*sm(k),(1.6+1.2*sm(k),0,0))
    raise ValueError(kind)
