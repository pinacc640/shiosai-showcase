import numpy as np,cv2
from PIL import Image,ImageFont,ImageDraw
from math import *
from random import Random
rng=Random(8);U=rng.uniform;pick=rng.choice
rg=np.random.default_rng(414)
V=[];X=0;Z=0;A=0
def orient(x,z,a=0):
 global X,Z,A
 X,Z,A=x,z,a
def pt(x,y,z):return (X+x*cos(A)+z*sin(A),y,Z-x*sin(A)+z*cos(A))
def color(c):return tuple(v/255 for v in bytes.fromhex(c)) if isinstance(c,str) else c
def quad(a,b,c,d,col,m=0,l=1):
 co=tuple(k*l for k in color(col))
 vs=[(*pt(*p),*co,m,u,v) for p,u,v in [(a,0,1),(b,1,1),(c,1,0),(d,0,0)]]
 V.extend(vs[j] for j in (0,1,2,0,2,3))
def panel(x,y,z,w,h,col,m=0):
 quad((x-w/2,y-h/2,z),(x+w/2,y-h/2,z),(x+w/2,y+h/2,z),(x-w/2,y+h/2,z),col,m)
def box(x,y,z,w,h,d,col,m=0):
 a,b=x-w/2,x+w/2;c,e=y-h/2,y+h/2;f,g=z-d/2,z+d/2
 panel(x,y,f,w,h,col,m)
 for i in [a,b]:quad((i,c,f),(i,c,g),(i,e,g),(i,e,f),col,m,.69)
 for i,j in [(c,.39),(e,1.24)]:quad((a,i,f),(b,i,f),(b,i,g),(a,i,g),col,m,j)
 panel(x,y,g,w,h,col,m)
def rod(a,b,r,col,m=0,N=5,r2=None):
 a=np.array(a);b=np.array(b);v=b-a;v=v/np.linalg.norm(v);u=np.cross(v,[0,1,0] if abs(v[1])<.9 else [1,0,0]);u/=np.linalg.norm(u);w=np.cross(v,u)
 for j in range(N+1):
  p=u*cos(2*pi*j/N)+w*sin(2*pi*j/N);c=a+p*r;d=b+p*(r if r2==None else r2)
  if j:quad(e,c,d,f,col,m,.81+.24*p[1]+.18*p[0])
  e,f=c,d
def laundry(x,width,key):
 r=Random(key+418)
 height=5.35
 span=width*.5+.11
 for side in [-1,1]:
  a=x+side*span
  rod((a,4.52,-.98),(a,5.43,-.98),.022,'818788',1,7)
  rod((a,height,-.98),(a,height,-.717),.017,'969a98',1,7)
 rod((x-span-.05,height,-.73),(x+span+.05,height,-.73),.019,'aaaead',1,9)
 def drape(cx,w,h,col,shirt,pattern):
  z=-.73
  if shirt:
   rod((cx,height-.013,z+.027),(cx,height-.106,z),.008,'c8c5ba')
   for h1 in range(9):
    def hook(a):return (cx,height+.027*sin(a),z+.027*cos(a))
    rod(hook(h1*.42),hook((h1+1)*.42),.006,'c8c5ba')
   for sign in [-1,1]:rod((cx,height-.097,z),(cx+.202*sign,height-.169,z),.01,'c7b59a')
  else:
   for sign in [-1,1]:box(cx+sign*w*.38,height,z-.012,.027,.09,.062,'c5c9c0')
  def surface(f,n,m,tint,trim=False):
   rows=[[f(i/n,j/m) for i in range(n+1)] for j in range(m+1)]
   for j in range(m):
    for i in range(n):
     quad(rows[j][i],rows[j][i+1],rows[j+1][i+1],rows[j+1][i],tint,12,.72 if j==m-1 or (trim and j==0) else 1)
  if shirt:
   w=min(w,.456)
   def torso(u,v):
    a=2*pi*u;xx=cos(a);d=sin(a)
    edge=.42+.58*min(1,v*5.5)
    X=w*.50*xx*edge*(1-.062*sin(v*pi))+.012*v*v*sin(key)
    y0=.092+.065*abs(xx)+(.104 if d<0 else .035)*abs(d)**3
    Y=height-y0-(h-y0)*v+.014*v*cos(4*a+key)
    Z=z+.046*d*(.71+.29*edge)+abs(d)*(.013*sin(12*xx+v*2+key)+.009*cos(19*xx-v*4))*edge-.018*v
    return cx+X,Y,Z
   surface(torso,44,32,col,True)
   for side in [-1,1]:
    def sleeve(u,v):
     a=2*pi*u
     return (cx+side*w*(.31+.359*v+.11*cos(a)),height-.232-.182*v+.079*cos(a),z+.048*sin(a)-.013*v+.007*sin(3*a+v*4))
    surface(sleeve,18,12,col)
  else:
   def cotton(u,v):
    a=2*u-1
    return cx+w*.5*a,height+.023-h*v+.019*v*sin(9*a+key)-.063*(1-a*a)*sin(pi*v),z-.024-(.018*sin(12*a+v*3)+.023*cos(6*a-v*2)+.016*sin(19*a+key))*min(1,v*6)-.046*v*v
   surface(cotton,48,36,col)
   surface(lambda u,v:(cx+w*(u-.5),height+.023-.19*v,z+.024+.009*v*sin(24*u)),28,6,col)
   surface(lambda u,v:(cx+w*(u-.5),height+.023+.009*sin(v*pi),z+.024*cos(v*pi)),28,6,col)
 if key%3:
  drape(x-.36,min(width-.65,1.27),1.39,r.choice(['eae4d9','d2dedb','eeeae1']),False,key%2)
  drape(x+span-.34,.425,.86,r.choice(['48617a','fff3de','8ca1a5']),True,0)
 else:
  for j in range(3):drape(x+(j-1)*span*.65,min(.435,span*.424),r.uniform(.72,.94),['e5e2d4','89a2ad','384455'][j],True,j==1)
