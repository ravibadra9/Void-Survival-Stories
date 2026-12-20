"""Energetic cut: timing, shots, overlays. usage: ed.py r3 | ed.py test | ed.py segs | ed.py audio"""
import os,sys,json,math,subprocess,random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
HERE=os.path.dirname(os.path.abspath(__file__)).replace('\\','/')
sys.path.insert(0,HERE)
import ui
from cams import cam_for,W,H,FOC
ROOT=os.path.dirname(os.path.dirname(HERE))+'/'
Z=ROOT+'sources/ai-clips/'; VOICE=ROOT+'sources/voice-final/'; BUILD=ROOT+'build/'; FPS=24
os.makedirs(BUILD,exist_ok=True)
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],text=True))
def clip(n): return Z+[f for f in os.listdir(Z) if f.startswith(n+'_') and f.endswith('.mp4')][0]
N=25
VO=[dur(VOICE+f'{i:02d}.mp3') for i in range(N)]
SEG=[round((VO[i]+.3)*FPS)/FPS for i in range(N)]
SEG[13]+=.5; SEG[16]+=.4; SEG[24]+=1.4
START=[sum(SEG[:i]) for i in range(N)]; TOTAL=sum(SEG)
# each line is one or two shots: (kind, source, offset, share of the line)
S=[[('clip','C08',0,1)],[('clip','C07',.3,1)],[('img','N1',0,1)],[('r3','two',0,1)],[('adapter','',0,1)],
 [('launch','',0,1)],[('names','',0,1)],[('r3','stack',1,1)],[('r3','stack',2,1)],[('r3','stack',3,1)],
 [('img','N2',0,1)],[('r3','tank',0,1)],[('clip','C04',0,1)],[('clip','C05',0,.45),('clip','C06',2.5,.55)],
 [('r3','tank',1,.55),('clip','C07',.7,.45)],[('r3','panel',0,1)],[('clip','C02',1.0,.45),('photo','S70-34902',0,.55)],
 [('clip','C09',.5,.5),('clip','C08',3.5,.5)],[('o2','',0,.42),('flow','',0,.58)],[('three','',0,1)],
 [('clip','C10',0,.55),('clip','C14',0,.45)],[('clip','C11',0,.5),('clip','C12',3.0,.5)],[('img','N3',0,1)],[('map','',0,1)],[('clip','C15',2.2,1)]]
assert len(S)==N
def shots(i):
    """[(kind,src,off,start_in_line,length)]"""
    out=[]; a=0.0
    for k,(kind,src,off,share) in enumerate(S[i]):
        L=SEG[i]*share if k<len(S[i])-1 else SEG[i]-a
        out.append((kind,src,off,a,L)); a+=L
    return out
def r3name(i,k): return BUILD+f'r3/{i:02d}_{k}.mp4'
T3=START[7]

_DARK=[int(255*(v/255)**1.32) for v in range(256)]*3
class Video:
    def __init__(s,f,off,L,size=(W,H),stretch=True):
        r=max(1.0,(L+.1)/(dur(f)-off)) if stretch else 1.0; s.size=size
        s.p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(off),'-i',f,'-vf',f'setpts={r}*(PTS-STARTPTS),fps={FPS},scale={size[0]}:{size[1]}:flags=lanczos,tpad=stop_mode=clone:stop_duration=4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        s.n=-1; s.im=None
    def at(s,t):
        k=int(round(t*FPS)); w,h=s.size
        while s.n<k:
            raw=s.p.stdout.read(w*h*3)
            if len(raw)<w*h*3: break
            s.n+=1; s.im=Image.frombytes('RGB',(w,h),raw)
        return s.im
    def close(s): s.p.kill()

_img={}
def still(path):
    if path not in _img: _img[path]=Image.open(path).convert('RGB')
    return _img[path]
def cover(im,z=1.0,cx=.5,cy=.5):
    r=max(W/im.width,H/im.height)*z; w,h=W/r,H/r
    x=ui.cl((cx*im.width-w/2)/(im.width-w) if im.width>w+1 else 0)*max(0,im.width-w); y=ui.cl((cy*im.height-h/2)/(im.height-h) if im.height>h+1 else 0)*max(0,im.height-h)
    return im.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h))
