import numpy as np
from math import *
def manta():
 pts=[];tri=[]
 def patch(w,h,fn):
  base=len(pts)
  for j in range(h+1):
   for i in range(w+1):
    q=len(pts);pts.append(fn(i/w,j/h))
    if i<w and j<h:tri.extend([q,q+1,q+w+1,q+1,q+w+2,q+w+1])
 def body(u,v,side):
  x=u*2-1;a=abs(x)
  front=1.18-1.55*a**1.78+.093*exp(-((a-.185)/.074)**2)
  back=-.37-1.02*(1-a)**1.92-.13*exp(-((a-.11)/.067)**2)
  z=front+(back-front)*v
  thick=(.299*exp(-(a/.252)**2)+.076*(1-a))*sin(pi*v)**.56
  camber=.083*(1-a)*sin(pi*v)+.028*(1-v)
  return (x*3,camber+side*thick,z,x,v,side)
 for side in [-1,1]:patch(192,84,lambda u,v:body(u,v,side))
 for s in [-1,1]:
  def horn(u,v):
   a=(u-.5)*4.77;w=.19*(1-.48*v)
   return (s*(.44+.149*sin(3.43*v)+w*sin(a)),.026-.083*v+.078*v**4+w*(.36-cos(a))*.59, .862+.768*v-.066*cos(a)*v,u,v,2)
  patch(22,30,horn)
  for k in [3,4,5]:
   def eye(u,v):
    a=u*2*pi;b=(v-.5)*pi;r=[.1,.061,.036][k-3]
    return (s*([.596,.655,.685][k-3]+r*sin(b)),.039+r*cos(b)*sin(a)*.86,.975+r*cos(b)*cos(a)+.021*(k-3),u,v,k)
   patch(20,14,eye)
 def mouth(u,v):
  x=2*u-1
  return (.442*x,.025+.028*x*x+(.077-.056*x*x)*(2*v-1),1.187-.022*x*x+.027*sin(v*pi),u,v,6)
 patch(48,12,mouth)
 def tail(u,v):
  r=.056*(1-v)**1.48+.006
  return (r*cos(u*2*pi),r*sin(u*2*pi),-1.14-2.87*v,u,v,7)
 patch(12,62,tail)
 patch(16,12,lambda u,v:((u-.5)*.044*(1-v),.086+.265*v,-.76-.62*u-.25*v+.38*u*v,u,v,8))
 return np.array(pts,'f'),np.array(tri,'u4')