def home(side,z,w,idx):
 first=len(V)
 x=side*U(4.65,6.4);orient(x,z,side*pi/2)
 h=U(5.6,6.95)+[.5,-.43,.28,-.72,.11,.38,-.4][idx];wall=pick(['cebfa6','ede4ce','aaa493','b4b6ac','dbd5c9','7f7264'])
 W=w*.5;roof=pick(['464b51','353b40','4c5553','55423d'])
 box(0,h/2,3,w,h,6,wall,1)
 box(0,.235,3,w+.1,.47,6.1,'68665d',1)
 if idx%3==1:
  for j in range(int(w/.108)):
   i=-W+.054+j*.108
   box(i,1.56,-.027,.101,2.82,.056,['57493b','625142','524539','4c433a'][j*j%3],4)
  box(0,3.01,-.124,w,.144,.31,'343433')
 if idx%3:
  for j in range(1,int(h/.183)):
   box(0,j*.183,-.012,w,.014,.031,wall,1)
 for s in [-1,1]:
  a=3+s*3.61
  quad((-W-.38,h,a),(W+.38,h,a),(W+.38,h+1.42,3),(-W-.38,h+1.42,3),roof,3)
  box(0,h-.084,a,w+1,.178,.16,'343537')
  for i in range(17):
   y=h+i*.0835;b=a-s*i*.212
   box(0,y,b,w+.85,.049,.09,roof,3)
  for i in range(13):
   box(s*(W+.032),h+i*.106,3,.074,.11,6-i*.47,wall,1)
  rod((s*(W-.19),0,-.12),(s*(W-.19),h,-.12),.052,'64635a')
  rod((s*(W-.19),h,-.12),(s*(W-.19),h,-.61),.052,'64635a')
 for j in range(2):
  for k in [-1,1]:
   u=k*W*.48;y=1.61+j*2.95
   frame=pick(['4c4239','787267','35383a'])
   wid=U(1.52,2.49);ht=U(1.28,1.93)
   if j==0 and k==-1:
    box(u,1.24,-.08,1.45,2.37,.17,'3d3024',4)
    for i in range(16):box(u-.68+.09*i,1.24,-.18,.026,2.31,.043,'735d49')
    box(u+.53,1.08,-.24,.041,.42,.051,'c4c1ac')
    box(u,.12,-.42,1.81,.24,.87,'939187',1)
    box(u,2.55,-.5,2.39,.11,1.12,'414340')
    continue
   box(u,y,-.059,wid+.14,ht+.15,.13,frame)
   for i in [-1,1]:panel(u+i*wid*.25,y,-.131,wid*.5-.045,ht,pick(['475157','44494b','384147','6e716b']),2)
   for edge in [-1,0,1]:
    box(u+edge*wid*.5,y,-.157,.043,ht+.054,.056,frame)
   for edge in [-1,1]:
    box(u,y+edge*ht*.5,-.156,wid,.038,.068,frame)
   if (idx+side+k+j*3)%5==0:
    length=ht*(.32+.09*(idx%4))
    box(u,y+ht*.5-length*.5,-.197,wid,length,.027,'a1927b',4)
    for h1 in range(int(length/.046)):box(u,y+ht*.5-h1*.046,-.219,wid,.009,.015,'655d4e',4)
   box(u+.045,y-.03,-.194,.019,.136,.034,'aeaaa0')
   box(u,y-ht/2-.09,-.14,wid+.23,.081,.26,frame)
   box(u,y+ht/2+.175,-.235,wid+.39,.092,.55,frame)
   if j and U(0,1)<.76:
    box(u,3.41,-.48,wid+.53,.18,1.04,'878780')
    for i in range(22):box(u+(i-10.5)*(wid+.43)/21,3.99,-.98,.024,1.05,.029,frame)
    box(u,4.53,-.98,wid+.54,.055,.062,frame)
    for edge in [-1,1]:
     xx=u+edge*(wid+.43)*.5
     box(xx,4.53,-.54,.044,.052,.91,frame)
     for l in range(6):box(xx,3.99,-.91+l*.14,.023,1.05,.024,frame)
    key=int(z*10)+k+side*3
    if (key%5 in [0,2] or 40<z<45) and h>5.58:laundry(u,wid,key)
 for j in range(2):
  u=W-.9-j*1.02
  box(u,.56,-.29,.86,.61,.49,'c6c1af',1)
  panel(u-.092,.56,-.544,.52,.52,'85847c',5)
  for i in range(7):panel(u+.29,.46+i*.038,-.545,.11,.017,'45463f')
 for i in range(2):
  u=-W+.55+i*.36;box(u,1.57,-.154,.272,.42,.29,'969388')
  rod((u,.25,-.142),(u,2.93,-.142),.021,'77766d')
 for u in [-W+.4,W-.4]:
  for j in range(6):
   box(u,.46+j*.89,-.153,.136,.027,.116,'494c49')
  for j in range(2):
   rod((u+.117*j,.38,-.17),(u+.117*j,3.9,-.17),.014,'4b504f')
  box(u,1.32,-.235,.187,.256,.103,'60635b')
 for j in range(6):
  box(-W+.46+j*.131,2.46,-.076,.107,.081,.113,'36312b')
 if idx%2==0:
  for i in range(33):
   box(1.71+(i-16)*.065,1.55,-.27,.021,1.93,.035,'453c33')
  for h1 in [.61,1.61,2.46]:box(1.71,h1,-.264,2.16,.044,.039,'453c33')
 # return face
 orient(x+side*3,z-W)
 for i in [-1,1]:
  for j in [1.55,4.39]:
   box(i*1.43,j,-.058,1.8,1.54,.14,'383936')
   for c in [-1,1]:panel(i*1.43+c*.416,j,-.131,.785,1.38,'475358',2)
   box(i*1.43,j+.84,-.28,2.18,.092,.6,'373a38')
   for k in range(7 if idx%3 else 0):box(i*1.43-.84+k*.28,j-.54,-.225,.018,.51,.032,'534f43')
   box(i*1.43,j,-.158,.044,1.45,.057,frame)
   if idx%3:box(i*1.43,j-.28,-.23,1.89,.033,.043,'534f43')
 for i in [-1,1]:
  u=i*1.44
  for j in range(2):
   y=1.55+j*2.84
   for k in [-1,1]:
    box(u+k*.863,y,-.135,.046,1.54,.143,'5a5951')
   box(u,y-.81,-.16,1.94,.11,.38,'585b56')
  if idx%2:
   for j in range(15):box(u-1+j*.143,3.95,-.59,.029,1.05,.03,'413e35')
   box(u,3.42,-.33,2.09,.11,.64,'5a594d')
   box(u,4.48,-.59,2.09,.056,.051,'514d43')
 for k in [-1,1]:
  rod((k*2.71,0,-.152),(k*2.71,h,-.152),.056,'67695e',1,8)
  for j in range(6):box(k*2.71,.32+j*.9,-.15,.16,.054,.15,'4c4d42')
 orient(x,z,side*pi/2)
 box(0,-.31,3,w+.11,.63,6.15,'717267',1)
 for i in range(first,len(V)):
  v=V[i];V[i]=(v[0],v[1]+.062*(v[2]-z)+.105,*v[2:])
 orient(side*3.57,z,side*pi/2)
 N=int(w/.41)
 for i in range(N):
  u=(i-(N-1)/2)*.41
  if abs(u+W*.48)<.98:continue
  for j in range(5+idx%2):
   box(u,.12+j*.2,0,.406,.196,.168,pick(['928f83','89887f','918f86','82837a']),1)
  box(u,1.06+idx%2*.2,0,.41,.069,.207,'79786e',1)
  if idx%2==0:
   for k in range(3):box(u-.14+k*.14,1.39,0,.021,.66,.022,'4b5050')
   box(u,1.72,0,.41,.05,.052,'464744')
 box(-W*.48+1.05,.91,-.15,.44,.3,.16,pick(['813826','33383b','706a5f']))
 panel(-W*.48+1.05,.98,-.239,.35,.046,'1e2121')
