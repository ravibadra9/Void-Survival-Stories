import os,sys,json,math,random,subprocess
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
from gfx import *
FPS=24
ROOT='C:/Users/admin/Desktop/premium content/life of space/apollo13/'
Z='../zip3/'
OUT=ROOT+'output/apollo13-first-3-minutes-v2.mp4'
lines=json.load(open('lines.json',encoding='utf-8'))
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],text=True))
def clip(n): return Z+[f for f in os.listdir(Z) if f.startswith(n+'_') and f.endswith('.mp4')][0]

# visual for each narration line: kind, argument, start offset inside the clip
V=[('clip','C01',0),('clip','C02',0),('two',0,0),('crew3',0,0),('tape',0,0),
   ('clip','C03',0),('names',0,0),('stack',0,0),('stack',1,0),('stack',2,0),('stack',3,0),
   ('clip','C04',0),('clip','C05',0),('clip','C06',0),('clip','C06',3.6),('tank',0,0),
   ('clip','C07',0.3),('panel',0,0),('framed','C02',2.0),('photo','S70-34902',0),('clip','C09',0),('clip','C08',0),
   ('o2',0,0),('flow',0,0),('three',0,0),('clip','C10',0),('tunnel',0,0),('clip','C11',0),('clip','C14',0),('clip','C12',3.0),
   ('map',0,0),('clip','C13',0),('clip','C15',2.2)]
assert len(V)==len(lines),(len(V),len(lines))
HARD={16,17,18,21}          # hard cuts around the accident
DIP={5,25,30}               # chapter changes dip to black
PRE={16:1.3}                # silence before the bang
VO=[dur(f'vo/{i:02d}.mp3') for i in range(len(lines))]
SEG=[round((VO[i]+.55+PRE.get(i,0))*FPS)/FPS for i in range(len(lines))]
SEG[-1]+=1.5
START=[sum(SEG[:i]) for i in range(len(SEG))]
TOTAL=sum(SEG)

def photo_img(n): return Image.open(ROOT+f'photos/{n}.jpg').convert('RGB')
def cover(im,z=1.0,cx=.5,cy=.5):
    r=max(W/im.width,H/im.height)*z; w,h=W/r,H/r
    x=cl((cx*im.width-w/2)/(im.width-w) if im.width>w else 0)*(im.width-w); y=cl((cy*im.height-h/2)/(im.height-h) if im.height>h else 0)*(im.height-h)
    return im.resize((W,H),Image.LANCZOS,box=(x,y,x+w,y+h))
def framed(src,k,z=1.0):
    bg=ImageEnhance.Brightness(cover(src,1.15).filter(ImageFilter.GaussianBlur(28))).enhance(.38)
    r=min(1420/src.width,840/src.height)*(1+.05*k)*z; im=src.resize((int(src.width*r),int(src.height*r)),Image.LANCZOS)
    x,y=(W-im.width)//2,(H-im.height)//2-40; bg.paste(im,(x,y)); d=ImageDraw.Draw(bg)
    for px,py,dx,dy in [(x-18,y-18,1,1),(x+im.width+18,y-18,-1,1),(x-18,y+im.height+18,1,-1),(x+im.width+18,y+im.height+18,-1,-1)]:
        d.line([(px+dx*70,py),(px,py),(px,py+dy*70)],fill=CYAN,width=6)
    return bg
def grid_bg(t):
    im=Image.new('RGB',(W,H),(6,14,30)); d=ImageDraw.Draw(im)
    for x in range(0,W,96): d.line([(x,0),(x,H)],fill=(18,36,66),width=2)
    for y in range(int(t*14)%96,H,96): d.line([(0,y),(W,y)],fill=(18,36,66),width=2)
    return im