vert="""#version 330
in vec3 a,b;uniform mat3 R;uniform vec3 eye;uniform float t,F;uniform int mode;
uniform vec4 loc[16],pose[16];
out vec3 p,sc;out vec2 uv;flat out int part;flat out float id;
mat2 rot(float x){return mat2(cos(x),sin(x),-sin(x),cos(x));}
void main(){
 int i=gl_InstanceID;vec4 l=loc[i],v=pose[i];id=v.w;
 part=int(b.z);uv=b.xy;vec3 w=a;
 float k=abs(w.x)/3.;
 float beat=t*(1.29+.19*cos(id*3.1))+.69*sin(t*.64+id)+id*4.3;
 float phase=beat-2.25*k-.84*b.y+.17*sign(w.x)*sin(.71*t+id);
 if(abs(part)==1){
 float bend=sin(phase)*(.88+.13*sin(.47*t+id))+.12;
 w.y+=1.38*pow(k,1.72)*bend+.14*k*sin(phase-2.2*b.y)*b.y;
 w.x*=1.-.155*k*k*bend*bend;
 w.z+=.116*k*k*cos(phase);
 }
 if(part==7){w.x+=.31*b.y*sin(t*1.32-4.3*b.y+id);w.y+=b.y*(.11*sin(beat-3.4*b.y)-.19);}
 if(part==2)w.y+=.04*b.y*sin(beat+.54*sign(w.x));
 w.xy=rot(v.y)*w.xy;w.zy=rot(v.z)*w.zy;w.zx=rot(v.x)*w.zx;
 p=l.xyz+l.w*w;
 vec3 s=p-vec3(0,0,65);
 sc=vec3((s.x-.49*s.y)/21.,(s.z-3.64*s.y)/91.,-s.y/18.);
 vec3 world=p;world.y-=.062*p.z;
 if(mode==3)world-=2.*dot(world,normalize(vec3(0,1,.062)))*normalize(vec3(0,1,.062));
 vec3 q=R*(world-eye);
 gl_Position=mode==0?vec4(sc,1.):vec4(F*q.x,-F*q.y*1.77777778,q.z*1.0004-.10,q.z);
}"""
frag="""#version 330
in vec3 p,sc;in vec2 uv;flat in int part;flat in float id;
uniform vec3 eye;uniform sampler2D n;uniform sampler2DShadow sm;uniform int mode;uniform float t;out vec4 O;
float sat(float x){return clamp(x,0.,1.);}
void main(){
 if(mode==0){O=vec4(0);return;}
 vec3 cam=eye;if(mode==3)cam-=2.*dot(cam,normalize(vec3(0,1,.062)))*normalize(vec3(0,1,.062));
 vec3 V=normalize(cam-p+vec3(0,.062*p.z,0));
 vec3 N=normalize(cross(dFdx(p),dFdy(p)));if(dot(N,V)<0.)N=-N;
 vec3 sun=normalize(vec3(.49,1.,3.64));
 float lit=0.;for(int i=0;i<6;i++){float a=float(i)*2.4;lit+=texture(sm,sc*.5+.5+vec3(.00031*cos(a),.00031*sin(a),-.0011));}lit/=6.;
 vec2 st=uv*vec2(1.4,.6)+id*.337;
 vec4 a=texture(n,st*.39);vec4 f=texture(n,st*1.21);
 float x=abs(uv.x),y=uv.y;
 float m=.34*a.r+.21*a.g+.18*f.r+.16*f.b+.11*f.a;
 vec3 base=mix(vec3(.025,.067,.101),vec3(.119,.262,.31),sat(m*2.-.52));
 if(part==1){
 float shoulder=1.-smoothstep(.034,.056,abs(x-.237-.29*y+.048*(a.r-.51))+.32*max(0.,y-.27));
 float tip=smoothstep(.83,1.,x)*.22;
 float edge=1.-smoothstep(.003,.031,min(y,1.-y));
 base+=vec3(.63,.68,.66)*(shoulder*smoothstep(.045,.115,y)+.14*edge+tip*.46)*(.49+.92*m);
 base+=.064*smoothstep(.7,.86,a.b)*smoothstep(.25,.55,y);
 }
 if(part==-1){
 float border=smoothstep(.58,.86,x+.21*(a.r-.47))+.85*smoothstep(.73,.95,y+.11*a.r);
 base=mix(vec3(.72,.80,.78)*(.74+.43*m),base,sat(border));
 for(int i=0;i<5;i++){
 float h=float(i);float center=.194+.053*h+3.8*(x-.097)*(x-.097)+.004*sin(85.*x+h)+.006*sin(t*1.8+id);
 float g=abs(y-center);
 base*=1.-.44*(1.-smoothstep(.0,.016,g))*smoothstep(.019,.052,x)*(1.-smoothstep(.144,.19,x+.005*h));
 }
 base*=1.-.38*smoothstep(.76,.84,f.g)*smoothstep(.35,.51,y)*(1.-smoothstep(.12,.35,x));
 }
 if(part==2)base=mix(base,vec3(.64,.68,.65),smoothstep(.13,.33,uv.x)*(1.-smoothstep(.67,.87,uv.x)));
 if(part==4)base=vec3(.39,.31,.18);
 if(part==5)base=vec3(.013);
 if(part==6)base=mix(vec3(.038,.018,.021),vec3(.51,.52,.5),smoothstep(.33,.51,abs(y-.5)));
 float facing=sat(dot(V,N)),diff=sat(dot(N,sun)*.71+.29);
 float fres=pow(1.-facing,3.);
 float spec=pow(sat(dot(reflect(-sun,N),V)),part==5?104.:38.);
 if(part==-1){
 for(int k=0;k<18;k++){
  float j=float(k)+id*17.;
  vec2 uv0=vec2(.188*sin(j*15.132),.625+.187*sin(j*5.27));
  float r=length((uv-uv0)*vec2(1.,.39));
  base*=.19+.81*smoothstep(.002,.005+.003*abs(cos(j*3.1)),r);
 }
}
if(abs(part)==1)base*=.94+.13*f.a+.038*(a.b-.5);
 float caustic=texture(n,p.xz*.12+vec2(t*.006,t*.004)).r;
 vec3 color=base*(vec3(.45,.566,.646)*(.86+.29*N.y)+vec3(1.12,.91,.68)*lit*diff)*(.81+.35*caustic);
 color+=vec3(.175,.213,.229)*fres*(.33+.67*sat(N.y+.5))+vec3(.82,.705,.55)*spec*lit;
 if(part==5)color+=vec3(.84)*pow(sat(dot(N,normalize(V+vec3(-.2,.45,.32)))),77.);
 float thin=smoothstep(.24,.97,x);
 if(abs(part)==1){
 color+=vec3(.13,.24,.26)*thin*(.34+.66*fres);
 color+=vec3(.9,.62,.35)*lit*pow(sat(dot(-V,sun)),6.)*(.18+.67*thin);
 color+=vec3(.05,.16,.19)*smoothstep(.63,.82,a.b)*thin;
 }
 float d=length(cam-p+vec3(0,.062*p.z,0));
 O=vec4(mix(color,vec3(.78,.754,.71),1.-exp(-.0072*d)),1);
}"""
def routes(t):
 out=[]
 def add(k,x,y,z,scale,yaw,roll,pitch):
  if -6<z<200:out.append((x,y,z,scale,yaw,roll,pitch,k))
 z0=1.16*t+.42*sin(.21*t)
 x=.78*sin(.29*t)+.24*sin(.61*t)
 gap=6.75+2.1*sin(.219*t)-1.38*cos(.37*t)+.16*max(0,t-104)**1.43
 arrival=.5+.5*tanh((t-9.)*.47)
 gap=(1-arrival)*(t-2.65)*1.41+arrival*gap
 x=x*.76-.41*(1-arrival)
 add(0,x,1.59+1.68*(1-arrival)+.36*sin(.38*t)+.1*cos(1.3*t),z0+gap,.525+.071*(1-arrival),.187*cos(.29*t)+.104*cos(.61*t),.23*sin(.29*t),.084*cos(.38*t))
 for j,(when,lane,size) in enumerate([(26,.79,.33),(28,-.76,.31),(47,.18,.43),(64,-.84,.34),(80,.5,.37),(84,-.72,.29),(103,-.24,.43),(115,.68,.31)]):
  u=t-when
  z=1.16*when-(1.12+.13*cos(j))*u
  if -6<z-z0<65:
   out.append((lane+.28*sin(.53*u+j),3.38+.14*cos(.7*u+j),z,size,pi-.114*cos(.53*u+j),.18*sin(.64*u+j),-.074*sin(.7*u+j),j+1))
 return np.array(out,'f')
def setup(ctx):
 v,i=manta()
 p=ctx.program(vertex_shader=vert,fragment_shader=frag)
 vao=ctx.vertex_array(p,[(ctx.buffer(v.tobytes()),'3f 3f','a','b')],ctx.buffer(i.tobytes()))
 p['sm']=3;p['n']=0
 def update(t,R,eye,F):
  a=routes(t);p['R'].write(R.tobytes());p['eye']=eye;p['t']=t;p['F']=F
  z=np.zeros((16,8),'f');z[:len(a)]=a
  p['loc'].write(z[:,:4].tobytes());p['pose'].write(z[:,4:].tobytes())
  def draw(mode):
   p['mode']=mode;vao.render(instances=len(a))
  return draw
 return update
