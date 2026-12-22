"""soothe.py in.wav out_base: warm, calm mix for sung phone recordings. Pitch is untouched."""
import sys, subprocess, json, wave, numpy as np
from scipy.signal import fftconvolve, butter, sosfiltfilt, sosfilt, stft, istft
from scipy.ndimage import gaussian_filter, uniform_filter1d
src, out = sys.argv[1:3]
SR = 48000
def ff(*a): subprocess.run(["ffmpeg","-v","error","-y",*a],check=True)
def read(p):
    w=wave.open(p); return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float64)/32768
def write(p,x):
    w=wave.open(p,"wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes()); w.close()
def loud(p):
    r=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","loudnorm=print_format=json","-f","null","-"],capture_output=True,text=True).stderr
    j=json.loads(r[r.rindex("{"):r.rindex("}")+1]); return float(j["input_i"]),float(j["input_tp"]),float(j["input_lra"])
ff("-i",src,"-vn","-ac","2","-ar",str(SR),"-c:a","pcm_s16le","_in.wav"); x=read("_in.wav")
bp=lambda x,a,b,o=2: sosfiltfilt(butter(o,[a,b],"band",fs=SR,output="sos"),x,axis=0)
rms=lambda v: np.sqrt((v**2).mean())
# 1. backing drone and room tone up to 4.5 dB quieter; the voice passes because it stands above them
f,t,Z=stft(x.T,SR,nperseg=4096,noverlap=3072); M=np.sqrt((abs(Z)**2).mean(0))
N=np.percentile(M,30,axis=1)[:,None]; r=M/(N+1e-12)
g=np.clip((r-1.2)/1.6,0,1); g=gaussian_filter(g,(1.2,2.5)); fl=10**(-4.5/20); G=fl+(1-fl)*g
_,y=istft(Z*G,SR,nperseg=4096,noverlap=3072); x1=y.T[:len(x)]; x1=np.vstack([x1,np.zeros((len(x)-len(x1),2))]); 
# 2. slow volume ride (+-3 dB): soft lines come up, strong ones ease back, breaths and gaps left alone
m=x1.mean(1); e=np.sqrt(uniform_filter1d(m**2,int(.4*SR))); act=e>np.percentile(e,40); ref=np.sqrt(np.mean(e[act]**2))
ride=np.clip(.45*20*np.log10(ref/(e+1e-9)),-3,3); ride[~act]=0; ride=uniform_filter1d(ride,int(.6*SR)); x1=x1*(10**(ride/20))[:,None]
write("_a.wav",x1*.8)
# 3. warm tone, soft levelling
ff("-i","_a.wav","-af","highpass=f=80,equalizer=f=190:t=q:w=0.8:g=1.5,equalizer=f=420:t=q:w=1:g=-1.5,equalizer=f=2600:t=q:w=0.7:g=2,"
   "acompressor=threshold=-22dB:ratio=1.6:attack=25:release=250:knee=8","-c:a","pcm_s16le","_b.wav"); d=read("_b.wav")
# 4. a breath of air the phone threw away (made from the voice's own overtones, very low)
b=bp(d,1800,4800); k=3/(np.percentile(abs(b),99.5)+1e-9); a=bp(np.tanh(b*k)/k,5500,11000); a*=10**(-31/20)*rms(d)/rms(a)
d=d+a
# 5. space: a long, dark, wide hall very low, plus one faint far echo
def hall(T,lo,hi,pre,seed):
    n=int(T*1.3*SR); tt=np.arange(n)/SR; ir=np.random.default_rng(seed).standard_normal((n,2))*(10**(-3*tt/T)*np.minimum(1,tt/.05))[:,None]
    q=sosfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),d,axis=0); w=np.stack([fftconvolve(q[:,c],ir[:,c])[:len(d)] for c in (0,1)],1)
    p=int(pre*SR); w=np.vstack([np.zeros((p,2)),w[:-p]]); return w/rms(w)*rms(d)
mix=d+hall(2.4,260,3600,.04,1)*10**(-15.5/20)
q=bp(d,350,2800); p=int(.42*SR); ec=np.zeros_like(d); ec[p:]=q[:-p][:,::-1]; mix+=ec*10**(-22/20)
n1,n2=int(.3*SR),int(1.6*SR); mix[:n1]*=np.linspace(0,1,n1)[:,None]; mix[-n2:]*=(np.cos(np.linspace(0,np.pi,n2))/2+.5)[:,None]
mix*=.5/abs(mix).max(); write("_mix.wav",mix); i=loud("_mix.wav")[0]
ff("-i","_mix.wav","-af",f"volume={-15.5-i:.2f}dB,aresample=192000,alimiter=limit=0.84:attack=6:release=120:level=0,aresample={SR}","-c:a","pcm_s16le",out+".wav")
print("LUFS, peak, range:",loud(out+".wav"))
