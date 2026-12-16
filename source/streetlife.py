from blocks import *
atlas=Image.new('RGB',(2048,2048),'white')
for j,(word,bg,fg) in enumerate([('止まれ','#b61c15','white'),('海岸通り','#165289','white'),('つめた〜い','#215ea0','white'),('お茶','#ffffff','#287052'),('海辺町 2-7','#173d4e','white'),('徐行','#ebb52a','#151615'),('潮風堂','#204d5c','white'),('水','#2541a3','white')]):
 im=Image.new('RGB',(1024,256),bg);d=ImageDraw.Draw(im);d.text((512,111),word,anchor='mm',font=ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc',164),fill=fg)
 atlas.paste(im.resize((2048,256)),(0,j*256))
def machine(x,z,a):
 orient(x,z,a)
 box(0,.968,0,1.07,1.9,.764,'dfdfd9',1)
 for j in range(13):box(.537,.185+.021*j,0,.011,.009,.52,'46474b')
 for j in [-1,1]:box(.513*j,.98,-.406,.031,1.86,.056,'bdc6c2')
 panel(.073,.628,-.409,.093,.245,'c14118')
 for j in range(6):panel(.073,.552+j*.027,-.415,.074,.011,'ebe9db')
 box(0,1.36,-.396,1,.963,.064,'212624')
 for j in range(3):
  for i in range(10):
   u=(i-4.5)*.096;y=1.085+j*.296
   co=pick(['bc4732','24608a','ebe2cd','789253','3e6262','e69a32'])
   rod((u,y-.084,-.45),(u,y+.086,-.45),.036,co,0,7)
   panel(u,y,-.49,.062,.079,'eee6dc',23+(i+j)%2*4)
   box(u,y+.089,-.451,.048,.016,.049,'d3dad4')
   box(u,y-.071,-.45,.062,.009,.071,'dbd6bd')
   panel(u,y-.156,-.484,.043,.022,'ffffff',15)
   box(u,y-.125,-.456,.046,.018,.015,'c8d8b8')
  box(0,.98+j*.296,-.45,.997,.031,.082,'babbaa')
 panel(0,1.865,-.39,1,.086,'ffffff',22)
 box(.294,.63,-.41,.316,.33,.08,'292f33')
 panel(.31,.71,-.454,.18,.04,'5b7627')
 box(0,.248,-.389,.816,.21,.06,'292e30')
 panel(-.22,.613,-.395,.518,.209,'ffffff',26)
machine(-3.79,14.41,-.61);orient(0,0)
rod((-2.97,0,11.81),(-2.97,3.1,11.81),.041,'bcbab4')
for r,z,c in [(.55,11.76,'efede8'),(.509,11.75,'bf271c')]:
 quad((-2.97-r,3.21,z),(-2.97+r,3.21,z),(-2.97,3.21-1.72*r,z),(-2.97,3.21-1.72*r,z),c)
panel(-2.97,2.969,11.73,.635,.212,'ffffff',20)
rod((3.44,0,20.47),(3.44,3.32,20.47),.054,'db6428')
for j in range(60):
 def rim(k):return (3.43+.426*cos(k*pi/30),3.29+.426*sin(k*pi/30),20.37)
 quad((3.43,3.29,20.37),rim(j),rim(j+1),(3.43,3.29,20.37),'80919a',2)
 rod(rim(j),rim(j+1),.039,'ee6521')
for x,z in poles:
 panel(x,2.81,z-.165,.268,.114,'ffffff',24)
leaves=np.zeros((512,512),'u1')
def branch(p,a,d,lev):
 q=p+np.array([cos(a),sin(a)])*d
 cv2.line(leaves,tuple(p.astype(int)),tuple(q.astype(int)),107,lev+1)
 for k in [-1,1]:
  if lev:branch(q,a+k*U(.28,.92),d*.74,lev-1)
  else:
   for j in range(3):
    b=a+k*(.25+.55*j);x=q+[cos(b)*24,sin(b)*24]
    cv2.ellipse(leaves,tuple(x.astype(int)),(rng.randint(13,23),rng.randint(6,10)),b*57.3,0,360,rng.randint(85,255),-1)
    cv2.line(leaves,tuple(q.astype(int)),tuple(x.astype(int)),183,1)
for i in range(12):
 branch(np.array([256,256])+rg.uniform(-53,53,2),i*.524,U(32,65),2)
for i in range(48):
 center=rg.normal(256,82,2).astype(int)
 if np.linalg.norm(center-256)<198:cv2.ellipse(leaves,tuple(center),(rng.randint(6,15),rng.randint(11,24)),U(-85,85),0,360,rng.randint(85,246),-1)
for i in range(-11,12):
 x=i*1.58
 box(x,.47,144,.066,.94,.068,'d0cfbc')
 for y in [.3,.81]:box(x,y,144,1.61,.085,.064,'dedace')
for i in range(85):
 x=U(-3,3);z=U(1,142);a=U(0,6.28)
 for j in range(rng.randint(5,35)):
  a+=U(-.57,.57);u=x+.069*cos(a);v=z+.069*sin(a)
  w=U(.002,.009)
  quad((x-w,.003,z-w),(x+w,.003,z+w),(u+w,.003,v+w),(u-w,.003,v-w),'363431')
  x,z=u,v
# bicycles
for x,z,a in [(3.14,10.32,1.55),(-3.21,23.43,-1.52),(3.25,59,1.56),(-3.33,96,-1.6),(3.18,127,1.5)]:
 orient(x,z,a);begin=len(V)
 for u in [-.55,.55]:
  for i in range(42):
   t=2*pi*i/42;v=(u+.32*cos(t),.49+.32*sin(t),0)
   if i:rod(q,v,.022,'191b1b',0,5)
   if i%2==0:rod((u,.49,0),v,.003,'908b79',0,3)
   q=v
 for i,j in [((-.55,.49),(-.14,.95)),((-.55,.49),(0,.46)),((0,.46),(-.18,1.04)),((0,.46),(.393,.87)),((-.14,.95),(.37,.95)),((.55,.49),(.32,1.18)),((.32,1.18),(.24,1.24)),((-.69,.91),(-.22,.91)),((-.55,.49),(-.64,.91))]:
  rod((*i,0),(*j,0),.018,'233437' if j[1]<1 else '969386')
 box(-.19,1.04,0,.21,.065,.146,'271c15')
 rod((.24,1.24,-.25),(.24,1.24,.25),.018,'1e2123')
 rod((0,.46,0),(-.1,.159,.15),.013,'333331')
 for i in range(9):
  rod((.44+i*.027,.87,0),(.42+i*.032,1.1,0),.006,'252425')
 box(.55,.87,0,.24,.032,.22,'272426')
 box(.55,1.1,0,.3,.016,.245,'272426')

 for i in range(begin,len(V)):V[i]=(V[i][0],V[i][1]-(.108 if abs(x)<3.32 else .148),*V[i][2:])
orient(0,0)

for x,z in poles:
 k=-1 if x>0 else 1
 rod((x,4.86,z),(x+.61*k,5.26,z),.032,'575652')
 box(x+.71*k,5.25,z,.51,.124,.216,'353534')
 box(x+.71*k,5.184,z,.435,.036,.176,'fff1ca',14)
 for j in range(3):
  rod((x+.102*k,3.62,z-.15+j*.045),(x+.128*k,6.42,z-.15+j*.045),.019,'292827')
# hand painted road stencil
stencil=Image.new('L',(512,2048))
for i,ch in enumerate('れま止'):
 im=Image.new('L',(512,512))
 ImageDraw.Draw(im).text((256,215),ch,font=ImageFont.truetype('C:/Windows/Fonts/YuGothB.ttc',457),anchor='mm',fill=255,stroke_width=8)
 stencil.paste(im.resize((466,638)),(23,20+i*669))
quad((-.69,.009,5.72),(.69,.009,5.72),(.69,.009,10.8),(-.69,.009,10.8),'d7d5c6',16)
for x,z in [(-3.39,20.32),(3.61,14.19),(-3.35,23.28),(-3.38,9.7)]:
 rod((x,.02,z),(x,.82,z),.065,'d5ccac',1,10)
 rod((x,.65,z),(x,.73,z),.067,'bd6334',0,10)
 box(x,.83,z,.121,.03,.121,'bdb592')
for x,z in [(-3.65,8.95),(3.67,21.68)]:
 box(x,1.04,z,.153,1.72,.076,'4f5051')
 box(x,1.42,z,.84,.79,.095,'484844')
 panel(x,1.42,z-.056,.766,.712,'adb2a7')
 for i in range(6):
  x1=x+(i%3-1)*.226;y1=1.42+(i//3-.5)*.315
  panel(x1,y1,z-.063,.203,.277,pick(['e6dccb','d8dcd4','ceb89a']))
  for j in range(11):panel(x1,y1+.109-j*.02,z-.068,.156,.009,'424548' if j else '9a291f')
for i in range(8):box((i-3.5)*.63,.005,81,.314,.008,1.65,'dfddcd',7)
for side,a,b in [(-1,64,74),(1,105,124),(-1,133,142)]:
 for z in range(a,b):
  box(side*4.9,.41,z,.18,.82,.99,'888a81',1)
  box(side*4.9,.86,z,.24,.09,1,'bfbfb4',1)
machine(3.98,74, -.98);orient(0,0)

for i in range(12):
 z=105.5+i*1.57
 rod((12.55,0,z),(12.55,.94,z),.034,'878e8c',1,7)
 if i<11:
  for y in [.37,.88]:rod((12.55,y,z),(12.55,y,z+1.57),.033,'c1c0b5',1,7)
for j in range(4):
 box(6.2+j*.41,.07*(4-j),114.5,.415,.14*(4-j),4.35,'938f86',1)
box(5.55,.28,114.5,1.02,.56,4.35,'aaa69d',1)
exec(open('garden.py').read())