for side in [-1,1]:
 for i,(z,w) in enumerate([(2,7.6),(10.4,8.1),(24.6,7.5),(33,7.6),(42,8.4),(51,7.5)]):
  home(side,z,w,i+(side==1))
 for i,z in enumerate([60,69,78,92,101,110,119,128,137]):
  if (side,z) not in [(-1,69),(1,110),(1,119),(-1,137)]:home(side,z,U(6.7,8.55),(i+side)%7)
orient(0,0)
quad((-40,0,-9),(13,0,-9),(13,0,145),(-40,0,145),'585857',6)
for side in [-1,1]:
 for i in range(-6,144):
  if 15<=i<20 or 82<=i<88:continue
  box(side*3.18,.017,i+.5,.365,.045,.989,'99998e',1)
  box(side*3.42,.068,i+.5,.113,.16,.99,'a9a69b',1)
  if i%4==0:
   box(side*3.18,.043,i+.5,.316,.011,.51,'222424')
   for q in range(13):box(side*3.18,.05,i+.267+q*.039,.31,.016,.018,'616564')
  box(side*2.62,.004,i+.5,.124,.005,1,'d8d6c9',7)
 for z in [14.91,20.16]:
  box(side*8,.005,z,10.3,.008,.14,'e2e1d5',7)