class Clip:
    def __init__(s,i,name,off):
        L=SEG[i]; f=clip(name); have=dur(f)-off; r=max(1.0,(L+.1)/have)
        s.p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(off),'-i',f,'-vf',f'setpts={r}*(PTS-STARTPTS),fps={FPS},scale={W}:{H}:flags=lanczos,tpad=stop_mode=clone:stop_duration=4','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        s.n=-1; s.im=None
    def at(s,t):
        k=int(round(t*FPS))
        while s.n<k:
            raw=s.p.stdout.read(W*H*3)
            if len(raw)<W*H*3: break
            s.n+=1; s.im=Image.frombytes('RGB',(W,H),raw)
        return s.im
    def close(s): s.p.kill()

def visual(i,t,st):
    kind,arg,off=V[i]; L=SEG[i]; k=cl(t/L)
    if kind=='clip':
        if 'c' not in st: st['c']=Clip(i,arg,off)
        return st['c'].at(t).copy()
    if kind=='framed':
        if 'c' not in st: st['c']=Clip(i,arg,off)
        return framed(st['c'].at(t),k)
    if kind=='photo':
        im=framed(photo_img(arg),k)
        return im
    if kind=='tape':
        a=photo_img('AS13-62-8929'); b=photo_img('S70-36485')
        if t<L*.55: return framed(a,k*2)
        return framed(b,k)
    if kind=='names':
        return framed(photo_img('S70-36485'),k,1.0+.06*k)
    if kind=='two':
        M=[]; lander(M,-4.3); cam=camera(38-44*k,18,7.6,(.2,0,0))
        im=render(M,cam); d=ImageDraw.Draw(im,'RGBA')
        callout(d,cam,(0,.9,0),(120,150),'BUILT FOR 2','for about 2 days',(t-.6)*2)
        for n in range(2):
            x=1500+n*130; a=ease((t-1.2-n*.3)*3)
            if a>0: d.ellipse([x,170,x+60,230],fill=CYAN+(int(255*a),)); d.rounded_rectangle([x-12,240,x+72,360],30,fill=CYAN+(int(255*a),))
        return im
    if kind=='crew3':
        im=grid_bg(t); d=ImageDraw.Draw(im,'RGBA')
        for n in range(3):
            x=610+n*280; a=int(255*ease((t-n*.25)*3)); c=(CYAN if n<2 else ORANGE)+(a,)
            d.ellipse([x,260,x+130,390],fill=c); d.rounded_rectangle([x-30,410,x+160,660],60,fill=c)
        n=max(1,min(4,int(1+(t-1)*2.2)))
        for j in range(4):
            x=520+j*230; on=j<n
            panel(d,[x,740,x+190,860],1,ORANGE if on else (90,110,140))
            text(d,(x+95,800),f'DAY {j+1}',44,1 if on else .35,'ariblk')
        text(d,(W/2,150),'3 MEN. 4 DAYS.',90,ease(t*2),'ariblk')
        return im
    if kind=='stack':
        T=START[i]+t-START[7]; sep=ease((T-.3)/2.2)*.9
        M=[]; service(M,-sep); command(M,0); lander(M,sep)
        cam=camera(34-T*3.2,13+T*.5,14.2,(.6,0,0))
        hi={0:(),1:('cm',),2:('sm',),3:('lm',)}[arg]
        im=render(M,cam,hi); d=ImageDraw.Draw(im,'RGBA')
        if arg==0: text(d,(W/2,150),'ONE SHIP, THREE PARTS',70,(t-.3)*2,'ariblk')
        if arg==1: callout(d,cam,(1.8,.6,0),(700,110),'COMMAND MODULE','"Odyssey": where they live',(t-.1)*3)
        if arg==2: callout(d,cam,(-1-sep,1.2,0),(130,130),'SERVICE MODULE','oxygen, power, main engine',(t-.1)*3)
        if arg==3: callout(d,cam,(4.3+sep,.9,0),(1250,140),'LUNAR MODULE','"Aquarius": the Moon lander',(t-.1)*3)
        return im
    if kind in ('tank','panel'):
        M=[]
        if kind=='tank':
            service(M,1,True)
            for n,(x,z) in enumerate([(-1.1,-.45),(-1.1,.45),(.3,-.45),(.3,.45)]):
                sphere(M,(x,.15,z),.42,(255,110,60) if (n==1 and t>L*.45) else (188,196,206),'t2' if n==1 else '')
            cam=camera(22-20*k,56,9-1.6*k,(-.9,0,0))
            im=render(M,cam); d=ImageDraw.Draw(im,'RGBA')
            callout(d,cam,(-1.1,.6,.45),(150,140),'OXYGEN TANK 2','damaged wiring inside',(t-.3)*2)
            if t>L*.45:
                p,_=proj([(-1.1,.6,.45)],cam); px,py=p[0]; rr=random.Random(int(t*FPS))
                for _ in range(34):
                    a=rr.random()*6.28; r=rr.uniform(30,190)
                    d.line([(px,py),(px+math.cos(a)*r,py+math.sin(a)*r)],fill=(255,rr.randint(160,240),90,220),width=rr.randint(2,6))
        else:
            service(M,0,True); command(M,0)
            for n,(x,z) in enumerate([(-2.1,-.45),(-2.1,.45),(-.7,-.45),(-.7,.45)]): sphere(M,(x,.15,z),.42,(120,90,80) if n==1 else (188,196,206))
            off=t*.22
            P=[]; frust(P,-3,1,1.24,1.24,SILVER,8,'p',False,(-.125,.125))
            ang=t*.9; c,s=math.cos(ang),math.sin(ang)
            for v,col,tag in P:
                q=v-np.array((-1,1.2,0)); q=np.stack([q[:,0]*c-q[:,1]*s,q[:,0]*s+q[:,1]*c,q[:,2]],1)
                M.append((q+np.array((-1,1.2+off,off*.7)),col,tag))
            cam=camera(14+22*k,30,11+1.5*k,(-.6,.7,0))
            im=render(M,cam); d=ImageDraw.Draw(im,'RGBA')
            chip(d,W/2,130,'One whole side panel is gone',(t-.4)*2,44,center=True)
        return im
    if kind=='o2':
        im=grid_bg(t); d=ImageDraw.Draw(im,'RGBA')
        v=1-ease(t/L*1.1)*.82
        d.arc([610,190,1310,890],150,390,fill=(60,80,110,255),width=48)
        d.arc([610,190,1310,890],150,150+240*v,fill=(RED if v<.4 else CYAN)+(255,),width=48)
        a=math.radians(150+240*v); d.line([(960,540),(960+math.cos(a)*280,540+math.sin(a)*280)],fill=WHITE+(255,),width=14)
        d.ellipse([930,510,990,570],fill=ORANGE+(255,))
        text(d,(960,720),'OXYGEN',76,1,'ariblk'); text(d,(960,800),'FALLING',48,1 if int(t*3)%2 else .35,col=RED)
        return im
    if kind=='flow':
        im=grid_bg(t); d=ImageDraw.Draw(im,'RGBA')
        def node(x,y,s,c,p):
            if p<=0: return
            panel(d,[x-200,y-70,x+200,y+70],p,c); text(d,(x,y),s,54,p,'ariblk')
        node(430,540,'OXYGEN',CYAN,ease(t*2))
        node(960,540,'FUEL CELLS',ORANGE,ease((t-.7)*2))
        for n,(s,y,c) in enumerate([('AIR',260,(217,246,255)),('POWER',540,AMBER),('WATER',820,(77,184,255))]):
            node(1500,y,s,c,ease((t-1.5-n*.35)*2))
        for a,b,at in [((630,540),(760,540),.5),((1160,540),(1300,540),1.7),((1160,540),(1300,820),2.0),((430,470),(1300,260),1.3)]:
            p=ease((t-at)*1.8)
            if p>0:
                end=(a[0]+(b[0]-a[0])*p,a[1]+(b[1]-a[1])*p); d.line([a,end],fill=CYAN+(230,),width=10)
                u=(t*.9)%1
                if p>=1: d.ellipse([a[0]+(b[0]-a[0])*u-13,a[1]+(b[1]-a[1])*u-13,a[0]+(b[0]-a[0])*u+13,a[1]+(b[1]-a[1])*u+13],fill=WHITE+(255,))
        return im
    if kind=='three':
        im=grid_bg(t); d=ImageDraw.Draw(im,'RGBA')
        for n,s in enumerate(['AIR','POWER','WATER']):
            x=430+n*420; v=1-ease((t-.2-n*.35)/1.4)*.85; col=RED if v<.4 else CYAN
            panel(d,[x,240,x+220,800],1); h=520*v
            d.rounded_rectangle([x+20,780-h,x+200,780],8,fill=col+(235,))
            text(d,(x+110,870),s,56,1,'ariblk')
        text(d,(W/2,140),'ALL THREE AT ONCE',70,(t-1)*2,'ariblk',col=RED)
        return im
    if kind=='tunnel':
        M=[]; service(M,0); command(M,0); lander(M,0)
        cam=camera(24-22*k,12,11,(2.2,0,0))
        im=render(M,cam,('lm',) if k>.5 else ('cm','lm')); d=ImageDraw.Draw(im,'RGBA')
        path=[(1.6,1.35,0),(2.85,1.35,0),(4.0,1.35,0)]
        p,_=proj(path,cam); d.line([tuple(x) for x in p],fill=WHITE+(120,),width=5)
        for n in range(3):
            u=cl((t-.4-n*.5)/1.8); q=(1.6+2.4*u,1.35,0); pp,_=proj([q],cam); x,y=pp[0]
            d.ellipse([x-19,y-19,x+19,y+19],fill=ORANGE+(255,),outline=WHITE+(255,),width=4)
        callout(d,cam,(4.2,-.8,0),(1250,780),'THE LIFEBOAT','3 crew move into Aquarius',(t-1.6)*2)
        return im
    if kind=='map':
        im=Image.new('RGB',(W,H),(5,9,20)); d=ImageDraw.Draw(im,'RGBA')
        for x,y,b in STARS: d.ellipse([x,y,x+1+b*3,y+1+b*3],fill=(int(80+120*b),)*3+(255,))
        E=(330,560); Mo=(1550,480)
        d.ellipse([E[0]-120,E[1]-120,E[0]+120,E[1]+120],fill=(52,128,198,255),outline=(130,200,255,255),width=8)
        d.ellipse([Mo[0]-70,Mo[1]-70,Mo[0]+70,Mo[1]+70],fill=(168,170,176,255))
        def bez(a,b,c,e,u): return tuple((1-u)**3*a[j]+3*(1-u)**2*u*b[j]+3*(1-u)*u*u*c[j]+u**3*e[j] for j in (0,1))
        go=[bez((420,478),(800,210),(1420,720),(1600,590),u/80) for u in range(81)]
        back=[bez((1600,590),(1840,450),(1700,200),(1490,350),u/60) for u in range(61)]+[bez((1490,350),(1100,620),(800,850),(400,645),u/80) for u in range(81)]
        d.line(go,fill=ORANGE+(255,),width=8)
        n=int(len(back)*ease((t-.8)/(L-1.2))) 
        if n>1:
            d.line(back[:n],fill=CYAN+(255,),width=8); x,y=back[n-1]
            d.ellipse([x-20,y-20,x+20,y+20],fill=WHITE+(255,),outline=ORANGE+(255,),width=5)
        text(d,(E[0],E[1]+180),'EARTH',44,1,'ariblk'); text(d,(Mo[0],Mo[1]+120),'MOON',44,1,'ariblk')
        text(d,(W/2,130),'THE WAY HOME GOES AROUND THE MOON',56,(t-.2)*2,'ariblk')
        chip(d,760,800,'Free return path (not to scale)',(t-1.5)*2,36)
        return im
    raise ValueError(kind)

