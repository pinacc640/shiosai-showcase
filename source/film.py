from streetlife import *
import moderngl as gl,sys,subprocess,time
from scipy.interpolate import CubicSpline
film='film' in sys.argv
W,H=(1920,1080) if film or 'depth' in sys.argv or 'hd' in sys.argv else (1024,576)
ctx=gl.create_standalone_context()
def tex(a,i):
 tx=ctx.texture((a.shape[1],a.shape[0]),a.shape[2],np.ascontiguousarray(a).tobytes(),alignment=1)
 tx.build_mipmaps();tx.use(i);return tx
def noise(n):
 return cv2.resize(np.tile(rg.normal(size=(n,n)).astype('f'),(3,3)),(3072,3072),interpolation=cv2.INTER_CUBIC)[1024:2048,1024:2048]
ns=tex(np.clip(np.stack([sum(noise(4<<i)*.69**i for i in range(9))*.66,noise(32),noise(213),noise(1024)],2)*48+128,0,255).astype('u1'),0)
def photo(f):return cv2.imread(f+'.jpg')[:,:,::-1]
road=tex(photo('asphalt_02_Diffuse'),9)
roughness=cv2.imread('asphalt_02_Rough.jpg',0)
print('roughness',roughness.shape,roughness.mean())
rn=tex(np.dstack((photo('asphalt_02_nor_gl'),roughness)),10)
wall=tex(photo('grey_plaster_Diffuse'),11)
wn=tex(photo('grey_plaster_nor_gl'),12)
cement=tex(photo('concrete_wall_004_Diffuse'),13)
skydata=cv2.imread('kloppenheim_06_puresky_hdri.hdr',-1)[:,:,::-1]
dome=tex(np.uint8(np.clip((skydata/(.55+skydata))**.55*255,0,255)),14)
paint=tex(np.array(stencil)[:,:,None],8)
lf=tex(leaves[:,:,None],1);sign=tex(np.array(atlas),2)
sh=ctx.depth_texture((4096,4096));sh.repeat_x=sh.repeat_y=False;sh.compare_func='<='
sf=ctx.framebuffer(depth_attachment=sh)
rw,rh=int(W*1.25),int(H*1.25)
depth=ctx.depth_texture((rw,rh));depth.compare_func=''
col=ctx.texture((rw,rh),4,dtype='f2');col.repeat_x=col.repeat_y=False
fb=ctx.framebuffer(col,depth);out=ctx.simple_framebuffer((W,H))
vs="""#version 330
uniform vec3 eye;uniform mat3 R;uniform float t,F;uniform int mode;
in vec3 pos,co;in float mat;in vec2 uv;out vec3 p,c,sc;out vec2 tc;flat out int m;
void main(){
p=pos;c=co;tc=uv;m=int(mat);
if(m==17){
 float gust=.60+.39*sin(t*.84+.58*p.z);
 p.x+=tc.x*tc.x*gust*(.022*sin(t*2.38+p.z*1.6+p.y)+.011*sin(t*5.+p.x*6.));
 p.y+=.014*tc.x*gust*cos(t*3.8+p.z*3.+p.y*6.);
}
if(m==12){
 float v=clamp((5.12-p.y)/1.22,0.,1.);
 p.y+=.022*v*v*sin(t*2.1+p.z*2.4);p.x+=sign(p.x)*v*v*(.091*sin(t*1.8+p.z*2.3-v*1.8)+.03*sin(t*2.7+p.z*6.+p.y*4.));
}
vec3 s=p-vec3(0,0,65);
sc=vec3((s.x-.49*s.y)/21.,(s.z-3.64*s.y)/91.,-s.y/18.);
vec3 world=p;world.y-=.062*p.z;
if(mode==3)world-=2.*dot(world,normalize(vec3(0,1,.062)))*normalize(vec3(0,1,.062));
vec3 q=R*(world-eye);
gl_Position=mode==4?vec4((pos.z-72.)/76.,pos.y/6.-1.,eye.x*pos.x/14.,1.):mode==0?vec4(sc,1.):vec4(F*q.x,-F*q.y*1.77777778,q.z*1.0004-.10,q.z);
}"""
fs="""#version 330
uniform sampler2D barktex,faces;uniform sampler2D road,rn,wall,wn,cement,dome;uniform sampler2D paint,n,l,sg,mirror,wet;uniform vec2 size;uniform float t;uniform sampler2DShadow sm;uniform int mode;uniform vec3 eye;
in vec3 p,c,sc;in vec2 tc;flat in int m;out vec4 O;
void main(){
if(mode==4&&eye.x*p.x<1.8)discard;
if(mode==3&&p.y<.02)discard;if(m==16&&texture(paint,tc).r<.48)discard;float leaf=1.;
if(m==9){leaf=texture(l,tc).r;if(leaf<.32)discard;}
if(mode==0){O=vec4(0);return;}
vec3 N=normalize(cross(dFdx(p),dFdy(p)));
vec3 r=normalize(p-eye-vec3(0,.062*p.z,0));if(dot(N,r)>0.)N=-N;
vec3 sun=normalize(vec3(.49,1.,3.64));
vec3 s=sc*.5+.5;s.z-=.00072;
float lit=0.;
for(int j=0;j<8;j++){float a=float(j)*2.4;lit+=texture(sm,s+vec3(cos(a),sin(a),0.)*.00021*sqrt(float(j)));}
lit*=.125;
vec2 st=abs(N.y)>.6?p.xz:vec2(p.x+p.z,p.y);
vec4 a=texture(n,st*.134);vec4 b=texture(n,st*.792);
vec3 C=c;
float ao=.63+.37*smoothstep(0.,1.,p.y);
vec2 asphalt=mat2(.992,.126,-.126,.992)*p.xz*.32;
vec4 grit=texture(rn,asphalt);
if(m==6||m==7||m==16){
 vec3 bitumen=texture(road,asphalt).rgb;
 if(m==6)C*=clamp(bitumen*3.25,.22,1.94);
 else C*=.67+bitumen;
 N=normalize(N+.61*vec3(grit.r-.5,0.,grit.g-.5));
}
if(m==1||m==0||m==4){
 vec2 coord=st*vec2(.32,-.32);
 vec3 wc=texture(wall,coord).rgb;
 vec3 cc=texture(cement,coord*.69).rgb;
 C*=mix(wc*1.94,cc*2.31,m==1?.31:.74);
 vec2 bump=texture(wn,coord).rg-vec2(.5,.46);
 N=normalize(N+.42*vec3(bump.x*abs(N.z),bump.y,bump.x*abs(N.x)));
}
float nd=max(0.,dot(N,sun));
if(m==1||m==4||m==3){
float streak=texture(n,st*vec2(.41,.035)).r;
C*=.61+.36*a.r+.32*streak+.19*b.b;
C*=.78+.22*smoothstep(.02,.15,min(tc.x,1.-tc.x));
}
if(m==2){
vec3 refl=reflect(r,N);
C=mix(C*.46,vec3(.61,.76,.86),.55*smoothstep(-.35,.35,refl.y)+.2*a.r);
C*=.77+.17*smoothstep(.38,.54,a.r);nd*=.11;
vec2 look=vec2(.5916+atan(refl.x,refl.z)/6.283,.474-asin(clamp(refl.y,-1.,1.))*.318+.085);
C=mix(C,textureLod(dome,look,2.).rgb,.31*smoothstep(-.17,.33,refl.y));
}
if(m==2&&abs(p.z-20.37)<.02&&mode==1){
 vec2 u=(p.xy-vec2(3.43,3.29))/.426;
 vec2 ray=vec2(-u.x,-u.y)*(.33+.14*dot(u,u));
 C=.085+textureLod(mirror,.5+ray,1.3).rgb*1.58;
 nd=.31;
}
if(m==5&&length(tc-.5)<.49)C*=.24+.51*abs(cos(tc.y*91.));
if(m==6||m==7||m==8||m==16){
ao=.75+.25*smoothstep(2.9,2.,abs(p.x));
float grain=textureLod(n,p.xz*.36,.04).a;
float mark=.47+.51*a.r+.2*b.g+.51*(grain-.5)+.17*(b.a-.5);
if(m==6){
 mark+=.36*(texture(n,p.xz*1.17).b-.5);
 mark*=.83+.19*smoothstep(.0,.23,abs(abs(p.x)-1.46));
}
if(m==7||m==16)C=mix(vec3(.32),C,smoothstep(.416,.611,b.b*.45+a.r*.36+grain*.19));
C*=mark;
if(m==8)C*=.55+.37*sin(length(fract(st*13.)-.5)*7.);
}
if(m==9){C*=.5+.84*leaf;nd=.19+.25*a.b;C*=vec3(1.04,1.,.91);}
if(m==20&&textureLod(sg,vec2(tc.x,tc.y*.125),.6).g<.39)discard;
if(m>=20)C=textureLod(sg,vec2(tc.x,(float(m-20)+tc.y)*.125),1.).rgb;
if(m==1)C*=.76+.39*texture(n,st*vec2(.18,.032)).r;
if(m==9)C*=.75+.36*texture(n,p.xy*.123).r;
float sideOcclusion=smoothstep(2.55,3.6,abs(p.x));
ao*=1.-.34*sideOcclusion*exp(-max(0.,p.y)*1.5);
ao*=.81+.19*smoothstep(0.,2.7,p.y);
if(m==1&&p.y<1.3){
 float n1=texture(n,st*vec2(.091,.034)).r;
 C*=.64+.61*n1;
 C=mix(C,C*vec3(.54,.62,.29),smoothstep(.61,.8,n1+.18*(a.b-.5)+.13*(b.b-.5)));
}
vec3 L=C*(vec3(.342,.42,.476)*ao*(.72+.28*max(0.,N.y))+vec3(2.07,1.59,.97)*lit*nd);
float d=length(p-eye-vec3(0,.062*p.z,0));
if(m==0&&p.y>4.55&&c.r<.205)L=mix(L,vec3(.84,.807,.74),.85*smoothstep(13.,42.,d));
if(m==14)L=vec3(3.,1.81,.62);
if(m==15)L=vec3(.5,.85,.97);
if(m==17){
 float vein=exp(-abs(tc.y-.5)*43.);
 vein+=.36*pow(abs(cos(19.*tc.x-7.*abs(tc.y-.5))),14.);
 C*=.71+.41*smoothstep(2.,5.2,p.y)+.17*a.b;
 float trans=pow(max(0.,dot(r,sun)),4.);
 L=C*(.69+.19*N.y+lit*(.38+.91*abs(dot(N,sun))+1.4*trans))*(.86+.24*tc.x+.18*vein);
 L+=vec3(.22,.19,.07)*lit*trans;
 }
if(m==1||m==4){
float grime=texture(n,st*vec2(.35,.038)).r;
L*=.82+.28*grime+.23*(b.b-.5);
L*=1.-.43*smoothstep(.0,.68,.73-p.y+.43*(grime-.5));
}
if(m==18){
 vec3 bark=texture(barktex,vec2((p.z+p.x)*1.15,-p.y*.67)).rgb;
 L*=.29+2.08*bark;
}
if(m==12){
 float thread=texture(n,p.zy*1.9).a;
 L=L*(.88+.18*thread)+C*(.12+.15*lit)*(.86+.21*N.y);
}
if(m==2&&abs(p.z-20.37)>.05&&mode!=4){
 vec3 dir=reflect(r,N);
 float id=fract(sin(floor(p.z*.141)*22.7+floor(p.y*.32)*13.+floor(p.x*.135)*7.)*531.61);
 float fr=pow(1.-clamp(abs(dot(r,N)),0.,1.),3.);
 vec2 pos=p.zy+dir.zy*min(84.,(abs(p.x)+4.9)/max(.09,abs(dir.x)));
 float side=step(0.,p.x);
 vec2 coords=vec2((pos.x+4.)/152.,(.5*clamp(pos.y/12.,.001,.999))+.5*side);
 vec4 opposite=textureLod(faces,coords,.55+.9*fr);
 vec2 skyuv=vec2(.5916+atan(dir.x,dir.z)/6.283,.559-asin(clamp(dir.y,-1.,1.))*.318);
 vec3 sky=textureLod(dome,skyuv,1.6).rgb;
 vec3 ref=mix(sky,opposite.rgb,opposite.a*step(0.,pos.x)*step(pos.x,147.)*step(pos.y,12.));
 float slide=tc.x+.112*dot(dir,vec3(N.z,0.,-N.x));
 float curtain=.75+.16*cos(slide*42.+id*9.)+.073*cos(slide*83.);
 float opening=smoothstep(.02,.058,abs(slide-.44)-id*.28);
 vec3 indoor=(id>.79?vec3(.79,.55,.28):vec3(.23,.25,.253))*curtain*(.26+.74*opening);
 indoor*=.59+.41*smoothstep(0.,.19,tc.y);
 L=mix(indoor,ref*vec3(.76,.91,.96),.36+.56*fr);
 L*=.94+.1*texture(n,st*vec2(.53,.064)).g;
}
float vend=exp(-dot(p-vec3(-3.42,1.29,13.9),p-vec3(-3.42,1.29,13.9))*1.98);
L+=vend*C*vec3(1.,1.22,1.34);
if(m==6||m==7||m==8||m==16){
 vec2 x=p.xz;
 vec4 g=texture(n,x*.087);
 float puddle=smoothstep(.53,.68,g.r+.21*(a.g-.5)+.17*(b.r-.5)+.18*(b.a-.5));
 float pool=1.-smoothstep(.67,1.21,abs(x.x+.36+.21*sin(x.y*2.3))+.61*(grit.a-.5)+.54*(a.r-.5));
 puddle=max(puddle,pool*(1.-smoothstep(10.,14.,x.y)));
 float rough=1.-puddle;
 vec2 tilt=(texture(n,x*.13+vec2(.014*t,.008*t)).gb-.5)*.004;
 vec2 cell=floor(x*1.4);
 vec3 seed=textureLod(n,(cell+.5)/1024.,0.).rgb;
 float age=fract(t*.48+seed.r);
 vec2 delta=fract(x*1.4)-.5+.28*(seed.gb-.5);
 float u=length(delta)-age*.42;
 tilt+=normalize(delta)*.014*sin(165.*u)*exp(-u*u*410.-age*4.)*smoothstep(.0,.06,age);
 vec2 offset=tilt+.072*(grit.rg-.5)*rough+(.068*(g.ba-.5)+.11*(b.gb-.5)+.145*(a.ba-.5))*rough;
 vec2 tex=gl_FragCoord.xy/size+offset*vec2(.29,1.);
 vec3 mir=textureLod(wet,clamp(tex,.001,.999),.78+3.17*rough).rgb;
 float F=.118+.71*pow(1.+r.y,3.);
 L*=1.21-.62*puddle;
L+=vec3(.066,.044,.024)*exp(-abs(r.x-.13)*5.)*(.38+textureLod(n,p.xz*.36,.04).a)*lit;
 L=sqrt(mix(L*L,mir*mir,F*(.085+.88*puddle)*(m==7||m==16?.46:1.)));
}

L=mix(L,vec3(.66,.735,.756),1.-exp(-.013*d));
O=vec4(L,1.);
}"""
pr=ctx.program(vertex_shader=vs,fragment_shader=fs)
vao=ctx.vertex_array(pr,[(ctx.buffer(np.array(V,'f').tobytes()),'3f 3f 1f 2f','pos','co','mat','uv')])
for i,k in enumerate(['n','l','sg','sm']):pr[k]=i
for i,key in enumerate(['road','rn','wall','wn','cement','dome']):pr[key]=9+i
pr['paint']=8;pr['size']=(rw,rh);pr['wet']=7
mtx=ctx.texture((W//2,H//2),4,dtype='f2');mtx.repeat_x=mtx.repeat_y=False
mfb=ctx.framebuffer(mtx,ctx.depth_renderbuffer((W//2,H//2)))
post=ctx.program(vertex_shader="""#version 330
out vec2 uv;void main(){uv=vec2(gl_VertexID==1?2:0,gl_VertexID==2?2:0);gl_Position=vec4(uv*2.-1.,0,1);}
""",fragment_shader="""#version 330
in vec2 uv;out vec4 O;uniform sampler2DShadow shade;uniform vec3 origin,velocity;uniform vec2 turn;uniform sampler2D img,zbuf,n,dome;uniform float t,F;uniform mat3 R;
void main(){
vec2 q=uv-.5;
vec3 ray=transpose(R)*vec3(q*vec2(2.,-1.125),F);
float y=ray.y/ray.z;
vec3 C=textureLod(img,uv,.0).rgb;
float d=texture(zbuf,uv).r;
if(d>.99999){
 vec2 p=ray.xy/ray.z;
 vec3 sky=mix(vec3(1.14,.91,.76),vec3(.11,.45,.59),smoothstep(-.05,.48,y));
 float cloud=textureLod(n,p*vec2(.51,1.31)+vec2(.00044*t,.27),1.).r;
 sky=mix(sky,vec3(1.19,1.03,.97),smoothstep(.52,.79,cloud)*.82);
vec2 st=vec2(.5916+atan(ray.x,ray.z)/6.283,.474-asin(normalize(ray).y)*.318+.085);
 vec3 actual=textureLod(dome,st,.35).rgb;
 sky=mix(sky,actual*vec3(1.16,1.11,1.08),.91*(1.-smoothstep(95.,136.,origin.z)));
float mountain=.016+.024*sin(p.x*13.-.61)+.005*sin(p.x*51.)+.002*sin(p.x*197.)+.0009*cos(p.x*561.);
float ridge=.035+.023*cos(p.x*17.+.61)+.006*sin(p.x*41.)+.002*sin(p.x*218.);
sky=mix(sky,vec3(.758,.745,.733),smoothstep(ridge+.002,ridge-.002,y));
C=mix(sky,vec3(.569,.605,.626),smoothstep(mountain+.002,mountain-.001,y));
 if(y<0.){
 vec2 sea=vec2(p.x,1.)*.079/y;
float wave=textureLod(n,sea*vec2(1.23,2.1)+vec2(.003*t,.019*t),1.7).b;
 C=mix(vec3(.064,.227,.293),vec3(.539,.68,.712),wave*.28+.33);
 C+=.29*smoothstep(-.046,0.,y)+.24*smoothstep(.74,.91,wave);
C*=vec3(1.,.91,.89);
 C+=vec3(.56,.441,.293)*exp(-abs(p.x-.082)*13.)*(.31+1.25*smoothstep(.66,.88,wave));
 float haze=1.-smoothstep(56.,126.,origin.z);
 C=mix(C,vec3(.74,.79,.81),.89*haze);
 }
}
if(d<.99999){
 float depth=.05/(1.0002-d);
 float ao=0.;
 for(int j=0;j<12;j++){
  float a=float(j)*2.4;
  float r=.025+float(j)*.019;
  vec2 off=vec2(cos(a),sin(a)*1.77778)*r/depth;
  float nearby=.05/(1.0002-texture(zbuf,uv+off).r);
  float delta=depth-nearby;
  ao+=smoothstep(.16*r,1.2*r,delta)*(1.-smoothstep(.32,.96,delta));
 }
 vec2 nd=q*vec2(2.,-1.125)/F;
 vec2 dv=(velocity.xy-nd*velocity.z)/depth+turn+nd*dot(nd,turn);
 vec2 motion=clamp(dv*F*vec2(.5,-.88889)/54.,vec2(-.019),vec2(.019));
 float blur=clamp(abs(1./depth-.155)*7.,0.,1.85);
 vec3 col=vec3(0.);
 for(int j=0;j<9;j++){
 vec2 pt=clamp(uv+(float(j)-4.)*.125*motion,.001,.999);
 float zd=.05/max(.0002,1.0002-textureLod(zbuf,pt,0.).r);
 col+=textureLod(img,mix(pt,uv,smoothstep(.12,.41,abs(zd-depth)/depth)),.52+blur*.7).rgb;
 }
 C=mix(C,col/9.,.82)*(1.-.031*ao);
}
float distance3=min(48.,.05/max(.0005,1.0002-d));
float scatter=0.;
vec3 stepRay=ray/F;
float shift=textureLod(n,gl_FragCoord.xy/1024.,0.).a;
for(int i=0;i<24;i++){
 vec3 sampleP=origin+stepRay*((float(i)+shift)*distance3/24.);
 sampleP.y+=.062*sampleP.z;
 vec3 sc=vec3((sampleP.x-.49*sampleP.y)/21.,(sampleP.z-65.-3.64*sampleP.y)/91.,-sampleP.y/18.);
 scatter+=texture(shade,.5*sc+.5);
}
vec3 w=origin+stepRay*distance3;
 if(d<.99999){
 vec2 a=(w.xz-vec2(.49,3.64)*(w.y+.062*w.z))*vec2(2.8,1.31);
 float r=.31*t;
 vec2 b=a+.55*sin(a.yx*1.73+r)+.28*cos(3.1*a-r*.67);
 float h=sin(b.x+r)+sin(b.y*1.37-r*.85)+.77*cos(dot(b,vec2(1.37,.71))+r);
 float k=exp(-5.7*abs(h))+.35*exp(-2.*abs(h));
 float near=1.-smoothstep(9.,29.,distance3);
 C+=near*vec3(.39,.91,1.)*(.008+.058*C)*k*(.45+.55*sin(a.x*.34+a.y*.22+r));
 C=mix(C,vec3(.21,.61,.65),.057*near*exp(-.77*abs(w.y+.062*w.z)));
 }
 for(int i=0;i<9;i++){
 float z=1.2+float(i)*1.78;
 float l=(z+floor((origin.z-z)/16.02+1.)*16.02-origin.z)/max(.1,stepRay.z);
 vec2 a=(origin+stepRay*l).xy*1.46+vec2(.14*sin(t*.31+z),-.043*t);
 vec3 seed=textureLod(n,(floor(a)+z*53.)/1024.,0.).rgb;
 vec2 e=fract(a)-.2-.6*seed.xy;
 float rad=dot(e,e)*max(1.,l*l*.31);
 C+=vec3(.72,1.,.96)*smoothstep(.66,.98,seed.z)*smoothstep(.5,2.,l)*(1.-smoothstep(distance3-.2,distance3,l))*(.022+.02*sin(t+seed.x*42.))*(exp(-rad*2300.)+.24*exp(-rad*171.));
 }
 float distSun=length(ray.xy/ray.z-vec2(.135,.275));
C+=vec3(1.,.832,.617)*scatter*distance3*.00030*exp(-distSun*3.);
C+=vec3(1.,.737,.423)*(.128*exp(-distSun*5.)+(d>.99999?.63:0.)*exp(-distSun*8.));
for(int j=2;j<=7;j++)C+=.058*max(vec3(0),textureLod(img,uv,float(j)).rgb-.58);
C=mix(C,vec3(dot(C,vec3(.28,.59,.13))),.13);C+=vec3(.009,.019,.024)*exp(-C.g*3.);
 C=1.67*C/(1.+C*.78)-.015;
 C+=vec3(.079,.038,.021)*exp(-distSun*3.);
 C=mix(C,C*vec3(1.08,1.,.95),smoothstep(.4,.86,C.g));
C*=vec3(1.019,1.003,.985);C*=1.-.48*dot(q,q);C+=.019*(textureLod(n,gl_FragCoord.xy/1024.+fract(t*vec2(.71,.39)),0.).a-.5);
O=vec4(C,1.);
}""")
post['dome']=14;post['shade']=3;post['img']=4;post['zbuf']=5;post['n']=0
full=ctx.vertex_array(post,[])
def lens(t):
 z=1.16*t+.42*np.sin(.21*t)
 x=.54*np.sin(.202*t-.8)+.13*np.sin(.48*t)+.008*np.sin(5.48*t+.34*np.sin(t))
 y=1.594+.042*np.sin(.44*t)+.005*np.sin(10.96*t+.68*np.sin(t))
 yaw=.085*np.sin(.29*t+.27)-.062*np.sin(.202*t-.8)+.025*np.cos(.48*t)
 pitch=.04+.032*np.sin(.38*t)
 for j,a in enumerate([26,47,64,80,103,115]):
  g=np.exp(-((t-a+1.72)/2.32)**2)
  pitch=pitch+g*(.145+.052*np.cos(j*1.4))
  yaw=yaw+g*.067*np.sin(j*3.-1.)
 tilt=.5+.5*np.tanh((t-6.78)*.77)
 pitch=(-.755+.021*np.sin(1.31*t))*(1-tilt)+tilt*pitch+.167*np.exp(-((t-8.10)/1.69)**2)
 def ease(at,spread):return np.exp(-((t-at)/spread)**2)
 # Continuous physical dolly. Look towards fabric, puddles and the break in the sea wall.
 yaw+=-.665*ease(33.4,2.7)+.21*ease(56.6,2.8)+.63*ease(91.2,3.43)
 pitch+=.336*ease(33.4,2.68)-.128*ease(51.5,2.8)+.06*ease(56.6,2.8)-.012*ease(91.2,3.6)
 y+=-.46*ease(50,3.6)+.31*ease(69,4.2)
 f=1.25+.105*ease(33.4,4.1)+.15*ease(92,5.2)+.19*ease(110,6.7)
 return np.stack([x,y,z,yaw,pitch,f],axis=-1)
ctx.enable(gl.DEPTH_TEST);sf.use();sf.clear();pr['mode']=0;vao.render(vertices=len(V));sh.use(3)
pr['mirror']=6
mt=ctx.texture((512,512),4);mf=ctx.framebuffer(mt,ctx.depth_renderbuffer((512,512)))
mf.use();mf.clear(.63,.81,1.,1);pr['eye']=(3.42,3.3,20.21);pr['F']=.61
pr['mode']=2;pr['R'].write(np.array([[-1,0,0],[0,.56,-.18],[0,-.1,-.98]],'f').tobytes())
vao.render(vertices=len(V));mt.build_mipmaps();mt.use(6)
barktex=tex(photo('zelkova'),16);pr['barktex']=16;pr['faces']=15
fac=ctx.texture((8192,1280),4);ff=ctx.framebuffer(fac,ctx.depth_renderbuffer(fac.size))
ff.use();ff.clear(0,0,0,0);pr['mode']=4
for j in range(2):
 ctx.viewport=(0,j*640,8192,640);pr['eye']=(1.-2*j,1.6,66.);vao.render(vertices=len(V))
fac.build_mipmaps();fac.use(15)
import wildlife as rays
school=rays.setup(ctx)
def frame(t):
 x,y,z,a,b,f=lens(t);y-=.062*z;b-=.055
 C,S=cos(a),sin(a);c,s=cos(b),sin(b)
 R=np.array([[C,-S*s,S*c],[0,c,s],[-S,-C*s,C*c]],'f')
 for prog in [pr,post]:
  prog['R'].write(R.tobytes());prog['t']=t;prog['F']=f
 prev=lens(t-.01);nxt=lens(t+.01);vel=(nxt-prev)/.02;vel[1]-=.062*vel[2]
 post['velocity']=tuple(R.T@vel[:3]);post['turn']=tuple(vel[3:5])
 draw=school(t,R,(x,y,z),f)
 post['origin']=(x,y,z);pr['eye']=(x,y,z);pr['mode']=1
 ctx.enable(gl.DEPTH_TEST)
 sf.use();sf.clear();pr['mode']=0;vao.render(vertices=len(V));draw(0);pr['mode']=3
 mfb.use();mfb.clear(1.14,.87,.65,1);pr['mode']=3;vao.render(vertices=len(V));draw(3);mtx.build_mipmaps();mtx.use(7)
 pr['mode']=1;fb.use();fb.clear(.67,.78,.92,1);vao.render(vertices=len(V));draw(1)
 ctx.disable(gl.DEPTH_TEST);out.use();col.build_mipmaps();col.use(4);depth.use(5);full.render(vertices=3)
 return out.read(components=3,alignment=1)
camera=lens(np.arange(2880)/24);camera[:,1]-=.062*camera[:,2];camera[:,4]-=.055
if not film:np.savetxt('finalcam.csv',np.column_stack([np.arange(2880),camera]),delimiter=',',header='frame,x_m,y_m,z_m,yaw_rad,pitch_rad,focal_half_width',comments='')
if film:
 enc=subprocess.Popen('ffmpeg -loglevel error -f rawvideo -pix_fmt rgb24 -s 1920x1080 -r 24 -i - -c:v h264_nvenc -preset p5 -cq 15 -b:v 22M -pix_fmt yuv420p silent12.mp4'.split(),stdin=subprocess.PIPE)
 for i in range(2880):
  if 134<=i<=184:
   a=[np.frombuffer(frame((i+j)/24),np.uint8) for j in [-.18,-.06,.06,.18]]
   enc.stdin.write(np.mean(a,axis=0,dtype=np.float32).astype('uint8').tobytes())
  else:enc.stdin.write(frame(i/24))
  if i%240==0:print(i,flush=True)
 enc.stdin.close();assert enc.wait()==0
elif 'depth' in sys.argv:
 camera=lens(np.arange(2880)/24);camera[:,1]-=.062*camera[:,2];camera[:,4]-=.055
 np.savetxt('camera.csv',np.column_stack([np.arange(2880),camera]),delimiter=',',header='frame,x_m,y_m,z_m,yaw_rad,pitch_rad,focal_half_width',comments='')
 for i in [0,720,1440,2160,2879]:
  frame(i/24)
  d=np.frombuffer(depth.read(),'f').reshape(rh,rw)
  d=cv2.resize(d,(W,H),interpolation=cv2.INTER_NEAREST)
  cv2.imwrite('depth%d.png'%i,np.uint16(np.clip(50/(1.0002-d),0,65535)))
else:
 for i in [5,7,12,24,31,32,33,34,35,37,50,57,69,91,94,119]:
  cv2.imwrite('take%s.jpg'%i,np.frombuffer(frame(i),'u1').reshape(H,W,3)[:,:,::-1])



