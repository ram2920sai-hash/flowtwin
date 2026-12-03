import * as THREE from './vendor/three.module.js';
import {OrbitControls} from './vendor/OrbitControls.js';

// Procedural objects match the reference furniture. The spatial layout is an
// editable reconstruction, not a survey. No personal photographs are shipped.
export class MessScene {
  constructor(host, settings, onselect=()=>{}) {
    this.host=host;this.onselect=onselect;this.settings=settings;this.materials=new Map();this.tags=[];this.clickables=[];this.disposed=false;
    this.scene=new THREE.Scene();this.scene.background=new THREE.Color('#dfe5e6');
    this.camera=new THREE.PerspectiveCamera(36,1,.1,250);
    this.renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'});
    this.renderer.setPixelRatio(Math.min(devicePixelRatio,1.65));this.renderer.shadowMap.enabled=true;
    this.renderer.shadowMap.type=THREE.PCFSoftShadowMap;this.renderer.outputColorSpace=THREE.SRGBColorSpace;
    this.renderer.toneMapping=THREE.ACESFilmicToneMapping;this.renderer.toneMappingExposure=1.05;
    host.append(this.renderer.domElement);this.overlay=document.createElement('div');this.overlay.className='scene-tags';host.append(this.overlay);
    this.controls=new OrbitControls(this.camera,this.renderer.domElement);this.controls.enableDamping=true;this.controls.dampingFactor=.07;
    this.controls.minDistance=9;this.controls.maxDistance=75;this.controls.maxPolarAngle=Math.PI-.025;this.controls.minPolarAngle=.025;
    this.controls.minAzimuthAngle=-Infinity;this.controls.maxAzimuthAngle=Infinity;
    this.scene.add(new THREE.HemisphereLight(0xf4f7ff,0x8e8170,2.15));
    const sun=new THREE.DirectionalLight(0xfff1dc,3.6);sun.position.set(-8,23,13);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);
    Object.assign(sun.shadow.camera,{left:-26,right:26,top:26,bottom:-26,near:1,far:80});sun.shadow.bias=-.0007;this.scene.add(sun);
    const fill=new THREE.DirectionalLight(0xe0efff,1.35);fill.position.set(15,9,-13);this.scene.add(fill);
    this.root=new THREE.Group();this.scene.add(this.root);this.build(settings);this.reset();
    this.ray=new THREE.Raycaster();this.pointer=new THREE.Vector2();this.down=null;
    this.pointerDown=e=>this.down=[e.clientX,e.clientY];
    this.pointerUp=e=>{if(this.plumbingView||!this.down||Math.hypot(e.clientX-this.down[0],e.clientY-this.down[1])>5)return;
      const r=this.renderer.domElement.getBoundingClientRect();this.pointer.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);this.ray.setFromCamera(this.pointer,this.camera);
      const hit=this.ray.intersectObjects(this.clickables,false)[0];if(hit)this.onselect(hit.object.userData.zone);};
    this.renderer.domElement.addEventListener('pointerdown',this.pointerDown);this.renderer.domElement.addEventListener('pointerup',this.pointerUp);
    this.resize=()=>{const w=host.clientWidth,h=host.clientHeight;if(w&&h){this.camera.aspect=w/h;this.camera.updateProjectionMatrix();this.renderer.setSize(w,h,false);}};
    this.observer=new ResizeObserver(this.resize);this.observer.observe(host);this.resize();this.loop();
  }
  mat(color,metal=0,rough=.55) {const key=color+':'+metal+':'+rough;if(!this.materials.has(key))this.materials.set(key,new THREE.MeshStandardMaterial({color,metalness:metal,roughness:rough}));return this.materials.get(key);}
  box(w,h,d,color,x,y,z,parent=this.root,metal=0,rough=.55) {const m=new THREE.Mesh(new THREE.BoxGeometry(w,h,d),this.mat(color,metal,rough));m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;}
  cyl(r,h,color,x,y,z,parent=this.root,metal=0) {const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,12),this.mat(color,metal));m.position.set(x,y,z);m.castShadow=true;m.receiveShadow=true;parent.add(m);return m;}
  pipe(a,b,r,color,parent=this.root) {const p=new THREE.Vector3(...a),q=new THREE.Vector3(...b);const m=this.cyl(r,p.distanceTo(q),color,0,0,0,parent,.35);m.position.copy(p.add(q).multiplyScalar(.5));m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),q.sub(new THREE.Vector3(...a)).normalize());return m;}
  tag(text,x,y,z,zone){const el=document.createElement('button');el.type='button';el.className='scene-label';el.textContent=text;el.addEventListener('click',()=>this.onselect(zone));this.overlay.append(el);this.tags.push({el,pos:new THREE.Vector3(x,y,z)});}
  selectable(m,zone){m.userData.zone=zone;this.clickables.push(m);return m;}
  chair(x,z,angle,color){const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=angle;this.root.add(g);
    this.box(.48,.075,.46,color,0,.45,0,g,0,.32);const back=this.box(.48,.48,.065,color,0,.72,-.205,g,0,.34);back.rotation.x=.08;
    for(const a of [-.18,.18]){this.box(.035,.42,.035,'#475158',a,.22,.16,g,.35,.32);this.box(.035,.42,.035,'#475158',a,.22,-.16,g,.35,.32);}}
  table(x,z,index,chairs=6){const table=this.selectable(this.box(2.35,.11,.9,'#292b2a',x,.84,z,this.root,.12,.24),'seating');
    this.box(2.22,.018,.78,'#51473b',x,.9,z,this.root,0,.34);
    for(const a of [-1.03,1.03])for(const b of [-.32,.32])this.box(.07,.78,.07,'#494d4c',x+a,.41,z+b,this.root,.18,.32);
    const colors=['#88b584','#6f9ebf','#df9c55','#b95751','#d8ddd3','#71817b'];
    for(const side of [-1,1]){
      const count=side===-1?Math.ceil(chairs/2):Math.floor(chairs/2);
      const angle=side===-1?0:Math.PI;
      for(let seat=0;seat<count;seat++){
        const seatX=x+(seat-(count-1)/2)*.72,seatZ=z+side*.86;
        this.chair(seatX,seatZ,angle,colors[(index+this.seatPositions.length)%colors.length]);
        this.seatPositions.push([seatX,0,seatZ,angle]);
      }
    }
    this.cyl(.09,.02,'#bfc6c7',x,.9,z,this.root,.8);return table;}
  counter(x,z){const m=this.selectable(this.box(2.0,.82,.9,'#b89d7b',x,.48,z),'serving');
    for(let j=0;j<16;j++)this.box(.052,.7,.04,j%2?'#9a7a56':'#ceb590',x-.95+j*.125,.48,z+.47);
    this.box(2.08,.065,.98,'#bfc7ca',x,.93,z,this.root,.7,.24);
    for(const dx of [-.86,.86])this.box(.025,.76,.025,'#a7b3b9',x+dx,1.32,z-.36,this.root,.8);
    this.box(1.76,.025,.025,'#a7b3b9',x,1.7,z-.36,this.root,.8);
    for(const dx of [-.55,0,.55]){this.box(.43,.055,.48,'#6f7d82',x+dx,.99,z,this.root,.8);this.box(.35,.025,.4,'#d7b262',x+dx,1.025,z);}
    this.box(.47,.27,.2,'#e8794d',x,.59,z+.51);return m;}
  water(x,z){this.box(3.1,.055,.67,'#b9c2c5',x,.85,z,this.root,.8);for(const a of [-1.42,1.42])for(const b of [-.23,.23])this.box(.035,.83,.035,'#b9c2c5',x+a,.43,z+b,this.root,.7);
    for(const side of [-1,1]){const dx=side*1.95;this.box(.67,.25,.65,'#b94336',x+dx,.14,z);this.selectable(this.box(.55,.93,.51,'#eef0ed',x+dx,.73,z),'water');this.box(.44,.12,.13,'#5889b0',x+dx,.82,z+.28);this.cyl(.23,.47,'#a8c6d7',x+dx,1.43,z);this.cyl(.095,.09,'#5487aa',x+dx,1.7,z);}
    for(let j=0;j<5;j++){this.cyl(.2,.45,'#a3c0cf',x-1+j*.48,.34,z);this.cyl(.08,.07,'#5279a3',x-1+j*.48,.6,z);}
  }
  sink(x,z){this.selectable(this.box(2.8,.45,.65,'#aab7bd',x,.68,z,this.root,.8),'wash');
    this.box(2.62,.035,.48,'#697c83',x,.92,z,this.root,.6);
    for(const a of [-1.28,1.28])this.box(.04,.6,.04,'#aab7bd',x+a,.31,z,this.root,.8);
    for(let j=0;j<4;j++){this.pipe([x-1+j*.65,.92,z-.18],[x-1+j*.65,1.2,z-.18],.022,'#bac4c6');this.pipe([x-1+j*.65,1.2,z-.18],[x-1+j*.65,1.2,z+.02],.022,'#bac4c6');}
    this.box(3.0,.025,.75,'#333b3c',x,.035,z+.8);
  }
  clear(){this.root.traverse(o=>{if(o.geometry)o.geometry.dispose();});this.root.clear();this.overlay.replaceChildren();this.tags=[];this.clickables=[];this.people=[];this.waterDrops=[];}
  build(s){this.clear();this.settings=s;
    const tables=Math.ceil(s.seats/6),rows=Math.ceil(tables/4),depth=Math.max(19,rows*2.7+7),cz=(depth-19)/2;this.centerZ=cz;
    this.floorGroup=new THREE.Group();this.root.add(this.floorGroup);
    this.box(24,.22,depth,'#cfc9bc',0,-.16,cz,this.floorGroup);
    this.box(23.7,.025,depth-.25,'#e8e3d8',0,-.035,cz,this.floorGroup,0,.3);
    // Fine stone joints and a subtle warm border make the open-cutaway hall read like an architectural render.
    for(let x=-11.5;x<12;x+=2.4)this.box(.012,.003,depth-.3,'#c9c4b9',x,-.019,cz,this.floorGroup);
    for(let z=-9.3;z<depth-9.5;z+=2.4)this.box(23.7,.003,.012,'#c9c4b9',0,-.019,z,this.floorGroup);
    this.box(23.7,.025,.08,'#b5a78f',0,.003,-9.28,this.floorGroup);
    this.walls=new THREE.Group();this.root.add(this.walls);
    this.box(24,2.8,.2,'#f2f0e9',0,1.4,-9.5,this.walls);this.box(.2,2.8,depth,'#eeeae2',-12,1.4,cz,this.walls);
    this.box(23.8,.2,.24,'#d1c9bb',0,.1,-9.31,this.walls);
    // Dark architectural cladding and warm glazing echo the supplied modern-building reference.
    for(let j=0;j<7;j++){
      const x=-9.7+j*3.12;
      this.box(1.66,1.55,.045,'#242a2d',x,1.66,-9.34,this.walls,.1,.48);
      this.box(1.46,1.33,.035,'#f0b86b',x,1.66,-9.30,this.walls,0,.22).material.emissive.set('#8e5422');
      this.box(.055,1.4,.05,'#30383b',x,1.66,-9.25,this.walls,.1,.32);
      this.box(1.55,.07,.22,'#f8f5ed',x,2.48,-9.28,this.walls,0,.28);
      this.box(1.68,.035,.055,'#343a3a',x,1.66,-9.23,this.walls,.2,.32);
    }
    // Narrow charcoal slat panel beside the service-side glazing.
    for(let j=0;j<17;j++)this.box(.045,2.25,.035,'#333a3b',8.5+j*.075,1.43,-9.31,this.walls,.12,.42);
    // Under-floor supply and waste lines are revealed when the orbit camera goes below the slab.
    this.underfloor=new THREE.Group();this.root.add(this.underfloor);this.underfloor.visible=false;
    const py=-.62,drainY=-.88,blue='#147cb1',drain='#39474d';
    this.pipe([-10.8,py,0],[10.25,py,0],.15,blue,this.underfloor);
    this.pipe([10.25,py,-7.5],[10.25,py,1.4],.115,blue,this.underfloor);
    for(const z of [-7.5,-1.7,1.4]){
      this.pipe([10.25,py,z],[11.2,py,z],.075,blue,this.underfloor);
      const joint=new THREE.Mesh(new THREE.SphereGeometry(.11,12,10),this.mat(blue,.35,.28));joint.position.set(10.25,py,z);joint.castShadow=true;this.underfloor.add(joint);
    }
    // Grey drain branches run from the sinks to a common waste stack.
    this.pipe([11.45,py,-2.1],[11.45,py,2],.115,drain,this.underfloor);
    for(const z of [-1.7,1.4])this.pipe([10.25,py,z],[11.45,py,z],.05,drain,this.underfloor);
    this.pipe([11.45,py,-7.5],[11.45,py,-2.1],.105,drain,this.underfloor);
    this.pipe([10.25,py,-7.5],[11.45,py,-7.5],.05,drain,this.underfloor);
    // Utility riser and small isolation valves make the pipe route easy to explain in a presentation.
    this.pipe([11.45,py,-7.5],[11.45,-.3,-7.5],.055,drain,this.underfloor);
    for(const z of [-1.7,1.4,-7.5]){
      this.box(.16,.055,.16,'#b85a46',10.25,py,z,this.underfloor,.15,.36);
      this.cyl(.075,.035,'#e3ba65',10.25,py-.12,z,this.underfloor,.6);
    }
    for(let x=-9;x<10;x+=3)this.box(.11,.06,.26,'#6d7371',x,py-.13,0,this.underfloor,.25,.46);
    const count=s.serving_points;
    this.counterPositions=[];for(let n=0;n<count;n++){const x=-9.8+n*2.05;this.counter(x,-7.6);this.counterPositions.push([x,0,-6.6]);}
    // Blue serving crates.
    for(let j=0;j<3;j++)this.box(.43,.22,.46,'#426791',-9+j*.48,1.06,-7.7);
    this.box(.16,2.5,3.5,'#edece5',9,1.25,-7.8,this.walls);
    this.box(2,2.1,.1,'#b9493b',10.3,1.08,-9.35,this.walls);
    for(const dx of [-.45,.45])this.box(.38,1.15,.03,'#354044',10.3+dx,1.4,-9.28,this.walls);
    this.box(.08,2.2,.15,'#f4eee2',11.32,1.1,-9.18,this.walls,.1,.3);
    this.water(9.9,-7.5);
    this.sink(10.25,-1.7);this.sink(10.25,1.4);
    this.waterDrops=[];for(const z of [-1.7,1.4])for(let j=0;j<4;j++){
      const drop=new THREE.Mesh(new THREE.SphereGeometry(.045,8,6),new THREE.MeshBasicMaterial({color:'#7ed8f3',transparent:true,opacity:.9}));
      drop.position.set(9.25+j*.65,.88,z+.12);drop.visible=false;this.root.add(drop);this.waterDrops.push({mesh:drop,baseY:.88,phase:j*.23+(z>0?.4:0)});
    }
    this.box(.04,1.9,6.1,'#364144',8.55,.95,.4);for(const z of [-2.6,.4,3.4])this.box(.05,1.95,.05,'#364144',8.55,.98,z);
    const glass=new THREE.Mesh(new THREE.BoxGeometry(.025,1.4,5.8),new THREE.MeshStandardMaterial({color:'#c8d8d9',transparent:true,opacity:.12,roughness:.1}));glass.position.set(8.6,1.1,.4);this.root.add(glass);
    for(const z of [-.7,1.4])this.box(.04,.75,.63,'#ece7d7',8.5,.8,z);
    // Upright plate trolley beside service area.
    for(const x of [6,7.2])for(const z of [-7.7,-7.1])this.box(.035,1.85,.035,'#a6b2b7',x,.95,z,this.root,.7);
    for(let h=.22;h<1.9;h+=.31)this.box(1.25,.025,.65,'#a6b2b7',6.6,h,-7.4,this.root,.7);
    for(let j=0;j<6;j++){const plate=this.cyl(.21,.025,'#c9cfd0',6.1+j*.18,.55,-7.4,this.root,.8);plate.rotation.x=Math.PI/2;}
    this.seatPositions=[];
    for(let n=0;n<tables;n++){
      const x=-8.7+(n%4)*4.1,z=-3.9+Math.floor(n/4)*2.7;
      this.table(x,z,n,Math.min(6,s.seats-n*6));
    }
    for(const x of [-10.6,-2.4,5.8])for(const z of [-5.6,2.5]){
      this.box(.62,3.05,.62,'#e8e4db',x,1.52,z);
      this.box(.66,.08,.66,'#d3c9b9',x,2.88,z);
    }
    // Small planted beds soften the cutaway edges and give the scene human scale.
    for(const [x,z] of [[-10.5,-8.85],[-6.5,-8.85],[7.7,-8.8],[11.15,-4.6],[11.15,4.2]]){
      this.box(1.05,.22,.5,'#4a4941',x,.12,z);
      this.box(.88,.055,.37,'#463c31',x,.255,z);
      for(let k=0;k<4;k++){
        const leaf=this.cyl(.035,.6,['#56735a','#6b865f','#879365','#486852'][k],x-.3+k*.2,.55,z+((k%2)*.13-.06));
        leaf.rotation.z=(k-1.5)*.32;
      }
    }
    // Cutaway POP ceiling with central AC cassettes, cove lighting and exposed ductwork.
    this.services=new THREE.Group();this.root.add(this.services);
    this.box(21,.26,.65,'#a1a8aa',-1,3.4,-8.7,this.services,.5);
    this.pipe([-11,3.8,-8.5],[11,3.8,-8.5],.035,'#b74a40',this.services);
    for(const x of [-8,-1,5]){this.box(1.5,.2,1.1,'#e1e2da',x,3.3,-8,this.services);this.box(1.1,.015,.62,'#a8b1ae',x,3.18,-8,this.services);}
    this.roofGroup=new THREE.Group();this.root.add(this.roofGroup);
    const roofY=3.62,edge='#f2eee5',trim='#d4cabb';
    // Raised POP perimeter and repeated coffers give the hall a finished ceiling/roof scale.
    for(const z of [-9.05,depth-9.05]){
      this.box(23.7,.2,.42,edge,0,roofY,z,this.roofGroup,0,.48);
      this.box(21.9,.035,.055,'#f4c879',0,roofY-.08,z+(z<0?.24:-.24),this.roofGroup,0,.3).material.emissive.set('#6e4119');
    }
    for(const x of [-11.55,11.55])this.box(.42,.2,depth,edge,x,roofY,this.centerZ,this.roofGroup,0,.48);
    for(let z=-6.5;z<depth-7;z+=4.8){
      this.box(22.7,.105,.14,trim,0,3.48,z,this.roofGroup,0,.52);
      this.box(18.4,.035,.045,'#f6d18b',0,3.41,z,this.roofGroup,0,.3).material.emissive.set('#583812');
    }
    // HVAC trunk, short branches and three ceiling cassette units.
    this.box(.42,.42,Math.max(11,depth-4),'#9ca6a8',-10.1,4.02,this.centerZ,this.roofGroup,.35,.38);
    for(const [x,z] of [[-6,-3],[0,1.4],[6,5.8]]){
      this.box(.3,.24,.55,'#aab3b4',x,3.98,z,this.roofGroup,.25,.4);
      this.box(1.52,.2,1.35,'#dce1df',x,3.32,z,this.roofGroup,.18,.34);
      this.box(1.24,.045,1.08,'#f8f8f3',x,3.195,z,this.roofGroup,0,.42);
      this.box(.15,.028,.88,'#8b9798',x-.43,3.16,z,this.roofGroup,.25,.4);
      this.box(.15,.028,.88,'#8b9798',x+.43,3.16,z,this.roofGroup,.25,.4);
      this.box(.72,.024,.12,'#899596',x,3.155,z-.34,this.roofGroup,.2,.4);
      this.box(.72,.024,.12,'#899596',x,3.155,z+.34,this.roofGroup,.2,.4);
      for(let k=-2;k<=2;k++){
        this.box(.018,.012,.76,'#687575',x-.43+k*.12,3.145,z,this.roofGroup,.15,.4);
        this.box(.76,.012,.018,'#687575',x,3.144,z-.34+k*.12,this.roofGroup,.15,.4);
      }
      this.box(.16,.018,.16,'#f4d08a',x,3.145,z,this.roofGroup,0,.28).material.emissive.set('#6b481d');
    }
    this.tag('Serving counters',-4,1.85,-7.4,'serving');this.tag('Handwash',10,1.4,.5,'wash');this.tag('Drinking water',10,1.8,-7.5,'water');this.tag('Dining',-2,.95,Math.min(5,rows*2.7-4),'seating');
    this.selection=this.box(2.2,.025,1.25,'#ed7348',this.counterPositions[0][0],.035,-7.6);this.selection.visible=false;
    const torsoGeo=new THREE.CapsuleGeometry(.16,.39,6,12),headGeo=new THREE.SphereGeometry(.118,16,12);
    const eyeGeo=new THREE.SphereGeometry(.014,8,6),hairGeo=new THREE.SphereGeometry(.124,14,10,0,Math.PI*2,0,Math.PI*.52);
    const armGeo=new THREE.CapsuleGeometry(.043,.25,5,9),legGeo=new THREE.CapsuleGeometry(.058,.32,5,9),handGeo=new THREE.SphereGeometry(.044,10,8);
    this.people=[];for(let n=0;n<Math.min(s.students,120);n++){
      const p=new THREE.Group(),shirt=this.mat(['#dc805d','#527894','#6c8867','#b38b50'][n%4],0,.64);
      const skin=this.mat(['#a9785b','#d6a986','#815840','#e6bd9c'][n%4],0,.76),dark=this.mat('#293139'),hairMat=this.mat(['#262321','#463129','#202326'][n%3]);
      const body=new THREE.Mesh(torsoGeo,shirt);body.position.y=.96;body.scale.set(1,.96,.82);p.add(body);
      // Shirt hem, collar, and belt break up the single-shape toy silhouette.
      this.cyl(.145,.07,['#bb6249','#3e667f','#587250','#96713f'][n%4],0,.72,0,p);
      const collar=this.box(.105,.07,.035,'#e9e3d9',0,1.245,.112,p,0,.7);collar.rotation.x=-.22;
      const neck=this.cyl(.049,.115,skin,0,1.285,0,p);
      const h=new THREE.Mesh(headGeo,skin);h.position.y=1.455;h.scale.set(.94,1.08,.92);p.add(h);
      const hair=new THREE.Mesh(hairGeo,hairMat);hair.position.set(0,1.49,-.012);hair.scale.set(1.02,1.02,1.04);p.add(hair);
      for(const side of [-1,1]){
        const eye=new THREE.Mesh(eyeGeo,dark);eye.position.set(side*.043,1.462,.105);p.add(eye);
        const ear=new THREE.Mesh(new THREE.SphereGeometry(.025,9,7),skin);ear.position.set(side*.112,1.445,0);ear.scale.set(.65,1,.75);p.add(ear);
      }
      const nose=new THREE.Mesh(new THREE.SphereGeometry(.022,8,7),skin);nose.position.set(0,1.423,.113);nose.scale.set(.8,1,1.1);p.add(nose);
      const arms=[],legs=[];for(const side of [-1,1]){
        const armPivot=new THREE.Group();armPivot.position.set(side*.17,1.13,0);p.add(armPivot);
        const arm=new THREE.Mesh(armGeo,shirt);arm.position.set(side*.025,-.18,.005);armPivot.add(arm);arms.push(armPivot);
        const cuff=this.cyl(.047,.075,['#c66f52','#496b84','#5d7958','#a17d49'][n%4],side*.025,-.335,.005,armPivot);cuff.rotation.z=Math.PI/2;
        const hand=new THREE.Mesh(handGeo,skin);hand.position.set(side*.025,-.39,.009);armPivot.add(hand);
        const legPivot=new THREE.Group();legPivot.position.set(side*.075,.58,0);p.add(legPivot);
        const leg=new THREE.Mesh(legGeo,dark);leg.position.y=-.17;legPivot.add(leg);legs.push(legPivot);
        this.box(.13,.09,.23,'#282a2c',0,-.44,.055,legPivot,0,.58);
      }
      p.visible=false;p.userData={body,head:h,arms,legs,neck,walking:false,washing:false,phase:n*.71,target:new THREE.Vector3(),yaw:0};this.root.add(p);this.people.push(p);
    }
    this.interior=new THREE.Group();
    for(const object of [...this.root.children]){
      if(object!==this.floorGroup&&object!==this.underfloor)this.interior.add(object);
    }
    this.root.add(this.interior);
  }
  update(s){this.build(s);this.reset();}
  select(zone){this.selection.visible=zone==='serving';}
  setLabels(visible){this.overlay.hidden=!visible;}
  reset(){this.groundView();}
  groundView(){const d=Math.max(1,(this.settings.seats/96)**.16);this.camera.position.set(0,9*d,42*d+this.centerZ);this.controls.target.set(0,3,this.centerZ);this.controls.update();}
  setTime(result,t){this.result=result;this.time=t;
    const mix=(a,b,u)=>a+(b-a)*Math.max(0,Math.min(1,u));
    const smooth=u=>{u=Math.max(0,Math.min(1,u));return u*u*(3-2*u);};
    const vec=(a,b,u)=>new THREE.Vector3(mix(a[0],b[0],smooth(u)),mix(a[1],b[1],smooth(u)),mix(a[2],b[2],smooth(u)));
    for(let i=0;i<this.people.length;i++){
      const person=result?.people[i],m=this.people[i],washes=!!person&&i%3===0,washDuration=washes?1.5:.85;
      if(!person||t<person.arrival-.12||t>person.leave+washDuration){m.visible=false;continue;}
      m.visible=true;const station=this.counterPositions[person.station]||this.counterPositions[0];
      const seat=this.seatPositions[person.seat]||this.seatPositions[0];
      const queue=[station[0]+((i%3)-1)*.34,0,-5.45-Math.floor((i%12)/3)*.62];
      const entrance=[-1.2+(i%5)*.48,0,7.1];
      const counter=[station[0],0,-6.32];
      const tray=[6.2+(i%3)*.3,0,-6.15+(i%4)*.3];
      const seated=[seat[0],0,seat[2]];
      // Exit is the red door beside the wash area on the rear-right wall.
      const exit=[10.3,0,-8.75],lane=[11,0,-7.5];
      const wait=Math.max(.001,person.start-person.arrival),service=Math.max(.001,person.finish-person.start);
      const post=Math.max(.001,person.seated-person.finish),dine=Math.max(.001,person.leave-person.seated);
      let pos=entrance,walking=false;
      if(t<person.start){
        const u=(t-person.arrival)/wait;
        if(u<.24){pos=vec(entrance,queue,u/.24);walking=true;}
        else if(u>.82){pos=vec(queue,counter,(u-.82)/.18);walking=true;}
        else pos=queue;
      }else if(t<person.finish){pos=counter;}
      else if(t<person.seated){
        const u=(t-person.finish)/post;
        if(u>.68){pos=vec(tray,seated,(u-.68)/.32);walking=true;}
        else pos=tray;
      }else if(t<person.leave){pos=seated;}
      else if(washes){
        const u=(t-person.leave)/washDuration,washZ=i%2?-1.7:1.4;
        const wash=[9.25+(i%4)*.65,0,washZ+.55];
        const sinkLane=[11,0,washZ+.55];
        if(u<.28){pos=vec(seated,wash,u/.28);walking=true;}
        else if(u<.62){pos=wash;m.userData.washing=true;}
        else if(u<.82){pos=vec(wash,sinkLane,(u-.62)/.2);walking=true;}
        else {pos=vec(sinkLane,exit,(u-.82)/.18);walking=true;}
      }else {
        const u=(t-person.leave)/washDuration,sideLane=[11,0,seat[2]];
        if(u<.5){pos=vec(seated,sideLane,u/.5);walking=true;}
        else {pos=vec(sideLane,exit,(u-.5)/.5);walking=true;}
      }
      if(!washes||t<person.leave||t>person.leave+washDuration*.62)m.userData.washing=false;
      m.userData.sitting=t>=person.seated&&t<person.leave;
      const point=Array.isArray(pos)?new THREE.Vector3(...pos):pos;m.userData.target.copy(point);m.userData.walking=walking;
      const elapsed=t-person.leave,next=walking?(t<person.start?counter:(t<person.seated?seated:(washes&&elapsed<washDuration*.28?[9.25+(i%4)*.65,0,i%2?-1.15:1.95]:(washes?elapsed<washDuration*.82:elapsed<washDuration*.5)?lane:exit))):pos;
      const nx=Array.isArray(next)?next[0]:next.x,nz=Array.isArray(next)?next[2]:next.z;
      const dx=nx-point.x,dz=nz-point.z;if(m.userData.sitting)m.userData.yaw=seat[3];else if(Math.hypot(dx,dz)>.02)m.userData.yaw=Math.atan2(dx,dz);
    }
  }
  updateViewVisibility(){
    this.plumbingView=this.camera.position.y<-.42;
    this.floorGroup.visible=!this.plumbingView;
    this.interior.visible=!this.plumbingView;
    this.underfloor.visible=this.plumbingView;
  }
  loop(){if(this.disposed)return;this.frame=requestAnimationFrame(()=>this.loop());this.controls.update();const now=performance.now()/1000,w=this.host.clientWidth,h=this.host.clientHeight;let washing=0;
    this.updateViewVisibility();
    for(const p of this.people||[]){if(!p.visible)continue;const d=p.userData,step=d.walking?Math.sin(now*9+d.phase):0;if(d.washing)washing++;
      p.position.lerp(d.target,.24);p.rotation.y+=Math.atan2(Math.sin(d.yaw-p.rotation.y),Math.cos(d.yaw-p.rotation.y))*.18;
      d.body.position.y=.96+(d.walking?Math.abs(step)*.035:0);d.head.position.y=1.455+(d.walking?Math.abs(step)*.04:0);
      d.arms[0].rotation.z=d.washing?.64+(Math.sin(now*13+d.phase)*.2):(d.walking?step*.31:0);
      d.arms[1].rotation.z=d.washing?-.64-(Math.sin(now*13+d.phase+1)*.2):(d.walking?-step*.31:0);
      d.body.rotation.x=d.sitting?-.12:0;
      d.legs[0].rotation.x=d.sitting?-.85:(d.walking?step*.32:0);d.legs[1].rotation.x=d.sitting?-.85:(d.walking?-step*.32:0);
    }
    for(const d of this.waterDrops||[]){d.mesh.visible=washing>0;if(d.mesh.visible)d.mesh.position.y=d.baseY-.16*((now*1.8+d.phase)%1);}
    for(const t of this.tags){const p=t.pos.clone().project(this.camera);t.el.style.transform=`translate(${(p.x+1)*w/2}px,${(-p.y+1)*h/2}px) translate(-50%,-100%)`;t.el.style.visibility=this.plumbingView||p.z>1?'hidden':'visible';}
    this.renderer.render(this.scene,this.camera);
  }
  dispose(){this.disposed=true;cancelAnimationFrame(this.frame);this.observer.disconnect();this.controls.dispose();this.clear();for(const m of this.materials.values())m.dispose();this.renderer.dispose();this.renderer.domElement.remove();this.overlay.remove();}
}