def hud(d,g):
    a0=START[18]
    if g<a0 or V[IDX(g)][0] in ('o2','flow','three','map'): return
    a=ease((g-a0)*1.5); x,y=1430,50
    panel(d,[x,y,x+440,y+262],a)
    q=cl((g-a0)/(TOTAL-a0))
    mi=205000+int((248655-205000)*q**1.2)
    temp=70 if g<START[28] else int(70-32*cl((g-START[28])/(START[30]-START[28])))
    ox=int(100*(1-cl((g-a0)/(START[25]-a0))*.96))
    hrs=int(87-24*q)
    d.text((x+440,y+278),'approximate values',font=font('arialbd',22),fill=(150,175,205,int(230*a)),anchor='rm',stroke_width=2,stroke_fill=(0,0,0,int(180*a)))
    rows=[('TO HOME',f'about {hrs} h',WHITE),('FROM EARTH',f'{mi//1000},000 mi',WHITE),('CABIN',f'{temp}\u00b0F',CYAN if temp<55 else WHITE),('SM OXYGEN',f'{ox}%',RED if ox<40 else WHITE)]
    for n,(k,v,c) in enumerate(rows):
        yy=y+40+n*60
        d.text((x+22,yy),k,font=font('arialbd',24),fill=(150,175,205,int(255*a)),anchor='lm')
        d.text((x+418,yy),v,font=font('ariblk',30),fill=c+(int(255*a),),anchor='rm')