for i in range(8):box((i-3.5)*.63,.005,13.36,.314,.008,1.65,'dfddcd',7)
box(0,.005,11.35,5.11,.009,.32,'e6e2d8',7)
for x,z in [(-1,3),(1.51,21),(-.36,37)]:
 for j in range(48):
  t=2*pi*j/48;u=t+2*pi/48
  quad((x,.011,z),(x+.324*cos(t),.011,z+.324*sin(t)),(x+.324*cos(u),.011,z+.324*sin(u)),(x,.011,z),'373735',8)
poles=[(-3.01,6.8),(3.02,14.55),(-3.06,20.6),(3,30),(-3,37),(3.05,47),(-3,54)]+[(3*(-1)**i,62+8*i) for i in range(10)]
for x,z in poles:
 rod((x,0,z),(x,10.21,z),.168,'838278',1,16,.106)
 for y in [1.8,3.9,4.81,5.35,6.4,7.5,8.8,9.7]:
  rod((x,y,z),(x,y+.083,z),.165,'41423c',0,12)
 for y in [6.43,8.8,9.74]:
  box(x,y,z,1.86,.081,.097,'494b48')
  for k in [-.84,0,.84]:
   for j in range(3):box(x+k,y+.08+j*.06,z,.123,.052,.121,'b8b9aa')
 for k in [-1,1]:
  rod((x+.38*k,7.1,z),(x+.38*k,7.89,z),.231,'737973',1,12)
  box(x+.38*k,7,z,.5,.089,.47,'53534b')
  box(x+.38*k,7.89,z,.49,.061,.46,'70746b')
 box(x,4.35,z-.19,.26,.57,.17,'717674')
 for j in range(7):rod((x,.71+j*.104,z),(x,.813+j*.104,z),.169,'c48e29' if j%2 else '232423',0,14)
 for j in range(10):
  rod((x-.18,2.75+j*.39,z),(x+.18,2.75+j*.39,z),.019,'575754',0,5)
 box(x,2.22,z-.165,.156,.21,.023,'dfded3')
 for j in range(6):panel(x,2.16+j*.023,z-.18,.121,.01,'3d3e3b')
def cable(a,b,drop,r):
 for j in range(23):
  t=j/22;p=np.array(a)*(1-t)+np.array(b)*t-[0,drop*4*t*(1-t),0]
  if j:rod(q,p,r,'28272a',0,3)
  q=p
for i,(x,z) in enumerate(poles):
 for j in range(12):
  h=[9.98,9.03,6.64,5.41][j//3];off=(j%3-1)*(.8 if j<9 else .12)
  a,b=poles[i-2] if i>1 else (x,z-20)
  cable((a+off,h,b),(x+off,h,z),U(.54,1.35),.017 if j<9 else .031)
 for j in range(4):cable((x,5.46+j*.085,z),(-x*1.64,5.6+j*.13,z+U(1,5)),U(.42,.89),.016)
