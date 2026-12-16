orient(0,0)
# Conservative placement against all static triangles, including overhead cables
tri=np.array(V,dtype='f')[:,:3].reshape(-1,3,3)
lo=tri.min(1);hi=tri.max(1)
valid=(hi[:,1]>.001)&(lo[:,1]<9.3)
lo,hi=lo[valid],hi[valid]
taken=[]
counts=[0,0,0]
def space(side,z,tree):
 near=(lo[:,2]<z+2.1)&(hi[:,2]>z-2.1)&(lo[:,0]*side<5.6 if side==1 else hi[:,0]*side<5.6)
 a,b=lo[near],hi[near]
 def clear(x,y,h,w,r):
  p=np.array([side*x,y,z]);e=np.array([w,0,r])
  return not np.any(np.all((a<=p+e+[0,h,0])&(b>=p-e),axis=1))
 if tree:return clear(3.84,.001,2.66,.29,.33) and clear(3.43,2.12,1.98,1.01,1.85)
 return clear(3.88,.001,1.25,.39,.67)
def blade(p,a,length,angle,palette):
 v=np.array([cos(a),angle,sin(a)])*length
 u=np.array([-sin(a),U(-.44,.44),cos(a)])*length*U(.195,.32)
 u*=.86+.26*sin(1.4*p[2])
 q=p+v*.44+[0,length*.19,0]; tip=p+v
 col=tuple(k*(.81+.21*sin(p[2]*.31)+.17*cos(p[1]*2.4)) for k in color(pick(palette)))
 for pos,tex in [(p,(0,.5)),(q-u,(.44,0)),(q,(.44,.5)),(q,(.44,.5)),(q-u,(.44,0)),(tip,(1,.5)),(p,(0,.5)),(q,(.44,.5)),(q+u,(.44,1)),(q,(.44,.5)),(tip,(1,.5)),(q+u,(.44,1))]:
  V.append((*pos,*col,17,*tex))
 counts[2]+=1
pal=['526a2e','455c29','738638','3e5726','728444','819744','516d37']

# Static obstacles in 10 cm cells
grid=np.zeros((122,95,1490),bool)
def ix(p):return np.floor(p*10+[61,0,10]).astype(int)
for p,q in zip(ix(lo),ix(hi)):
 if p[0]>120 or q[0]<0 or q[2]<0 or p[2]>1489:continue
 x,y,z=np.maximum(p,0);u,v,w=q
 grid[x:u+1,y:v+1,z:w+1]=True
def free(p,q,r):
 i,j,k=ix(np.minimum(p,q)-r);x,y,z=ix(np.maximum(p,q)+r)
 return i>=0 and x<122 and not grid[i:x+1,j:y+1,k:z+1].any()
def limb(p,q,r,end):
 if any(not free(p+(q-p)*j/5,p+(q-p)*(j+1)/5,r) for j in range(5)):return False
 rod(p,q,r,'504638',4,5,end);return True
pal=['304726','41542a','637530','344b25','687535','506229','445b2c']
for tree in [True,False]:
 for side in [-1,1]:
  for z in np.arange(4 if side<0 else 6,140,.57):
   if any(k==side and abs(z-q)<(U(10,15) if tree else (1.5 if big else 2.38)) for k,q,big in taken):continue
   if tree:

    root=np.array([3.81*side,0,z]);p=root+[0,U(1.36,1.87),0]
    if not free(root+[0,.17,0],p,.146):continue
    start=len(V);num=counts[2]
    rod(root,p,.134,'483b32',18,10,.10)
    spine=[p];bark='54463b'
    lean=U(-.17,.17)
    for j in range(13):
     q=p+[side*U(-.113,.048),U(.24,.38),lean*.49+U(-.06,.06)]
     if not free(p,q,.104):break
     spine.append(q);p=q
    if len(spine)<6:
     del V[start:];continue
    last=0;phi=U(0,6)
    for j in range(15):
     level=min(len(spine)-2,int((j+.5)*(len(spine)-1)/15))
     p=spine[level]+U(.07,.92)*(spine[level+1]-spine[level])
     a=phi+j*2.4+U(-.56,.56)
     d=np.array([side*(.59*cos(a)-.55),U(.49,1.26),1.43*sin(a)])*U(.72,1.36)
     prev=len(V);leaves0=counts[2];arms=[p]
     for m in range(1,8):
      t=m/7
      q=p+d*[t**1.48,t+.16*sin(t*3.14),t**1.28]+[.063*sin(t*7),.047*sin(t*8),.085*sin(t*5)]
      if abs(q[0])<2.24 and q[1]<4.53:break
      if not free(arms[-1],q,.048):break
      arms.append(q)
     tipidx=0
     for k in range(2,len(arms)):
      for h in [-1,1]:
       v=arms[k];u=v+np.array([h*.39*sin(a),U(-.12,.58),h*.39*cos(a)])+.18*d
       if abs(u[0])<2.29 and u[1]<4.52:continue
       mid=.5*(v+u)+[.052,.086,.02]
       if not free(v,mid,.017) or not free(mid,u,.017):continue
       before=counts[2]
       for l in range(7):
        org=mid+(u-mid)*((l+1)/7)
        end=org+rg.uniform(-.34,.34,3)+.125*d
        if abs(end[0])<2.38 and end[1]<4.6:continue
        if not free(org,end,.205):continue
        rod(org,end,.005,'625339',4,3,.0016)
        for h1 in range(14):
         blade(org+(end-org)*(h1+1)/14,h1*2.4+l,U(.074,.153),U(-.91,.52),pal)
       if counts[2]>before:
        rod(v,mid,.014,bark,4,4,.009);rod(mid,u,.009,bark,4,4,.004)
        tipidx=k
     if not tipidx:continue
     last=max(last,level+1)
     for m in range(tipidx):
      rod(arms[m],arms[m+1],.037-.03*m/tipidx,bark,4,6,.037-.03*(m+1)/tipidx)
    if counts[2]-num<1240:
     del V[start:];counts[2]=num;continue
    for m in range(last):
     rod(spine[m],spine[m+1],.103-.079*m/last,bark,18,8,.103-.079*(m+1)/last)
    counts[0]+=1;taken.append((side,z,True))
    continue
   if not space(side,z,False):continue
   taken.append((side,z,False));begin=len(V)
   if tree:continue
   else:
    counts[1]+=1
    x=side*3.88
    col=pick(['a26b51','777870','876552','ae9476'])
    box(x,.116,z,.428,.232,.85,col,1)
    box(x,.242,z,.453,.035,.883,col,1)
    box(x,.261,z,.396,.005,.817,'493725',1)
    for j in range(16):
     a=j*2.4;p=np.array([x+U(-.089,.089),.263,z+U(-.31,.31)])
     q=p+[.10*cos(a),U(.22,.76),.147*sin(a)]
     rod(p,q,.007,'586936',4,3,.002)
     for h in range(12):
      blade(p+(q-p)*(.43+.57*h/11),a+h*2.39,U(.065,.153),U(-.33,.77),pal)
   v=np.array(V[begin:])[:,:3];v[:,0]*=side
   assert abs(v[:,1].min())<1e-6
   if tree:
    upper=v[v[:,1]>2.12]
    assert upper[:,0].min()>2.43 and upper[:,0].max()<4.43 and upper[:,1].max()<4.1 and abs(upper[:,2]-z).max()<1.85
   else:assert abs(v[:,0]-3.88).max()<.38 and abs(v[:,2]-z).max()<.67 and v[:,1].max()<1.25
print('trees,planters,attached leaves',counts,'triangles',len(V)//3)
del tri,lo,hi