def IDX(g): return max(i for i in range(len(SEG)) if START[i]<=g+1e-6)

TAGS={0:('200,000 miles from Earth','big'),1:('Digital recreation',''),4:('APOLLO 13','title'),5:('April 11, 1970','loc'),
 6:('Lovell  \u2022  Haise  \u2022  Swigert',''),11:('Day 1  \u2022  Day 2',''),12:('Mission Control, Houston','loc'),13:('About 56 hours into the flight',''),
 14:('Stir the oxygen tanks',''),19:('"Houston, we\'ve had a problem."','quote'),20:('A faulty sensor?',''),21:('Gas venting into space',''),
 27:('3 crew, no seats, no beds',''),28:('Heat switched off',''),29:('Cold and damp',''),31:('Record distance: 248,655 miles',''),32:('Carbon dioxide rising','red')}
def overlay(i,t):
    L=SEG[i]; im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    if i in TAGS:
        s,style=TAGS[i]; p=(t-.5)*1.8
        if style=='title':
            if t>L*.55:
                a=ease((t-L*.55)*2); d.rectangle([0,0,W,H],fill=(0,0,0,int(110*a)))
                text(d,(W/2,470),s,200,a,'ariblk'); d.rectangle([W/2-430*a,590,W/2+430*a,602],fill=ORANGE+(255,))
                text(d,(W/2,660),'Life inside the freezing lifeboat',52,a)
        elif style=='big': text(d,(W/2,150),s,78,ease(p),'ariblk')
        elif style=='quote': text(d,(W/2,860),s,66,ease(p),'arialbi',col=AMBER)
        elif style=='loc':
            a=ease(p); x=80-(1-a)*60
            if a>0:
                d.ellipse([x,806,x+30,836],fill=ORANGE+(int(255*a),)); text(d,(x+50,821),s,54,a,'ariblk',anchor='lm')
        else: chip(d,90,90,s,p,44,RED if style=='red' else ORANGE)
    hud(d,START[i]+t)
    cap=next((c for a,b,c in CAPS if a<=START[i]+t<b),'')
    if cap:
        rows=['']
        for w in cap.split():
            n=(rows[-1]+' '+w).strip()
            if font('arialbd',50).getlength(n)>1300: rows.append(w)
            else: rows[-1]=n
        if len(rows)==2:
            ws=cap.split(); j=min(range(1,len(ws)),key=lambda j:abs(len(' '.join(ws[:j]))-len(' '.join(ws[j:])))); rows=[' '.join(ws[:j]),' '.join(ws[j:])]
        for k,r in enumerate(rows): text(d,(W/2,990-(len(rows)-1-k)*62),r,50,1,stroke=5)
    return im

