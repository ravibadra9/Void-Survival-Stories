"""Cold open from real archive footage + radio, joined in front of the existing cut (lines 2..24)."""
import subprocess,math,sys
import numpy as np
from PIL import Image,ImageDraw,ImageEnhance
import ed
from ed import ui,W,H,FPS,ROOT,Video,framed,clip,BUILD,VOICE
FILM=BUILD+'houston.webm'
def dur(i): return ed.dur(VOICE+f'hook/h{i}.mp3')
RADIO=3.5
LA=RADIO+.15; LB=dur(0)+.3; LC=dur(1)+.35; LD=dur(2)+.3; LE=dur(3)+.8
T=[0,LA,LA+LB,LA+LB+LC,LA+LB+LC+LD]; END=T[4]+LE
# (start, length, source, offset, tag)
SHOTS=[(0,1.5,'film',742.2,'MISSION CONTROL, HOUSTON'),(1.5,LA-1.5+1.5,'film',1363.0,'THE DAMAGED SERVICE MODULE, FILMED BY THE CREW'),
 (T[1]+1.5,LB-1.5,'film',459.8,'FROM NASA\'S 1970 APOLLO 13 FILM'),
 (T[2],1.9,'c07',0.7,'DIGITAL RECREATION'),(T[2]+1.9,2.1,'film',776.0,'FROM NASA\'S 1970 APOLLO 13 FILM'),(T[2]+4.0,LC-4.0,'film',728.3,'MISSION CONTROL'),
 (T[3],2.3,'film',712.4,'FROM NASA\'S 1970 APOLLO 13 FILM'),(T[3]+2.3,END-T[3]-2.3,'choice',0,'')]
def film(off,L):
    return Video(FILM,off,L,(1440,1080),stretch=False)
def choice(t,L):
    im=ui.backdrop(t); d=ImageDraw.Draw(im,'RGBA')
    ui.type_(d,W/2,130,'YOU ARE ON BOARD. WHAT DO YOU DO?','head',80,anchor='m',track=4,p=t*1.1)
    for x0,title,sub,col,key,at in ((150,'TURN BACK','FIRE THE DAMAGED ENGINE',ui.ALERT,'TURN',.35),(1010,'GO AROUND','SWING PAST THE MOON',ui.ICE,'MOON',.75)):
        q=ui.out((t-at)*2)
        if q<=0: continue
        y=270+(1-q)*60; ui.glass(im,d,[x0,y,x0+760,y+520],q,col); d=ImageDraw.Draw(im,'RGBA')
        ui.type_(d,x0+380,y+80,title,'head',104,anchor='m',track=3,a=q)
        ui.type_(d,x0+380,y+165,sub,'label',36,col,q,track=5,anchor='m')
        cx,cy=x0+380,y+340; k=ui.inout((t-at-.3)/1.4)
        d.ellipse([cx-230,cy-42,cx-146,cy+42],fill=(52,128,198,255)); d.ellipse([cx+150,cy-30,cx+210,cy+30],fill=(168,170,176,255))
        if key=='TURN': pts=[(cx-140+200*math.sin(math.pi*u/2 if u<.5 else math.pi*u/2),cy-70*math.sin(math.pi*u)) if u<.5 else (cx+60-200*(u-.5)*2,cy+60*math.sin(math.pi*(u-.5)*2)) for u in [i/60 for i in range(61)]]
        else: pts=[(cx-140+320*min(1,u*1.8)+55*math.sin(math.pi*max(0,u-.55)/.45),cy-80*math.sin(math.pi*min(1,u*1.8))) if u<.55 else (cx+180-320*(u-.55)/.45,cy+80*math.sin(math.pi*(u-.55)/.45)) for u in [i/60 for i in range(61)]]
        n=max(2,int(61*k)); d.line(pts[:n],fill=col+(255,),width=8,joint='curve')
        x,y2=pts[n-1]; d.ellipse([x-14,y2-14,x+14,y2+14],fill=ui.INK+(255,))
        ui.type_(d,x0+380,y+470,f'TYPE  "{key}"','head',62,col,a=ui.out((t-LD+2.3-.2)*2),anchor='m',track=6)
    v=t-(END-T[3]-2.3-LE)
    if v>0:
        ui.type_(d,W/2,900,'ONE OF THESE COULD HAVE KILLED THEM','head',68,ui.AMBER,anchor='m',track=5,p=(v-LE*.5)*1.4)
        ui.rule(d,W/2-460,965,W/2-460+920*ui.cl(v/LE),ui.AMBER,1,8)
    return im