def framed(src,k,maxw=1500,maxh=900):
    bg=ImageEnhance.Brightness(cover(src,1.2).filter(ImageFilter.GaussianBlur(30))).enhance(.32)
    r=min(maxw/src.width,maxh/src.height)*(1+.07*k); w,h=int(src.width*r),int(src.height*r)
    x,y=(W-w)//2,(H-h)//2
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).rectangle([x-4,y+14,x+w+4,y+h+30],fill=170)
    bg.paste((0,0,0),(0,0),sh.filter(ImageFilter.GaussianBlur(26)))
    bg.paste(src.resize((w,h),Image.LANCZOS),(x,y)); ImageDraw.Draw(bg).rectangle([x,y,x+w-1,y+h-1],outline=(225,232,240),width=3)
    return bg
# pan and zoom for generated stills: (zoom0,zoom1,cx0,cx1,cy0,cy1)
MOVE={'N1':(1.28,1.08,.32,.62,.45,.52),'N2':(1.02,1.24,.5,.52,.5,.5),'N3':(1.22,1.06,.62,.55,.45,.52)}
def picture(i,k,t,src):
    kind,name,off,a,L=shots(i)[k]; u=ui.cl(t/L); e=.5-.5*math.cos(math.pi*u)*1.0
    if kind=='clip':
        im=src.at(t).copy()
        z=1.0+.06*u
        return im.resize((W,H),Image.BICUBIC,box=((W-W/z)/2,(H-H/z)/2,(W+W/z)/2,(H+H/z)/2))
    if kind=='r3': return src.at(t).point(_DARK)
    if kind=='img':
        z0,z1,x0,x1,y0,y1=MOVE[name]; q=.65*u+.35*e
        return cover(still(ROOT+f'images/{name}.png'),z0+(z1-z0)*q,x0+(x1-x0)*q,y0+(y1-y0)*q)
    if kind=='adapter': return framed(still(ROOT+'photos/AS13-62-8929.jpg'),u*2,1300,950)
    if kind=='names':
        im=still(ROOT+'photos/S70-36485.jpg'); q=ui.inout(u*1.15)
        return framed(im,u,900,960)
    if kind=='photo': return framed(still(ROOT+f'photos/{name}.jpg'),u,1500,900)
    if kind=='launch':
        im=src.at(t).crop((24,16,936,704))
        return framed(ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(.4)).enhance(1.25),u,1340,980)
    if kind=='o2': return ui.g_oxygen(t,L)
    if kind=='flow': return ui.g_flow(t,L)
    if kind=='three': return ui.g_three(t,L)
    if kind=='map': return ui.g_map(t,L)
def source(i,k):
    kind,name,off,a,L=shots(i)[k]
    if kind=='clip': return Video(clip(name),off,L)
    if kind=='r3': return Video(r3name(i,k),0,L,stretch=False)
    if kind=='launch': return Video(ROOT+'footage/apollo13-launch-nasa.mp4',3.2,L,(960,720),stretch=False)
    return None
def proj(p,cam):
    eye,R=cam; q=(np.asarray(p,float)-eye)@R.T
    return (W/2+FOC*q[0]/q[2], H/2-FOC*q[1]/q[2])

