import numpy as np
from scipy.io.wavfile import read,write
from scipy.signal import sosfilt,butter,oaconvolve
sr,amb=read('tide.wav')
N=sr*120
rng=np.random.default_rng(112)
music=np.zeros((N,2),'f');fx=music.copy()
tau=2*np.pi
def emit(bus,start,z,pan=0):
 i=int(start*sr);n=min(len(z),N-i)
 for k,sg in enumerate([-1,1]):bus[i:i+n,k]+=(z*np.sqrt(1+sg*pan))[:n]
def noise(n,l,h):
 z=sosfilt(butter(3,[l,h],fs=sr,btype='bandpass',output='sos'),rng.normal(size=n))
 return z/z.std()
def bell(start,n,vol,p=0,glass=False):
 t=np.arange(sr*9)/sr;f=440*2**((n-69)/12)
 y=0
 for h,b in zip(([1,2.71,4.18,5.43] if glass else [1,2.002,3.006,4.013,5.022,7.054]),[1,.39,.21,.12,.09,.031]):
  y+=b*np.sin(tau*t*f*h)*np.exp(-t*(.45+.21*h))
 y+=.16*np.sin(tau*t*f*1.003)*np.exp(-.65*t)
 emit(music,start,y*vol*(1-np.exp(-t*330))*np.minimum(1,(9-t)*4),p)
chords=[[38,50,57,62,65,69,76],[34,46,53,62,65,69,72],[41,48,57,60,65,69,76],[36,48,55,62,64,67,74],[31,43,53,58,62,69,74],[33,45,52,57,62,64,69]]
for a,b,c,v in [(4,12,0,.63),(11,19,1,.65),(18,26,2,.72),(25,31,3,.86),(30,37,4,.58),(39,47,5,.75),(46,52,0,1),(51,57,1,.72),(56,64,2,.54),(63,70,3,.78),(69,76,4,.86),(75,83,1,1),(82,88,5,.85),(88.7,96,2,1.08),(95,102,3,.96),(101,108,0,1.19),(107,114,1,1.14),(113,120,2,.79)]:
 t=np.arange(int((b-a+2.4)*sr))/sr
 env=np.sin(np.pi/2*np.clip(t/2.35,0,1))**2*np.sin(np.pi/2*np.clip((t[-1]-t)/2.55,0,1))**2
 for j,n in enumerate(chords[c]):
  f=440*2**((n-69)/12)
  for k in [-1,1]:
   phase=tau*f*t*(1+k*(.0007 if j<2 else .0021))+.092*np.sin(tau*t*4.72+j)+rng.random()*tau
   z=np.sin(phase)+.28*np.sin(2*phase)+.13*np.sin(3*phase)+.057*np.sin(5*phase)
   emit(music,a,z*env*v*[.042,.021,.016,.015,.013,.011,.009][j]*(.86+.14*np.sin(t*1.48+j)),k*(.14 if j<2 else .72))
for a,seq in [(4.86,[69,76]),(12,[65,69,72]),(19,[76,72,69,67]),(29.6,[62,69,70]),(36.8,[81,88]),(41,[64,69,74,76]),(51.7,[65,72,69]),(58,[76,79,77]),(67,[62,69,72,74]),(74,[77,81,84]),(82,[76,74,69]),(89.4,[69,76,79,77]),(96,[72,79,81,76]),(102.9,[69,76,79,77]),(109,[65,72,76,77]),(114,[69,72,65])]:
 for i,n in enumerate(seq):bell(a+[0,1.34,2.04,3.43][i],n,(.042 if a==36.8 else .089)*(.88+.13*rng.random()),.47*np.sin(a+i),a==36.8)
for k in range(2):
 t=np.arange(sr*5)/sr
 ir=noise(len(t),170,4800)*np.exp(-t*1.42)*np.clip((t-.036)*18,0,1)
 ir=ir/np.linalg.norm(ir)
 music[:,k]+=.28*oaconvolve(music[:,k],ir.astype('f'))[:N]
for a,v,p in [(3,.82,-.3),(7,1,0),(26,.71,.79),(28,.64,-.73),(47,1,.18),(50,.85,-.17),(64,.72,-.82),(80,.83,.51),(84,.64,-.68),(89.45,1,0),(103,1.09,-.29),(115,.55,.6)]:
 t=np.arange(5*sr)/sr-2.5
 swell=np.exp(-(t/.73)**2)
 emit(fx,a-2.5,(noise(len(t),47,131)*.048*swell+noise(len(t),260,1800)*.023*np.exp(-((t-.14)/.38)**2))*v,.71*np.tanh(t*2)*np.sign(p+.05))
 u=np.maximum(t,0)
 emit(fx,a-2.5,v*.172*np.sin(tau*(41*u+7*(1-np.exp(-6*u))))*(1-np.exp(-40*u))*np.exp(-2.2*u),0)
for a in [37.6,57.5,90.2,94,99.3,105.5,111,116]:
 t=np.arange(sr*6)/sr
 for p in [-.86,.86]:
  emit(fx,a-2.5,(noise(len(t),155,920)*.013+noise(len(t),1300,5600)*.007)*np.sin(np.pi*t/6)**3,p)
T=np.arange(N)/sr
fade=np.clip((120-T)/3.8,0,1)[:,None]
dip=(1-.81*np.exp(-((T-88.21)/.72)**2)-.54*np.exp(-((T-6.53)/.32)**2))[:,None]
mix=(amb/32768*.57*dip+music*dip+fx)*fade
for name,y in [('score',music*fade),('master',mix)]:
 print(name,'peak,rms',np.abs(y).max(),y.std())
 write(name+'.wav',sr,y.astype('f'))