def render():
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','hook.mp4'],stdin=subprocess.PIPE)
    cur=-1; src=None
    for n in range(int(round(END*FPS))):
        t=n/FPS; j=max(k for k,s in enumerate(SHOTS) if s[0]<=t+1e-6); s0,L,kind,off,tag=SHOTS[j]
        if j!=cur:
            if src: src.close()
            cur=j; src=film(off,L) if kind=='film' else (Video(clip('C07'),off,L) if kind=='c07' else None)
        u=ui.cl((t-s0)/L); ts=t-s0
        if kind=='film':
            fr=framed(ImageEnhance.Contrast(src.at(ts)).enhance(1.12),u,1920,1080)
        elif kind=='c07': fr=src.at(ts).copy()
        else: fr=choice(ts,L)
        if kind!='choice' and ts<.18:   # punch in on every cut
            z=1.1-.1*ts/.18; fr=fr.resize((W,H),Image.BILINEAR,box=((W-W/z)/2,(H-H/z)/2,(W+W/z)/2,(H+H/z)/2))
            fr=Image.blend(fr,Image.new('RGB',(W,H),(255,255,255)),.35*(1-ts/.18))
        d=ImageDraw.Draw(fr,'RGBA')
        if tag:
            d.rectangle([60,52,60+ui.width(tag,'label',40,5)+52,118],fill=(0,0,0,150)); d.rectangle([60,52,68,118],fill=(ui.ALERT if 'DIGITAL' not in tag else ui.ICE)+(255,))
            ui.type_(d,88,85,tag,'label',40,track=5)
        if t<T[1]:
            d.rectangle([0,780,W,H],fill=(0,0,0,150))
            words=[(0.05,'"Houston,'),(0.55,"we've"),(0.9,'had'),(1.15,'a'),(1.3,'problem."')]
            line=' '.join(w for at,w in words if t>=at)
            if line: ui.type_(d,W/2-ui.width('"Houston, we\'ve had a problem."','head',110,2)/2,880,line,'head',110,track=2)
            ui.type_(d,W/2,990,'REAL RADIO RECORDING  \u2022  APOLLO 13, 1970','label',34,ui.AMBER,anchor='m',track=8,p=t*.8)
        if T[1]<=t<T[2]: ui.big_number(d,W/2,720,'200,000','MILES','FROM HOME',t-T[1]-.6)
        if T[2]<=t<T[3]:
            for k,(w,at) in enumerate((('AIR: LEAKING',0.1),('POWER: DYING',1.9),('RESCUE: NONE',3.9))):
                if t-T[2]>=at: ui.kicker(fr,d,110,650+k*135,w,None,t-T[2]-at,ui.ALERT)
        if t>END-.25: fr=ImageEnhance.Brightness(fr).enhance(max(0,(END-t)/.25))
        wr.stdin.write(fr.tobytes())
    wr.stdin.close(); wr.wait()
    if src: src.close()
def audio():
    SR=48000; M=int(END*SR)
    def load(f,ss=0,t=None,af=None):
        c=['ffmpeg','-v','error','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',f]+(['-af',af] if af else [])+['-f','f32le','-ac','2','-ar',str(SR),'-']
        return np.frombuffer(subprocess.check_output(c),np.float32).reshape(-1,2).copy()
    bus=np.zeros((M,2),np.float32)
    def put(x,at,db=None,rms=None):
        if db is not None: x*=10**(db/20)/(np.abs(x).max()+1e-9)
        if rms is not None: x*=10**(rms/20)/(np.sqrt((x**2).mean())+1e-9)
        if at<0: x=x[int(-at*SR):]; at=0
        j=int(at*SR); e=min(M,j+len(x))
        if e>j: bus[j:e]+=x[:e-j]
    put(load(FILM,291.72,RADIO,'highpass=f=250,lowpass=f=3600,afade=t=in:d=0.04,afade=t=out:st=3.3:d=0.2'),0,rms=-15)
    for i,at in enumerate(T[1:]): put(load(VOICE+f'hook/h{i}.mp3'),at+.08,rms=-16)
    m=load(ROOT+'music/M3.mp3',40,END); m[-SR//2:]*=np.linspace(1,0,SR//2)[:,None]; put(m,0,rms=-31)
    def sfx(n,at,db,maxlen=None,lead=True):
        x=load(ROOT+f'sfx/{n}.mp3')
        if maxlen:
            x=x[:int(maxlen*SR)]; k=int(.3*SR); x[-k:]*=np.linspace(1,0,k)[:,None]
        x*=10**(db/20)/(np.abs(x).max()+1e-9)
        if lead: at-=np.argmax(np.abs(x).max(1))/SR
        put(x,at)
    sfx(2544,.02,-20); sfx(1143,1.5,-13); sfx(1687,T[2]+.55,-8)
    for s in SHOTS[2:6]: sfx(1492,s[0],-18)
    sfx(498,T[3]+2.3,-9); sfx(498,T[4]+.1,-11); sfx(788,END-1.3,-13,2.0)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','hook.wav'],input=np.clip(bus,-1,1).astype(np.float32).tobytes(),check=True)
def join():
    open('list2.txt','w').write("file 'hook.mp4'\n"+''.join(f"file 'seg/{i:02d}.mp4'\n" for i in range(2,ed.N)))
    fx=("[0:v]format=gbrp,split[a][b];[b]scale=480:270,curves=all='0/0 0.6/0 1/0.8',gblur=sigma=7,scale=1920:1080:flags=bilinear[g];"
        "[a][g]blend=all_mode=screen:all_opacity=0.75,eq=contrast=1.05:saturation=1.05,vignette=PI/5.5,noise=alls=4:allf=t,format=yuv420p[v];"
        f"[2:a]atrim=start={ed.START[2]},asetpts=PTS-STARTPTS,afade=t=in:d=0.25[m];[1:a]apad,atrim=0:{END}[h];[h][m]concat=n=2:v=0:a=1[au]")
    out=ROOT+'output/apollo13-final-hook.mp4'
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list2.txt','-i','hook.wav','-i','mix.wav','-filter_complex',fx,'-map','[v]','-map','[au]','-c:v','libx264','-preset','veryfast','-crf','19','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],check=True)
    print('done',round(END,1),'hook;',out)
if __name__=='__main__':
    render(); audio(); print('hook ok',round(END,1),flush=True)
    if sys.argv[1:]==['all']:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(6) as ex: list(ex.map(ed.segment,[2,3,4,5,7,8,9,11,14,15,23]))
        join()