def overlay(base,d,i,k,t):
    """i line, k shot, t seconds since the line started"""
    kind,name,off,a,L=shots(i)[k]; ts=t-a; K=ui.kicker; G=ui
    if i==0: G.big_number(d,W/2,190,'200,000','MILES','FROM HOME',t-.3)
    if i==2: K(base,d,110,830,'THIN AS FOIL','THE ONLY THING LEFT TO SAVE THEM',t-1.6)
    if i in (3,7,8,9,11,14,15) and kind=='r3':
        sc,cam=cam_for(name,off if name=='stack' else 0,ts,L,START[i]+t-T3)
        if i==3:
            K(base,d,110,110,'BUILT FOR TWO','FOR ABOUT TWO DAYS',t-.4)
            K(base,d,110,830,'NEEDED FOR THREE','FOR FOUR DAYS',t-SEG[i]*.55,G.ALERT)
        if i==7:
            G.type_(d,W/2,110,'ONE SHIP, THREE MACHINES','head',78,anchor='m',track=5,p=(t-.2)*.9)
            G.leader(base,d,proj((1.8,.75,.4),cam),(1240,190),'COMMAND MODULE','ODYSSEY \u2022 WHERE THEY LIVE',t-SEG[i]*.55)
        if i==8: G.leader(base,d,proj((-1.4-sc['sep'],1.1,.5),cam),(130,120),'SERVICE MODULE','OXYGEN \u2022 POWER \u2022 ENGINE',t-.9)
        if i==9: G.leader(base,d,proj((4.2+sc['sep'],.95,.3),cam),(1250,110),'LUNAR MODULE','AQUARIUS \u2022 THE MOON LANDER',t-.8)
        if i==11: G.leader(base,d,proj((-1.9,.45,.5),cam),(140,130),'OXYGEN TANK 2','WIRES ALREADY DAMAGED',t-.6)
        if i==14 and ts>L*.25:
            px,py=proj((-1.9,.3,.5),cam); rr=random.Random(int(t*FPS))
            for _ in range(46):
                an=rr.random()*6.28; r0=rr.uniform(8,60); r1=r0+rr.uniform(20,210)
                d.line([(px+math.cos(an)*r0,py+math.sin(an)*r0),(px+math.cos(an)*r1,py+math.sin(an)*r1)],fill=(255,rr.randint(170,245),110,235),width=rr.randint(2,5))
        if i==15: K(base,d,W/2,860,'A WHOLE SIDE, GONE','SERVICE MODULE PANEL',t-.7,G.ALERT,'m')
    if i==4 and t>SEG[i]*.5:
        v=t-SEG[i]*.5; d.rectangle([0,0,W,H],fill=(3,6,14,int(150*G.out(v*3)))); G.title_card(d,450,'APOLLO 13','THE FREEZING LIFEBOAT',v)
    if i==5: K(base,d,100,850,'APRIL 11, 1970','REAL NASA FOOTAGE \u2022 KENNEDY SPACE CENTER, FLORIDA',t-.5)
    if i==6: K(base,d,100,850,'THE CREW','LOVELL \u2022 SWIGERT \u2022 HAISE',t-.5)
    if i==10: G.big_number(d,W-140-290,150,'2','INCHES','DROPPED, A YEAR BEFORE',t-SEG[i]*.55)
    if i==12: K(base,d,110,100,'DAY 1  \u2022  DAY 2','ALMOST BORING',t-.3,G.ICE)
    if i==13:
        if k==0: K(base,d,110,850,'MISSION CONTROL','HOUSTON, TEXAS',t-.2,G.ICE)
        else: K(base,d,110,100,'HOUR 56','STIR THE OXYGEN TANKS',ts-.2)
    if i==14 and k==1: G.title_card(d,430,'BANG!','HOUR 55:55',ts-.25) if False else G.type_(d,W/2,170,'BANG!','head',230,anchor='m',track=10,p=ts*4)
    if i==16 and k==1: d.rectangle([0,760,W,H],fill=(2,5,12,int(185*G.out(ts*3))))
    if i==16 and k==1: G.quote(d,860,"Houston, we've had a problem.",'APOLLO 13 \u2022 14 APRIL 1970 (UTC)',ts-.2)
    if i==17: K(base,d,110,850,'IT IS GAS','VENTING INTO SPACE',ts-.4) if k==1 else None
    if i==20 and k==1: K(base,d,110,830,'THE LIFEBOAT','HOME CAPSULE SHUT DOWN',ts-.1)
    if i==21:
        temp=int(70-32*G.inout((t-SEG[i]*.35)/(SEG[i]*.55)))
        G.big_number(d,340,790,str(temp),'\u00b0F','CABIN TEMPERATURE',t-.6,G.ICE if temp<55 else G.INK)
    if i==22: G.big_number(d,1450,330,'6','OUNCES','OF WATER, PER MAN, PER DAY',t-.4)
    if i==23: K(base,d,110,860,'WHAT DID YOU CHOOSE?','THEY WENT AROUND THE MOON',t-SEG[i]*.55)
    if i==24:
        K(base,d,110,100,'CARBON DIOXIDE','RISING WITH EVERY BREATH',t-.8,G.ALERT)
        if int(t*2)%2==0 and t>.8: d.rectangle([0,0,W,H],outline=G.ALERT+(150,),width=14)
    # mission status panel after the accident, over footage only
    if i>=17 and kind in ('clip','img') and i!=22:
        g=START[i]+t; q=G.cl((g-START[16])/(TOTAL-START[16]))
        temp=70 if i<21 else (int(70-32*G.inout((t-SEG[21]*.35)/(SEG[21]*.55))) if i==21 else 38)
        ox=max(4,int(100-96*G.cl((g-START[16])/(START[20]-START[16]))))
        G.hud(base,d,1430,60,[('TO HOME',f'{int(86-23*q)} h',G.INK,1-q*.3),('FROM EARTH',f'{205+int(43*q)},000 mi',G.INK,.8+.2*q),('CABIN',f'{temp}\u00b0F',G.ICE if temp<55 else G.INK,temp/100),('SM OXYGEN',f'{ox}%',G.ALERT if ox<40 else G.INK,ox/100)],G.out((t-.2)*3) if i==17 else 1)

