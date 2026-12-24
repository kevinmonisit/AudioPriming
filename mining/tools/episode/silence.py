"""Mark real pauses: runs of quiet frames in the audio, matched to the gap between two transcript words."""
import json,subprocess,numpy as np
W='../'; SR=16000; H=160
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',W+'full.mp3','-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout,np.int16)/32768
n=len(a)//H; db=20*np.log10(np.sqrt((a[:n*H].reshape(n,H)**2).mean(1))+1e-7)
it=[x for x in json.load(open(W+'scribe.json'))['words'] if x['type']!='spacing']
q=db<-45; out=[]
mid=[(w['start']+w['end'])/2 for w in it]
for i in range(len(it)-1):
    lo,hi=int(mid[i]*100),int(mid[i+1]*100); best=(0,0); s=None
    for f in range(lo,hi+1):
        if f<hi and q[f]: s=f if s is None else s
        elif s is not None:
            if f-s>best[1]-best[0]: best=(s,f)
            s=None
    ms=(best[1]-best[0])*10
    if ms>=80: out.append({'after':i,'ms':ms,'from':best[0]/100,'to':best[1]/100,'same_speaker':it[i]['speaker_id']==it[i+1]['speaker_id']})
json.dump(out,open('pauses.json','w'))
print(len(it),'tokens;',len(out),'real pauses of 80 ms or more;',sum(p['ms']>=150 for p in out),'of 150 ms or more; speech level',round(float(np.percentile(db,60)),1),'dB')
