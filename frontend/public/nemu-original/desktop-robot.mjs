import * as T from './three.mjs'
import {RoomEnvironment} from './RoomEnvironment.js'
const {sin,cos,PI}=Math
const extent=9.25

// NEMU is a self-contained Blender export with indexed geometry and no textures.
export function decodeNemu(bytes){
 const view=new DataView(bytes),size=view.getUint32(12,true)
 if(view.getUint32(0,true)!==0x46546c67 || view.getUint32(4,true)!==2)throw Error('Invalid GLB')
 const data=JSON.parse(new TextDecoder().decode(new Uint8Array(bytes,20,size)))
 const types={5126:Float32Array,5123:Uint16Array,5125:Uint32Array}
 function read(id){
  const a=data.accessors[id],b=data.bufferViews[a.bufferView],n={VEC3:3,VEC2:2,SCALAR:1}[a.type]
  const offset=28+size+(b.byteOffset||0)+(a.byteOffset||0)
  return new T.BufferAttribute(new types[a.componentType](bytes,offset,a.count*n),n)
 }
 const mats=data.materials.map(m=>{
  const p=m.pbrMetallicRoughness,coat=m.extensions?.KHR_materials_clearcoat
  const color=new T.Color().fromArray(p.baseColorFactor)
  if(m.name.includes('LED'))return new T.MeshBasicMaterial({color:m.name.includes('Warm')?0xfff7e6:0xffae83,toneMapped:false})
  const mat=new T.MeshPhysicalMaterial({color,roughness:p.roughnessFactor,metalness:p.metallicFactor,clearcoat:coat?.clearcoatFactor||0,clearcoatRoughness:coat?.clearcoatRoughnessFactor||.18})
  mat.name=m.name
  if(m.name.includes('CRT')){
   mat.emissive.fromArray(m.emissiveFactor)
   mat.envMapIntensity=.44
   mat.clearcoat=.28
  }
  return mat
 })
 const nodes=data.nodes.map(n=>{
  let obj
  if(n.mesh!==undefined){
   const p=data.meshes[n.mesh].primitives[0]
   const g=new T.BufferGeometry()
   g.setAttribute('position',read(p.attributes.POSITION))
   g.setAttribute('normal',read(p.attributes.NORMAL))
   g.setIndex(read(p.indices))
   obj=new T.Mesh(g,mats[p.material])
   obj.castShadow=obj.receiveShadow=!obj.material.isMeshBasicMaterial
  }else obj=new T.Group()
  obj.name=n.name
  if(n.translation)obj.position.fromArray(n.translation)
  if(n.rotation)obj.quaternion.fromArray(n.rotation)
  if(n.scale)obj.scale.fromArray(n.scale)
  return obj
 })
 data.nodes.forEach((n,i)=>n.children?.forEach(j=>nodes[i].add(nodes[j])))
 const model=nodes[data.scenes[data.scene].nodes[0]]
 model.name='NEMU'
 return model
}