SAME={2,8,9}                      # lines that continue the same 3D camera
def compose(i,k,t,src):
    base=picture(i,k,t-shots(i)[k][3],src)
    if i==16 and k==0 and int(t*3)%2==0: base=Image.blend(base,Image.new('RGB',(W,H),(220,30,20)),.09)
    d=ImageDraw.Draw(base,'RGBA'); overlay(base,d,i,k,t); return base
def zoom(im,z,blur):
    z=max(1.0,z); w,h=W/z,H/z; im=im.resize((W,H),Image.BILINEAR,box=((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2))
    return im.filter(ImageFilter.GaussianBlur(blur)) if blur>.3 else im
def lastframe(i):
    k=len(S[i])-1; src=source(i,k); t=SEG[i]-1/FPS; im=compose(i,k,t,src)
    if src: src.close()
    return im
def segment(i):
    prev=lastframe(i-1) if i and i not in SAME else None
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-threads','2',f'seg/{i:02d}.mp4'],stdin=subprocess.PIPE)
    sh=shots(i); cur=-1; src=None
    for n in range(int(round(SEG[i]*FPS))):
        t=n/FPS; k=max(j for j in range(len(sh)) if sh[j][3]<=t+1e-6)
        if k!=cur:
            if cur>=0:
                prev=last
                if src: src.close()
            cur=k; src=source(i,k)
        fr=compose(i,k,t,src); ts=t-sh[k][3]; raw=fr
        bang=(i==14 and k==1) or i==1
        if prev is not None and ts<.3 and not (i==14 and k==1):
            u=ui.inout((ts*FPS+1)/(.3*FPS))
            fr=Image.blend(zoom(prev,1+u*.25,u*12),zoom(fr,1.16-.16*u,(1-u)*12),u)
        if i==14 and k==1 and ts<.6:
            j=int(26*(1-ts/.6)); fr=zoom(fr,1.05,0).transform((W,H),Image.AFFINE,(1,0,random.randint(-j,j),0,1,random.randint(-j,j)))
            if ts<.25: fr=Image.blend(fr,Image.new('RGB',(W,H),(255,236,200)),(1-ts/.25)*.85)
        last=raw
        if i==0 and t<.3: fr=ImageEnhance.Brightness(fr).enhance(t/.3)
        if i==N-1 and SEG[i]-t<1.0: fr=ImageEnhance.Brightness(fr).enhance(max(0,(SEG[i]-t)/1.0))
        wr.stdin.write(fr.tobytes())
    wr.stdin.close(); wr.wait()
    if src: src.close()
    print('seg',i,flush=True)

def render3d():
    import r3d,torch
    r3d.RW,r3d.RH=768,432
    r3d.YY,r3d.XX=torch.meshgrid((torch.arange(432,device='cuda',dtype=torch.float32)+.5)*2.5,(torch.arange(768,device='cuda',dtype=torch.float32)+.5)*2.5,indexing='ij')
    os.makedirs(BUILD+'r3',exist_ok=True)
    for i in range(N):
        for k,(kind,name,off,a,L) in enumerate(shots(i)):
            if kind!='r3' or os.path.exists(r3name(i,k)+'.done'): continue
            p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS//2),'-i','-','-vf','framerate=fps=24,unsharp=5:5:0.5','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',r3name(i,k)],stdin=subprocess.PIPE)
            for n in range(int(round(L*FPS/2))+2):
                ts=n*2/FPS; sc,cam=cam_for(name,off if name=='stack' else 0,ts,L,START[i]+a+ts-T3)
                if name=='tank' and off==1: sc['hot']=ts>L*.25
                p.stdin.write(r3d.render(sc,cam).tobytes())
            p.stdin.close(); p.wait(); open(r3name(i,k)+'.done','w').close(); print('3d',i,k,int(round(L*FPS)),flush=True)

def audio():
    SR=48000; M=int(TOTAL*SR)+SR
    def load(f,t=None,ss=0):
        c=['ffmpeg','-v','error','-ss',str(ss),'-i',f]+(['-t',str(t)] if t else [])+['-f','f32le','-ac','2','-ar',str(SR),'-']
        return np.frombuffer(subprocess.check_output(c),np.float32).reshape(-1,2).copy()
    def place(bus,x,at):
        if at<0: x=x[int(-at*SR):]; at=0
        j=int(at*SR); e=min(M,j+len(x))
        if e>j: bus[j:e]+=x[:e-j]
    def fade(x,a,b):
        n,m=int(a*SR),int(b*SR)
        if n: x[:n]*=np.linspace(0,1,n)[:,None]
        if m: x[-m:]*=np.linspace(1,0,m)[:,None]
        return x
    def level(x,db): return x*(10**(db/20)/(np.sqrt((x**2).mean())+1e-9))
    voice=np.zeros((M,2),np.float32); music=voice.copy(); fx=voice.copy()
    for i in range(N): place(voice,level(load(VOICE+f'{i:02d}.mp3'),-17),START[i]+.12+(.45 if i==13 else 0)*0)
    place(music,fade(level(load(ROOT+'music/M1.mp3',TOTAL),-31),.4,2.5),0)
    def sfx(n,at,db,maxlen=None,lead=True):
        x=load(ROOT+f'sfx/{n}.mp3')
        if maxlen: x=fade(x[:int(maxlen*SR)],0,min(.5,maxlen/3))
        x*=10**(db/20)/(np.abs(x).max()+1e-9)
        if lead: at-=np.argmax(np.abs(x).max(1))/SR
        place(fx,x,at)
    for i in (2,3,7,10,18,19,23): sfx(1492,START[i]+.02,-15)
    sfx(1687,START[1]+.5,-11)
    sfx(1143,START[4]+SEG[4]*.5+.1,-9); sfx(1143,START[20]+.02,-13)
    sfx(2544,START[13]+.2,-19); sfx(2585,START[13]+shots(13)[1][3]+1.0,-11)
    bang=START[14]+shots(14)[1][3]
    sfx(498,bang-1.0,-12); sfx(1687,bang+.02,-4)
    sfx(1005,START[16]+.05,-18,2.6,lead=False); sfx(2544,START[16]+shots(16)[1][3],-14)
    sfx(498,START[24]+.3,-13); sfx(788,START[24]+SEG[24]-1.6,-11,3.0)
    for i in range(N):
        for k,(kind,name,off,a,L) in enumerate(shots(i)):
            if kind=='clip':
                x=load(clip(name),L,off)
                if len(x) and np.sqrt((x**2).mean())>1e-4: place(fx,fade(level(x,-37),.15,.25),START[i]+a)
    env=np.convolve(np.abs(voice[::480,0]),np.ones(30)/30,'same'); env=np.clip(env/.04,0,1)
    music*=(1-.3*np.interp(np.arange(M),np.arange(len(env))*480,env))[:,None]
    mix=np.clip(voice+music+fx,-1,1)[:int(TOTAL*SR)]
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','mix.wav'],input=mix.astype(np.float32).tobytes(),check=True)
    print('audio',round(TOTAL,1))

if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='r3': render3d()
    elif cmd=='audio': audio()
    elif cmd=='test':
        sheet=Image.new('RGB',(1920,2520))
        ids=[i for i in range(N) if S[i][0][0]!='r3']
        for n,i in enumerate(ids[:21]):
            k=len(S[i])-1; src=source(i,k); t=shots(i)[k][3]+shots(i)[k][4]*.85
            sheet.paste(compose(i,k,t,src).resize((640,360)),((n%3)*640,(n//3)*360))
            if src: src.close()
        sheet.save('test.png'); print('total',round(TOTAL,1),'3d seconds',round(sum(L for i in range(N) for kind,_,_,_,L in shots(i) if kind=='r3'),1))
    else:
        from concurrent.futures import ProcessPoolExecutor
        os.makedirs('seg',exist_ok=True)
        with ProcessPoolExecutor(6) as ex: list(ex.map(segment,range(N)))
        open('list.txt','w').write(''.join(f"file 'seg/{i:02d}.mp4'\n" for i in range(N)))
        fx=("format=gbrp,split[a][b];[b]scale=480:270,curves=all='0/0 0.6/0 1/0.8',gblur=sigma=7,scale=1920:1080:flags=bilinear[g];"
            "[a][g]blend=all_mode=screen,eq=contrast=1.05:saturation=1.07,vignette=PI/5.5,noise=alls=4:allf=t,format=yuv420p")
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-i','mix.wav','-filter_complex',fx,'-c:v','libx264','-preset','veryfast','-crf','19','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',ROOT+'output/apollo13-energetic-3min.mp4'],check=True)
        print('done',round(TOTAL,1))
