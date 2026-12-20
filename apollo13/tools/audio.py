import numpy as np, subprocess, wave
from make import *
SR=48000; N=int(TOTAL*SR)+SR
def load(f,ss=0,t=None):
    cmd=['ffmpeg','-v','error','-ss',str(ss),'-i',f]+(['-t',str(t)] if t else [])+['-f','f32le','-ac','2','-ar',str(SR),'-']
    return np.frombuffer(subprocess.check_output(cmd),np.float32).reshape(-1,2).copy()
def place(bus,a,at):
    i=int(at*SR); j=min(N,i+len(a))
    if j>i: bus[i:j]+=a[:j-i]
def fade(a,fi,fo):
    n=int(fi*SR); m=int(fo*SR)
    if n: a[:n]*=np.linspace(0,1,n)[:,None]
    if m: a[-m:]*=np.linspace(1,0,m)[:,None]
    return a
def rms(a): return float(np.sqrt((a**2).mean())+1e-9)
def level(a,db): return a*(10**(db/20)/rms(a))
voice=np.zeros((N,2),np.float32); music=np.zeros((N,2),np.float32); fx=np.zeros((N,2),np.float32)
for i in range(len(lines)):
    place(voice,level(load(f'vo/{i:02d}.mp3'),-18),START[i]+PRE.get(i,0)+.15)
# one continuous quiet bed, about 15 dB under the voice, like the reference channel
bed=load(ROOT+'music/M1.mp3',0,TOTAL); place(music,fade(level(bed,-33),1.5,3.0),0)
rng=np.random.default_rng(3)
def T(d): return np.arange(int(d*SR))/SR
def stereo(x): return np.stack([x,x],1).astype(np.float32)
def whoosh(d=.7):
    t=T(d); n=rng.standard_normal(len(t))
    k=np.ones(24)/24; n=np.convolve(n,k,'same')*3
    return stereo(n*np.sin(np.pi*t/d)**3*.12)
def boom(d=2.6):
    t=T(d); f=62*np.exp(-t*.9)+28
    x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*1.7)*.6
    n=np.convolve(rng.standard_normal(len(t)),np.ones(60)/60,'same')*np.exp(-t*3.5)*1.6
    return stereo(x+n)
def beep(d=.16,f=880):
    t=T(d); return fade(stereo(np.sin(2*np.pi*f*t)*.07),.01,.03)
def hum(d):
    t=T(d); x=.03*np.sin(2*np.pi*58*t)+.018*np.sin(2*np.pi*116*t)+np.convolve(rng.standard_normal(len(t)),np.ones(200)/200,'same')*.2
    return fade(stereo(x),.5,.3)
def spark():
    t=T(.6); g=(rng.random(len(t))>.993).astype(float); x=np.convolve(g,rng.standard_normal(200)*np.exp(-np.arange(200)/40),'same')*.18
    return stereo(x)
def sfx(n,at,db,maxlen=None,lead=True):
    x=load(ROOT+f'sfx/{n}.mp3')
    if maxlen: x=fade(x[:int(maxlen*SR)],0,min(.5,maxlen/3))
    pk=np.abs(x).max()+1e-9; x*=10**(db/20)/pk
    if lead: at-=np.argmax(np.abs(x).max(1))/SR   # the loudest moment lands on the event
    if at<0: x=x[int(-at*SR):]; at=0
    place(fx,x,at)
for i in (2,4,7,22,23,24,26,30): sfx(1492,START[i]+.05,-17)
sfx(1143,START[4]+SEG[4]*.55,-11)
sfx(1143,START[25]+.05,-14)
sfx(1005,START[1]+.3,-23,2.5,lead=False)
sfx(2544,START[12]+.3,-20)
sfx(2585,START[14]+.35,-13)
sfx(498,START[16]+.55,-11)
sfx(1687,START[16]+PRE[16]+.05,-5)
sfx(1005,START[18]+.2,-21,3.0,lead=False)
sfx(2544,START[19]+.15,-17)
sfx(788,START[32]+.3,-12,SEG[32])
for i,(kind,arg,off) in enumerate(V):
    if kind=='clip':
        x=load(clip(arg),off,SEG[i])
        if len(x) and rms(x)>1e-4: place(fx,fade(level(x,-38),.2,.3),START[i])
# duck music a little under speech
env=np.convolve(np.abs(voice[::480,0]),np.ones(40)/40,'same'); env=np.clip(env/0.04,0,1)
env=np.interp(np.arange(N),np.arange(len(env))*480,env)
music*=(1-.3*env)[:,None]
mix=voice+music+fx
mix=np.clip(mix,-1,1)[:int(TOTAL*SR)]
with wave.open('raw.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i','raw.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','mix.wav'],check=True)
print('audio ok',TOTAL)
