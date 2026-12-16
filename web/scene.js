import {gl,program,full,binary,mesh,draw,bind,texture,noise,target,to,uniforms,run,failure,mip,dispose} from './common.js';
import {shaders as S} from './shaders.js';
async function start(){
 if(!gl||!gl.getExtension('EXT_color_buffer_float'))throw Error('此场景需要 WebGL 2 和浮点渲染支持，可先观看原成片。');
 const scene=program(S.vs,S.fs),shadow=program(S.vs,'#version 300 es\nprecision highp float;void main(){}'),post=program(S.post_vertex_shader,S.post_fragment_shader),rays=program(S.rayVS,S.rayFS),rayShadow=program(S.rayVS,'#version 300 es\nprecision highp float;void main(){}');
 const [vertices,indices,rayVertices,rayIndices,...images]=await Promise.all([binary('web/vertices.bin.gz'),binary('web/indices.bin.gz',Uint32Array),binary('web/rays.bin.gz'),binary('web/rays-indices.bin.gz',Uint32Array),...['web/leaves.png','web/signs.jpg','web/paint.png','source/asphalt_02_Diffuse.jpg','web/road-normal.png','source/grey_plaster_Diffuse.jpg','source/grey_plaster_nor_gl.jpg','source/concrete_wall_004_Diffuse.jpg','web/sky.jpg','source/zelkova.jpg'].map(n=>texture(n))]);
 const model=mesh(scene,vertices,[['pos',3],['co',3],['mat',1],['uv',2]],indices),fish=mesh(rays,rayVertices,[['a',3],['b',3]],rayIndices),n=await texture('web/noise.png'),shade=target(1536,1536,{shadow:true});let frame=null,reflection=null,frameNumber=0,lastShadow=-100;
 const slots=[1,2,8,9,10,11,12,13,14,4],samplers={n:0,l:1,sg:2,sm:3,paint:8,road:9,rn:10,wall:11,wn:12,cement:13,dome:14,barktex:4,mirror:5,wet:6,faces:7};
 const presets=[{name:'海边街道',camera:{yaw:0,pitch:.015,radius:17,target:[0,.5,22]}},{name:'自动贩卖机',camera:{yaw:.45,pitch:.08,radius:7,target:[-2.5,.5,15]}},{name:'潮风巷口',camera:{yaw:-.08,pitch:.03,radius:17,target:[0,-2,81]}},{name:'面向大海',camera:{yaw:0,pitch:.06,radius:12,target:[0,-7,153]}}];
 await run({up:1,defaultQuality:'low',camera:presets[0].camera,presets,radius:[2,30],bounds:[[-11,11],[-8,12],[-3,156]],speed:4,time:16,label:'实时三维',audio:true},({time,pos,right,up,forward,width,height,quality})=>{
  if(!frame||frame.w!==width||frame.h!==height){dispose(frame);dispose(reflection);frameNumber=0;frame=target(width,height,{hdr:true});reflection=target(Math.max(1,width>>1),Math.max(1,height>>1),{hdr:true});}
  const R=[right[0],-up[0],forward[0],right[1],-up[1],forward[1],right[2],-up[2],forward[2]],loc=new Float32Array(64),pose=new Float32Array(64);
  for(let i=0;i<7;i++){const z=i===0?12+(time*.7)%126:17+i*19+Math.sin(time*.11+i)*4;loc.set([.65*Math.sin(time*.22+i),3.3+.3*Math.sin(time*.34+i),z,i===0?.55:.36],i*4);pose.set([.14*Math.cos(time*.2+i),.16*Math.sin(time*.3+i),.05*Math.cos(time*.3+i),i],i*4);}
  const view={R,eye:pos,t:time,F:1.15,aspect:width/height};gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.enable(gl.DEPTH_TEST);
  if(time-lastShadow>.7){to(shade);uniforms(shadow,{...view,mode:0});draw(model);uniforms(rayShadow,{...view,mode:0,loc,pose});draw(fish,7);lastShadow=time;}
  const bindings=()=>{bind(n,0);images.forEach((t,i)=>bind(t,slots[i]));bind(shade.depth,3);bind(images[8],5);bind(images[8],7);};
  if(frameNumber++%(quality==='high'?1:quality==='low'?4:2)===0){bindings();bind(images[8],6);to(reflection,[.74,.79,.81,1]);uniforms(scene,{...samplers,...view,size:[reflection.w,reflection.h],mode:3});draw(model);uniforms(rays,{...view,mode:3,loc,pose,sm:3,n:0});draw(fish,7);mip(reflection.color);}
  bindings();bind(reflection.color,6);to(frame,[.67,.78,.92,1]);uniforms(scene,{...samplers,...view,size:[width,height],mode:1});draw(model);uniforms(rays,{...view,mode:1,loc,pose,sm:3,n:0});draw(fish,7);mip(frame.color);
  to(null);gl.disable(gl.DEPTH_TEST);bindings();bind(frame.color,4);bind(frame.depth,5);uniforms(post,{...view,origin:pos,velocity:[0,0,0],turn:[0,0],img:4,zbuf:5,n:0,dome:14,shade:3});full();gl.drawArrays(gl.TRIANGLES,0,3);
 });
}start().catch(failure);
