"""Narration with the locked voice. usage: tts.py lines.json out_folder   (key in ELEVENCHIME_API_KEY)"""
import os,sys,json,time,urllib.request
def one(i,text,out):
    f=os.path.join(out,f'{i:02d}.mp3')
    if os.path.exists(f): return
    head={'x-api-key':os.environ['ELEVENCHIME_API_KEY'],'Content-Type':'application/json','User-Agent':'curl/8.0'}
    body={'provider':'elevenlabs_v4','model_id':'eleven_v4','voice_id':'asDeXBMC8hUkhqqL7agO','text':text,'stability':0.35,'similarity_boost':0.75,'style':0.35,'speed':1.08}
    for attempt in range(4):
        r=json.load(urllib.request.urlopen(urllib.request.Request('https://elevenchimetts.com/api/tts',json.dumps(body).encode(),head),timeout=90))
        if r.get('success'):
            data=urllib.request.urlopen(urllib.request.Request(r['audio_url'],headers={'User-Agent':'curl/8.0'}),timeout=90).read()
            open(f,'wb').write(data); return print(i,'ok')
        print(i,r.get('msg')); time.sleep(7)
if __name__=='__main__':
    lines=json.load(open(sys.argv[1],encoding='utf-8')); os.makedirs(sys.argv[2],exist_ok=True)
    for i,t in enumerate(lines): one(i,t,sys.argv[2])