def captions():
    out=[]
    for i,line in enumerate(lines):
        chunks=[[]]
        for w in line.split():
            chunks[-1].append(w)
            if w.rstrip('"')[-1:] in '.?!:' or (w[-1]==',' and len(' '.join(chunks[-1]))>24) or len(' '.join(chunks[-1]))>52: chunks.append([])
        ch=[' '.join(c) for c in chunks if c]
        tot=sum(len(c)+6 for c in ch); a=START[i]+PRE.get(i,0)+.15
        for c in ch:
            b=a+VO[i]*(len(c)+6)/tot; out.append((a,b,c)); a=b
    return out
CAPS=[]   # no captions, annotations only

def segment(i):
    n=int(round(SEG[i]*FPS)); st={}
    prev=None
    if i and i not in HARD and i not in DIP:
        ps={}; prev=visual(i-1,SEG[i-1]-1/FPS,ps)
        if 'c' in ps: ps['c'].close()
    wr=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-threads','2',f'seg/{i:02d}.mp4'],stdin=subprocess.PIPE)
    still=None
    for k in range(n):
        t=k/FPS
        fr=visual(i,t,st)
        if prev is not None and t<.45: fr=Image.blend(prev,fr,t/.45)
        if i==16 and t<PRE[16]: fr=ImageEnhance.Brightness(fr).enhance(.75)
        if i==16 and 0<=t-PRE[16]<.5:
            j=int(22*(1-(t-PRE[16])/.5)); fr=fr.transform((W,H),Image.AFFINE,(1,0,random.randint(-j,j),0,1,random.randint(-j,j)))
        if i in (1,18,32) and int(t*2.4)%2==0:
            fr=Image.blend(fr,Image.new('RGB',(W,H),(210,30,20)),.07)
        ov=overlay(i,t); fr=fr.convert('RGBA'); fr.alpha_composite(ov); fr=fr.convert('RGB')
        fade=1.0
        if i in DIP: fade=min(fade,cl(t/.35))
        if i+1 in DIP: fade=min(fade,cl((SEG[i]-t)/.35))
        if i==len(SEG)-1: fade=min(fade,cl((SEG[i]-t)/1.0))
        if fade<1: fr=Image.blend(Image.new('RGB',(W,H)),fr,fade)
        wr.stdin.write(fr.tobytes())
    wr.stdin.close(); wr.wait()
    if 'c' in st: st['c'].close()
    print('seg',i,flush=True); return i

if __name__=='__main__':
    os.makedirs('seg',exist_ok=True); os.makedirs(ROOT+'output',exist_ok=True)
    if sys.argv[1:]==['test']:
        ids=[0,2,3,4,8,9,15,17,22,23,24,26,30,32]
        sheet=Image.new('RGB',(1280,2520))
        for n,i in enumerate(ids):
            st={}; t=SEG[i]*.8; fr=visual(i,t,st).convert('RGBA'); fr.alpha_composite(overlay(i,t))
            sheet.paste(fr.convert('RGB').resize((640,360)),((n%2)*640,(n//2)*360))
            if 'c' in st: st['c'].close()
        sheet.save('test.png'); print(TOTAL)
    else:
        with ProcessPoolExecutor(6) as ex: list(ex.map(segment,range(len(SEG))))
        open('list.txt','w').write(''.join(f"file 'seg/{i:02d}.mp4'\n" for i in range(len(SEG))))
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-i','mix.wav','-c:v','copy','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT],check=True)
        print('total',TOTAL)
