import numpy as np,soundfile as sf,time,json,sys,threading,subprocess
from pedalboard import load_plugin
from eng import run
p=load_plugin('../dpf/bin/Cinder.vst3');print(len(p.parameters),'params',list(p.parameters)[:12])
x=sf.read('../web/di_chug.wav',always_2d=True)[0][:,0].astype(np.float32);S=np.stack([x,x])
t=time.time();y=p.process(S,48000,buffer_size=128);print('Ultimate 4x: %.2fx realtime load at 128 samples'%((time.time()-t)/(len(x)/48000)),'rms dB %.1f peak %.2f'%(20*np.log10(y.std()),abs(y).max()))
P={q['name']:q['cfg'] for q in json.load(open('presets.json'))}
p.record_mix=False;p.room=0;o=json.load(open('outdb.json'));p.reset();y=p.process(S,48000,buffer_size=256)[0]
h=sf.read('../web/v30.wav')[0][:4096].copy();k=np.cos(np.arange(1024)/1024*np.pi/2)**2;h[3072:]*=k;h/=np.sqrt((h**2).sum());r=np.convolve(run(x,P['Cinder Ultimate'],os_=4),h)[:len(x)]*.4*10**(o['Cinder Ultimate']/20)
best=min((np.sum((y[20000+d:200000+d]-r[20000:200000])**2)/np.sum(r[20000:200000]**2),d) for d in range(-5,70));print('error vs page engine %.5f at delay %d'%best)
# knob sweep clicks, topology change, silence
import inspect
s=.02*np.sin(2*np.pi*110*np.arange(4800)/48000).astype(np.float32);out=[];ph=0
for i in range(60):
    if i>=20 and i<50:p.gain=5+(i-20)*.1
    n=np.arange(ph,ph+480);ph+=480;z=(.02*np.sin(2*np.pi*110*n/48000)).astype(np.float32);out.append(p.process(np.stack([z,z]),48000,buffer_size=480,reset=False)[0])
o1=np.concatenate(out);d=abs(np.diff(o1,2));print('2nd diff: before %.4f during %.4f after %.4f'%(d[5000:9000].max(),d[9600:24000].max(),d[25000:].max()))
z=p.process(np.zeros((2,48000),np.float32),48000,buffer_size=256);print('silence',abs(z[:,24000:]).max())
for fs in(44100,96000):y=p.process(np.stack([x,x])[:, :fs*2],fs,buffer_size=512);print(fs,'rms %.1f'%(20*np.log10(y.std()+1e-9)),np.isfinite(y).all())
if len(sys.argv)>1:
    ev=threading.Event()
    def shot():
        time.sleep(3);subprocess.run('ffmpeg -loglevel error -y -f x11grab -video_size 1280x800 -i $DISPLAY -frames:v 1 ui.png',shell=True)
        subprocess.run('xdotool search --name Cinder getwindowgeometry; xdotool mousemove 200 190 click 1; sleep 1; ffmpeg -loglevel error -y -f x11grab -video_size 1280x800 -i $DISPLAY -frames:v 1 ui2.png',shell=True);ev.set()
    threading.Thread(target=shot,daemon=True).start();p.show_editor(ev)