// Keep CPU rendering off the scroll thread. A newer pose replaces any pending one.
function threaded(canvas,size){
 const worker=new Worker(new URL('./renderer.worker.mjs?v=charcoal2',import.meta.url),{type:'module'})
 const tasks=new Map()
 let pending=null
 const dispatch=()=>{
  if(pending||!tasks.size)return
  const [key,entry]=tasks.entries().next().value
  tasks.delete(key);pending=entry;worker.postMessage(entry.pose)
 }
 return new Promise((resolve,reject)=>{
  const fail=err=>{worker.terminate();reject(err)}
  worker.onerror=fail
  worker.onmessage=({data})=>{
   if(data.error){fail(new Error(data.error));return}
   if(data.ready){
    canvas.width=canvas.height=size
    const surface=canvas.getContext('2d')
    resolve({accelerated:false,draw(pose,done,key='live'){
     tasks.set(key,{pose,done,surface});dispatch()
    }})
   }else{
    pending.surface.clearRect(0,0,size,size)
    pending.surface.drawImage(data.frame,0,0)
    data.frame.close()
    pending.done?.(data.visor);pending=null;dispatch()
   }
  }
  worker.postMessage({init:true,size})
 })
}
export async function createMate(canvas,cpuSize=0){
 const gl=!cpuSize&&canvas.getContext('webgl2',{alpha:true,antialias:true,powerPreference:'low-power'})
 const resolution=cpuSize||Math.min(560,Math.max(340,Math.floor(innerWidth*.45*devicePixelRatio)))
 if(false&&!gl&&!cpuSize&&typeof Worker!=='undefined'&&typeof OffscreenCanvas!=='undefined'){
  try{return await threaded(canvas,resolution)}catch{}
 }
 const response=await fetch(new URL('nemu.glb',import.meta.url))
 if(!response.ok)throw Error('Model unavailable')
 const model=decodeNemu(await response.arrayBuffer())
 const scene=new T.Scene(),e=extent/2,camera=new T.OrthographicCamera(-e,e,e,-e,.1,48)
 camera.position.set(0,2.62,18);camera.lookAt(0,0,0)
 const root=new T.Group()
 scene.add(root); root.add(model)
 model.position.set(-.18,-3.94,0)
 const renderer=gl?new T.WebGLRenderer({canvas,context:gl,alpha:true,antialias:true}):null
 const follow=new T.PointLight(0xffdab6,0,14,2)
 const rim=new T.DirectionalLight(0xffb18b,2.85)
 const glass=model.getObjectByName('Curved visor').material
 const enamel=glass.color.clone(),emission=glass.emissive.clone()
 const nightGlass=new T.Color(0x20252b),nightGlow=new T.Color(0x16191c)
 const shine=new T.Vector2()
 let night=false
 if(renderer){
  const w=Math.min(1100,Math.max(580,Math.round(innerWidth*.66*devicePixelRatio)))
  renderer.setSize(w,w,false)
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap
  renderer.toneMapping=T.ACESFilmicToneMapping;renderer.toneMappingExposure=1.09
  const studio=new RoomEnvironment(),baker=new T.PMREMGenerator(renderer)
  scene.environment=baker.fromScene(studio,.04).texture;scene.environmentIntensity=.69;baker.dispose();studio.dispose()
  const key=new T.DirectionalLight(0xfff3e2,2.08)
  key.position.set(-5,8,6);key.castShadow=true
  Object.assign(key.shadow.camera,{left:-5,right:5,top:5,bottom:-5,near:.5,far:24})
  key.shadow.camera.updateProjectionMatrix()
  key.shadow.mapSize.set(1024,1024);key.shadow.normalBias=.02;key.shadow.bias=-.00034
  const fill=new T.DirectionalLight(0xb4d2ff,.94);fill.position.set(4,2,5)
  const bounce=new T.DirectionalLight(0xaccfff,1.65);bounce.position.set(-4,3,-4)
  scene.add(key,fill,bounce,rim,follow,new T.HemisphereLight(0xfcfeff,0xb7aec2,.6))
  glass.onBeforeCompile=shader=>{
   shader.uniforms.uLight={value:shine}
   shader.vertexShader='varying vec3 vShell;\n'+shader.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvShell=position;')
   shader.fragmentShader='varying vec3 vShell; uniform vec2 uLight;\n'+shader.fragmentShader.replace('#include <opaque_fragment>',`
     vec2 uv=vShell.xy;
     float sweep=uv.x+uv.y*.68-uLight.x;
     float gleam=exp(-sweep*sweep*3.8)*smoothstep(-.58,.97,uv.y+uLight.y);
     outgoingLight+=vec3(.14,.225,.34)*gleam;
     #include <opaque_fragment>`)
  }
 }
 const part=name=>model.getObjectByName(name)
 const body=part('Torso'),head=part('Head'),gaze=part('Gaze'),eyes=[part('Eye.L'),part('Eye.R')]
 const monitor=part('Monitor')
 const features=[...eyes,part('Smile'),part('Bearing'),part('Bearing.001')]
 const targetHead=new T.Quaternion(),headAim=new T.Euler(0,0,0,'YXZ')
 const corner=new T.Vector3(),along=new T.Vector3(),across=new T.Vector3()
 // Map the native visor coordinates into a 1000-unit square in the same frame as the rendered mesh.
 function visorAnchor(amount){
  corner.set(-1.56,1.014,1.65).applyMatrix4(monitor.matrixWorld).project(camera)
  along.set(1.56,1.014,1.65).applyMatrix4(monitor.matrixWorld).project(camera).sub(corner)
  across.set(-1.56,-1.014,1.65).applyMatrix4(monitor.matrixWorld).project(camera).sub(corner)
  return {amount,matrix:[along.x*500/320,-along.y*500/320,across.x*500/208,-across.y*500/208,(1+corner.x)*500,(1-corner.y)*500]}
 }
 const arm=part('Shoulder.L'),other=part('Shoulder.R'),elbow=part('Elbow.L'),wrist=part('Wrist.L')
 const elbowPose=elbow.quaternion.clone(),wristPose=wrist.quaternion.clone()
 const rightElbow=part('Elbow.R'),rightWrist=part('Wrist.R')
 const rightPose=rightElbow.quaternion.clone(),rightHand=rightWrist.quaternion.clone()
 const zAxis=new T.Vector3(0,0,1),xAxis=new T.Vector3(1,0,0),turn=new T.Quaternion()
 const legs=[part('Leg.L'),part('Leg.R')].map((leg,i)=>{
  const knee=part(i?'Shin':'Shin.001'),foot=part(i?'Boot':'Boot.001')
  knee.attach(foot)
  return {leg,knee,foot,s:i?-1:1,base:leg.quaternion.clone(),shoe:foot.quaternion.clone()}
 })
 const eyeRotations=eyes.map(eye=>eye.rotation.z)
 const smileMesh=part('Smile')
 const smileScale=smileMesh.scale.clone()
 const software=renderer?null:softwareView(canvas,scene,camera,shine,resolution)
 function draw({t,x,y,interest,fly,bank,side,down,still,stage=0,dark=false,poseTime=t,gesture=null,behavior=null},done){
  const idle=1-interest,wave=still?0:sin(t*1.84),sway=still?0:sin(t*1.23),breath=still?0:sin(t*2.37)
  const scan=still?0:Math.pow(Math.max(0,cos(.83*t+.4)),4)*sin(t*2.45)
  const nod=still?0:Math.pow(Math.max(0,cos(t*1.37)),8)*.069
  const blink=still?1:Math.max(.06,1-Math.pow(Math.max(0,cos(t*1.85+.8)),145)-Math.pow(Math.max(0,cos(t*1.07+1.34)),310))
  const weight=i=>Math.max(0,1-Math.abs(stage-i))
  const home=weight(0),calls=weight(1),email=weight(2),pitch=weight(3)
  const planted=1-fly
  const listen=calls*planted,read=email*planted,explain=pitch*planted
  const phase=still?2.4:poseTime
  const beat=phase%7.6
  const smooth=v=>{v=Math.min(1,Math.max(0,v));return v*v*(3-2*v)}
  const gate=(a,b,c,d)=>smooth((beat-a)/(b-a))*(1-smooth((beat-c)/(d-c)))
  const cup=gate(.05,.8,2.75,3.65)
  const confirm=gate(1.2,1.5,1.54,1.87)+.7*gate(1.94,2.18,2.24,2.54)
  const offer=gate(.64,1.35,4.0,4.92)
  const review=gate(.02,.35,.84,1.39)+gate(5.22,5.56,6.12,6.78)
  const show=gate(.14,.88,3.85,4.72)
  const celebrate=gate(1.12,1.54,1.64,2.19)
  const glance=still?0:sin(t*1.7)
  const greet=still?0:home*(gesture ? gesture.waveLift : gate(.05,.65,1.93,2.76))*planted
  const smile=still?0:(gesture?.smile||0)*home
  const waveMotion=gesture ? gesture.waveSwing : .20*greet*sin(8*phase+.55)
  const look=idle*planted
  root.position.set(0,.05*fly,0)
  root.rotation.order='YXZ'
  root.rotation.set(.16*fly*down,side*.375+.28*bank,-.15*bank)
  body.rotation.set(.014*breath+read*.055*review,.12*bank+.10*explain*show+.12*x*interest,.009*wave+.055*listen*cup-.036*explain*show)
  head.rotation.order='YXZ'
  const aim=side*(.145+.095*(1-home))+.08*scan-.31*listen*(1-cup)-.33*explain*(1-show)+.22*read*(1-offer)
  const bow=listen*(.03+.16*confirm)+read*(.09+.11*review+.055*offer)+explain*(.09*show+.13*celebrate)
  head.rotation.set(.042+.02*breath+nod*look+bow*idle+y*.32*interest+.16*down*fly,
   aim*idle+(x*.85-side*.375)*interest+bank*.17+read*.115*review*sin(phase*4)*idle,
   (home*.119+listen*(.18*cup-.05)+read*.056-explain*.086*show)*idle+.028*sway-x*.08*interest+(gesture?.headTilt||0))
  gaze.position.set(x*.14*interest+look*(.045*scan+read*(.112*review*sin(phase*5.1)-.056*offer)+.05*side),-.292-y*.127*interest-look*(.078*read+.068*explain*show),1.672)
  for(const eye of eyes){
   eye.scale.y=.282*blink*(1-.45*smile)
  }
  const mode=Math.round(stage)
  const focus=Math.max(calls,email,pitch)
  const level=still?focus:smooth((focus-.73)/.265)*smooth((phase-.14)/.44)
  if(level>0){
   body.getWorldQuaternion(targetHead).invert()
   headAim.set(-.105+.014*breath+.047*y*interest+.09*listen*confirm+.05*read*review,
    side*.078+.025*sway+.09*x*interest+.072*read*glance*review,
    -.015+.009*wave+.045*listen*cup-.035*read*offer,'YXZ')
   targetHead.multiply(new T.Quaternion().setFromEuler(headAim))
   head.quaternion.slerp(targetHead,level)
  }
  const showing=level>.56
  for(const feature of features)feature.visible=!showing
  if(!showing)for(const eye of eyes)eye.scale.y*=1-.93*smooth(level/.56)
  // Each shoulder owns its forearm, so rotation at the elbow is relative to the upper arm.
  const rest=home*(1-greet)*planted
  const lower=rest+read+listen+explain*(1-show)
  arm.rotation.set(-.045*planted+.21*fly+.06*explain*wave,.06*sway-.18*read,
   -.55*lower-.11*explain*show+.058*greet-.23*fly+.022*breath)
  elbow.quaternion.copy(elbowPose)
  elbow.quaternion.premultiply(turn.setFromAxisAngle(zAxis,-1.62*lower-(.73-.20*celebrate+.06*wave)*explain*show+.118*greet*sin(8*phase)-fly*.82))
  elbow.quaternion.premultiply(turn.setFromAxisAngle(xAxis,-.12*lower+.22*explain))
  wrist.quaternion.copy(wristPose)
  wrist.rotateZ(waveMotion-.16*listen+.15*explain*show*glance+.037*wave-.17*fly)
  wrist.rotateY(.95*explain*show+.38*lower)
  other.rotation.set(.38*fly-.18*read*offer-.12*explain*celebrate,0,-.028*breath-.86*fly-read*offer*(.43+.045*glance)-.27*explain*celebrate-1.10*listen*cup)
  rightElbow.quaternion.copy(rightPose)
  rightElbow.quaternion.premultiply(turn.setFromAxisAngle(zAxis,-read*offer*(.93+.06*glance)-.8*explain*celebrate-1.80*listen*cup))
  rightWrist.quaternion.copy(rightHand)
  rightWrist.rotateY(-1.05*read*offer-.74*explain*celebrate)
  rightWrist.rotateZ(.09*read*glance-.44*listen*cup)
  for(const {leg,knee,foot,s,base,shoe} of legs){
   leg.quaternion.copy(base);leg.rotateX(fly*(s*.27-.26));leg.rotateZ(s*.07*fly)
   knee.rotation.x=.81*fly
   foot.quaternion.copy(shoe);foot.rotateX(.25*fly)
  }
  if(night!==dark){
   night=dark
   glass.color.copy(dark?nightGlass:enamel)
   glass.emissive.copy(dark?nightGlow:emission)
  }
  scene.environmentIntensity=dark?.43:.69
  rim.color.setHex(dark?0xffc29e:0xffb18b)
  shine.dark=dark
  shine.set(-.74+.35*sway+1.14*x*interest+1.5*bank,.16*wave-.5*y*interest)
  rim.position.set(4+2*bank,4+.45*wave,-4);rim.intensity=(dark?3.22:2.62)+fly*1.52+.18*breath
  follow.position.set(4.2*x,2.4-3.1*y,5.2);follow.intensity=interest*13+fly*4
  if(behavior){
    const b=behavior

    root.position.y+=b.bodyHeight
    root.rotation.z+=b.bodyRoll

    body.rotation.x+=.10*b.sleeping
    head.rotation.x+=b.headPitch
    head.rotation.z+=b.headRoll

    for(let i=0;i<eyes.length;i++){
     eyes[i].scale.y*=b.eyeScale
     eyes[i].rotation.z=eyeRotations[i]+(i===0?1:-1)*b.eyeTilt
    }

    smileMesh.scale.copy(smileScale)
    smileMesh.scale.x*=1+.18*b.smile
    smileMesh.visible=!showing&&b.anger<.4&&b.sleeping<.6

    arm.rotation.z+=b.shoulderLift
    other.rotation.z-=b.shoulderLift

    elbow.rotateX(b.elbowBend)
    rightElbow.rotateX(b.elbowBend)

    for(const {leg,knee,foot,s} of legs){
     leg.rotateX(b.hipPitch)
     knee.rotation.x+=b.kneePitch+s*(b.legSwing||0)
     foot.rotateX(b.anklePitch)
    }
   }
   if(renderer)renderer.render(scene,camera);else software()
  const visor=showing?visorAnchor((level-.56)/.44):null
  if(visor)visor.mode=mode
  done?.(visor)
  return visor
 }
 function dispose(){
  const geometries=new Set()
  const materials=new Set()
  scene.traverse(object=>{
   if(object.geometry)geometries.add(object.geometry)
   if(object.material){
    for(const material of [].concat(object.material))materials.add(material)
   }
  })
  geometries.forEach(geometry=>geometry.dispose())
  materials.forEach(material=>material.dispose())
  scene.environment?.dispose()
  renderer?.dispose()
  renderer?.forceContextLoss()
 }
 function seatAnchor(){
  scene.updateMatrixWorld(true)
  camera.updateMatrixWorld(true)

  const a=new T.Vector3()
  const b=new T.Vector3()

  legs[0].leg.getWorldPosition(a)
  legs[1].leg.getWorldPosition(b)

  a.add(b).multiplyScalar(.5).project(camera)

  return {
   x:(a.x+1)*.5,
   y:(1-a.y)*.5
  }
 }

 return {draw,dispose,seatAnchor,accelerated:!!renderer}
}
function softwareView(canvas,scene,camera,shine,resolution){
 const N=canvas.width=canvas.height=resolution
 const ctx=canvas.getContext('2d',{alpha:true}),image=ctx.createImageData(N,N),out=image.data
 const depth=new Float32Array(N*N),mat=new Int16Array(N*N),nx=new Float32Array(N*N),ny=new Float32Array(N*N),nz=new Float32Array(N*N)
 const model=[],materials=[],M=new T.Matrix4(),normal=new T.Matrix3(),v=new T.Vector3(),u=new T.Vector3()
 camera.updateMatrixWorld()
 scene.traverse(o=>{
 if(!o.isMesh)return
 const g=o.geometry,p=g.attributes.position,n=g.attributes.normal,m=o.material,c=m.color.clone().convertLinearToSRGB()
 const id=materials.length;materials.push([c.r*255,c.g*255,c.b*255,m.metalness||0,m.roughness||0,m.isMeshBasicMaterial,m.name.includes('CRT')])
 model.push({o,p,n,id,idx:g.index?.array,len:g.index?g.index.count:p.count,data:new Float32Array(p.count*6)})
 })
 function triangle(d,i,j,k,id){
 const x0=d[i],y0=d[i+1],x1=d[j],y1=d[j+1],x2=d[k],y2=d[k+1]
 const ax=x1-x0,bx=x2-x0,ay=y1-y0,by=y2-y0,area=ax*by-bx*ay
 if(area>=-.00001)return
 const xStart=Math.max(0,Math.ceil(Math.min(x0,x1,x2))),xEnd=Math.min(N-1,Math.floor(Math.max(x0,x1,x2)))
 const yStart=Math.max(0,Math.ceil(Math.min(y0,y1,y2))),yEnd=Math.min(N-1,Math.floor(Math.max(y0,y1,y2)))
 const ds=by/area,dt=-ay/area,es=-bx/area,et=ax/area
 for(let y=yStart;y<=yEnd;y++){
 let s=(xStart-x0)*ds+(y-y0)*es,t=(xStart-x0)*dt+(y-y0)*et,b=y*N+xStart
 for(let x=xStart;x<=xEnd;x++,b++,s+=ds,t+=dt){
  const a=1-s-t
  if(a<-.00002||s<-.00002||t<-.00002)continue
  let z=a*d[i+2]+s*d[j+2]+t*d[k+2]
  if(z<depth[b])continue
  depth[b]=z;mat[b]=id
  nx[b]=a*d[i+3]+s*d[j+3]+t*d[k+3]
  ny[b]=a*d[i+4]+s*d[j+4]+t*d[k+4]
  nz[b]=a*d[i+5]+s*d[j+5]+t*d[k+5]
 }
 }
 }
 const around=[-2,2,-2*N,2*N,6,-6,6*N,-6*N,12*N+9,-12*N-9,12*N-9,-12*N+9]
 function render(){
 scene.updateMatrixWorld();out.fill(0);depth.fill(-100)
 for(const mesh of model){
 const {o,p,n,id,idx,len,data:d}=mesh
 if(!o.visible)continue
 M.multiplyMatrices(camera.matrixWorldInverse,o.matrixWorld);normal.getNormalMatrix(M)
 for(let a=0,b=0;a<p.count;a++,b+=6){
 v.fromBufferAttribute(p,a).applyMatrix4(M);u.fromBufferAttribute(n,a).applyNormalMatrix(normal)
 d[b]=(v.x/extent+.5)*N;d[b+1]=(.5-v.y/extent)*N;d[b+2]=v.z
 d[b+3]=u.x;d[b+4]=u.y;d[b+5]=u.z
 }
 for(let i=0;i<len;i+=3)if(idx)triangle(d,idx[i]*6,idx[i+1]*6,idx[i+2]*6,id);else triangle(d,i*6,i*6+6,i*6+12,id)
 }
 for(let i=0;i<depth.length;i++){
 let z=depth[i];if(z===-100)continue
 const m=materials[mat[i]],j=i*4
 out[j+3]=255
 if(m[5]){out[j]=m[0];out[j+1]=m[1];out[j+2]=m[2];continue}
 let a=nx[i],b=ny[i],c=nz[i],len=1/Math.sqrt(a*a+b*b+c*c+.0000001)
 a*=len;b*=len;c*=len
 const direct=Math.max(0,(-.53+.17*shine.x)*a+.72*b+.46*c),spec=Math.max(0,-.32*a+.412*b+.852*c)
 const edge=1-Math.max(0,c),fresnel=edge*edge*edge
 let specular=spec*spec;specular*=specular;specular*=specular;specular*=specular;specular*=specular
 let ao=0
 for(let k=0;k<around.length;k++){let dif=depth[i+around[k]]-z;if(dif>.022+k*.011&&dif<1.3)ao+=.049}
 const reflect=2*c*b,band=Math.max(0,1-Math.abs(reflect-.63)*5)
 const bounce=((shine.dark?.55:.66)+.42*direct+.109*b+.043*c)*(1-ao)
 let highlight=(specular*68+fresnel*53+Math.max(0,a*.74+b*.48-c*.44)*56+band*band*m[3]*43)*(1-ao)
 if(m[6]){
 const q=i%N/N,row=(i/N|0)/N
 const glaze=Math.max(0,1-(row-.11)*3+shine.y*.38)
 highlight+=glaze*(23+39*Math.exp(-Math.pow((q-.49-shine.x*.13+.7*(.27-row))*13,2)))
 }
 const nightVisor=shine.dark&&m[6]
 const edgeLight=Math.max(0,a*.86-c*.45)
 if(nightVisor)highlight*=.55
 out[j]=(nightVisor?34:m[0])*bounce+highlight+edgeLight*(shine.dark?54:38)
 out[j+1]=(nightVisor?39:m[1])*bounce+highlight+(1-direct)*3+(shine.dark?edgeLight*20:0)
 out[j+2]=(nightVisor?46:m[2])*bounce+highlight+(1-direct)*8+(shine.dark?fresnel*12:0)
 }
 ctx.putImageData(image,0,0)
 }
 return render
}
