const el = id => document.getElementById(id);
const map = el('map');
const ns = 'http://www.w3.org/2000/svg';
const colours = {'Études':'#3B0713','Restauration':'#831A2E','Services':'#365EA1','Loisirs':'#2A3A55','Transport':'#1D1F22','Passages':'#2A3A55'};
const scenarios = {laboratoire_imprimante:'Laboratoire avec imprimante',laboratoire:'Laboratoire informatique',imprimante:'Trouver une imprimante',scolarite:'Rejoindre la scolarité',repas:'Prendre un repas',revision:'Réviser au calme',soins:'Trouver l’infirmerie',sport:'Faire du sport',transport:'Trouver un bus ou un vélo',conference:'Assister à une conférence',logement:'Rejoindre une résidence'};
let data, places, category='', version=0, animation=0;
let camera={x:640,y:415,w:1320}, drag=null;
const normalize=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
function svg(parent,tag,attrs,text){
  const node=document.createElementNS(ns,tag);
  for(const [k,v] of Object.entries(attrs))node.setAttribute(k,v);
  if(text!==undefined)node.textContent=text;
  parent.append(node);return node;
}
function line(parent,a,b,attrs){
  return svg(parent,'line',{x1:a.x,y1:a.y,x2:b.x,y2:b.y,...attrs});
}
let cadrage = 'campus';
function view(){
  const h=camera.w*map.clientHeight/Math.max(map.clientWidth,1);
  map.setAttribute('viewBox',[camera.x-camera.w/2,camera.y-h/2,camera.w,h].join(' '));
}
function home(){
  cadrage = 'campus';
  camera={x:635,y:414,w:Math.max(1250,810*map.clientWidth/Math.max(1,map.clientHeight))};
  view();
}
function zoom(factor,ax=camera.x,ay=camera.y){
  cadrage = 'libre';
  const w=Math.min(4000,Math.max(270,camera.w*factor));
  const ratio=w/camera.w;
  camera={x:ax+(camera.x-ax)*ratio,y:ay+(camera.y-ay)*ratio,w}; view();
}
function point(event){
  return new DOMPoint(event.clientX,event.clientY).matrixTransform(map.getScreenCTM().inverse());
}
el('plus').onclick=()=>zoom(.75);
el('minus').onclick=()=>zoom(1.33);
el('center').onclick=home;
map.addEventListener('wheel',e=>{e.preventDefault();const p=point(e);zoom(e.deltaY>0?1.12:.89,p.x,p.y);},{passive:false});
map.onpointerdown=e=>{
  if(e.target.closest('.poi'))return;
  map.setPointerCapture(e.pointerId);
  drag={px:e.clientX,py:e.clientY,x:camera.x,y:camera.y};
};
map.onpointermove=e=>{
  if(!drag)return;
  cadrage = 'libre';
  const scale=camera.w/map.clientWidth;
  camera.x=drag.x-(e.clientX-drag.px)*scale;camera.y=drag.y-(e.clientY-drag.py)*scale;view();
};
map.onpointerup=map.onpointercancel=()=>{drag=null;};
new ResizeObserver(() => {
  if (cadrage === 'campus') home();
  else if (cadrage === 'trajet' && data?.chemin.length) cadrerTrajet(false);
  else view();
}).observe(map);
function choose(id){
  el('goal').value='lieu/'+id;el('search').value='';el('matches').replaceChildren();calculate();
}
function search(){
  const term=normalize(el('search').value.trim()), box=el('matches');
  box.replaceChildren();if(!term||!places)return;
  const hits=Object.values(places).filter(p=>normalize(p.nom).includes(term));
  for(const p of hits){const b=document.createElement('button');b.textContent=p.nom;b.onclick=()=>choose(p.id);box.append(b);}
  if(!hits.length)box.textContent='Aucun lieu trouvé.';
}
el('search').oninput=search;
el('search').onkeydown=e=>{if(e.key==='Enter')el('matches').querySelector('button')?.click();};
function setup(){
  const destinations=document.createElement('optgroup');destinations.label='Lieux du campus';
  const demandes=document.createElement('optgroup');demandes.label='Scénarios';
  for(const [key,label] of Object.entries(scenarios))demandes.append(new Option(label,key));
  for(const p of Object.values(places).sort((a,b)=>a.nom.localeCompare(b.nom,'fr'))){
    destinations.append(new Option(p.nom,'lieu/'+p.id));el('start').add(new Option(p.nom,p.id));
  }
  el('goal').append(demandes,destinations);el('start').value='Accueil';
  for(const c of ['',...Object.keys(colours).filter(c=>c!=='Passages')]){
    const b=document.createElement('button');b.textContent=c||'Tout';b.setAttribute('aria-pressed',String(c===''));
    b.onclick=()=>{category=c;for(const item of b.parentNode.children)item.setAttribute('aria-pressed',String(item===b));draw();};
    el('filters').append(b);
  }
}
function terrain(){
  const g=svg(map,'g',{'aria-hidden':'true'});
  svg(g,'rect',{x:-6000,y:-6000,width:12000,height:12000,fill:'#F5EFED'});
  // Espaces verts, rivière et voirie périphérique du campus fictif.
  for(const [d,fill] of [
    ['M-160 -200 H510 Q470 130 330 237 Q130 380 -160 470Z','#B09F99'],
    ['M-210 545 Q130 540 282 744 T400 1100 H-210Z','#B09F99'],
    ['M840 620 Q1020 520 1340 720 V1100 H700Z','#B09F99'],
    ['M1210 -600 Q980 -40 1170 170 T1280 535 Q1250 760 1550 1040 L1600 1040 Q1310 740 1330 536 T1220 155 Q1040 -45 1260 -600Z','#365EA1']
  ])svg(g,'path',{d,fill});
  for(const d of ['M-400 460 Q120 460 325 92 T930 -160','M-200 850 Q420 758 580 835 T1460 820','M-180 230 Q395 38 643 42 T1530 95','M1110 -220 Q1055 115 1175 338 T1410 784']){
    for(const [stroke,width] of [['#B09F99',16],['#F5EFED',12]])svg(g,'path',{d,fill:'none',stroke,'stroke-width':width});
  }
  for(const [x,y,t] of [[135,70,'JARDINS DU NORD'],[750,210,'PÔLE SCIENTIFIQUE'],[235,817,'PARC DES SPORTS'],[978,663,'QUARTIER EST']])
    svg(g,'text',{x,y,fill:'#2A3A55','font-size':12,'letter-spacing':3,'text-anchor':'middle'},t);
  for(const [x,y] of [[92,98],[290,98],[95,230],[198,205],[85,555],[348,642],[900,820],[1040,756],[990,83]]){
    for(let i=0;i<9;i++)svg(g,'circle',{cx:x+(i%3)*11+(i%2)*3,cy:y+Math.floor(i/3)*10,r:7+(i%3),fill:['#B09F99','#B09F99','#B09F99'][i%3]});
  }
  for(const p of data.lieux){
    if(['Passages','Loisirs','Transport'].includes(p.categorie))continue;
    const g2=svg(g,'g',{transform:'translate('+p.x+' '+p.y+') rotate(-8)'});
    svg(g2,'path',{d:'M-42 -39 H6 V-47 H39 V-12 H14 V-18 H-42Z',fill:'#B09F99',stroke:'#B09F99','stroke-width':1.5});
  }
  svg(g,'rect',{x:73,y:641,width:116,height:76,rx:25,fill:'#CD9391',stroke:'#B09F99','stroke-width':9});
  svg(g,'rect',{x:90,y:652,width:82,height:51,fill:'none',stroke:'#F5EFED','stroke-width':2});
}
function draw(){
  if(!data)return;
  cancelAnimationFrame(animation);el('play').textContent='▶  Suivre le trajet';map.replaceChildren();terrain();
  const way=svg(map,'g',{'stroke-linecap':'round'});
  for(const [stroke,width] of [['#B09F99',12],['#F5EFED',9]])
    for(const e of data.passages)line(way,places[e.de],places[e.vers],{stroke,'stroke-width':width});
  for(const e of data.passages.filter(p=>!p.ouvert))line(way,places[e.de],places[e.vers],{stroke:'#831A2E','stroke-width':4,'stroke-dasharray':'9 7'});
  const points=data.chemin.map(id=>places[id].x+','+places[id].y).join(' ');
  if(points)for(const [stroke,width] of [['#F5EFED',11],['#365EA1',7]])svg(map,'polyline',{points,fill:'none',stroke,'stroke-width':width,'stroke-linecap':'round','stroke-linejoin':'round'});
  for(const p of data.lieux){
    const selected=p.id===data.destination, start=p.id===data.depart;
    if(category&&p.categorie!==category&&!selected&&!start)continue;
    const g=svg(map,'g',{class:'poi',role:'button',tabindex:0,'aria-label':'Itinéraire vers '+p.nom,transform:'translate('+p.x+' '+p.y+')'});
    const color=selected?'#831A2E':start?'#365EA1':colours[p.categorie];
    svg(g,'circle',{r:17,fill:'transparent'});
    if(selected){
      svg(g,'path',{d:'M0 0 Q-13 -12 -13 -20 A13 13 0 1 1 13 -20 Q13 -12 0 0',fill:color,stroke:'#F5EFED','stroke-width':2});
      svg(g,'circle',{cy:-20,r:4,fill:'#F5EFED'});
    }else svg(g,'circle',{r:start?8:p.categorie==='Passages'?4:6,fill:color,stroke:'#F5EFED','stroke-width':2.5});
    svg(g,'text',{x:0,y:21,'text-anchor':'middle',fill:color},p.nom);
    g.onclick=()=>choose(p.id);g.onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();choose(p.id);}};
  }
}
function cadrerTrajet(defiler = true) {
  if (!data?.chemin.length) return;
  const points = data.chemin.map(id => places[id]);
  const xs = points.map(p => p.x), ys = points.map(p => p.y);
  const left = Math.min(...xs), right = Math.max(...xs);
  const top = Math.min(...ys), bottom = Math.max(...ys);
  cadrage = 'trajet';
  const width = Math.max(1, map.clientWidth), height = Math.max(1, map.clientHeight);
  const topInset = el('filters').offsetTop + el('filters').offsetHeight + 16;
  const bottomInset = 42;
  const usableWidth = Math.max(1, width - 110);
  const usableHeight = Math.max(1, height - topInset - bottomInset);
  const scale = Math.max(270 / width, (right - left + 80) / usableWidth,
                         (bottom - top + 65) / usableHeight);
  camera = {x: (left + right) / 2 + 20 * scale,
            y: (top + bottom) / 2 - (topInset - bottomInset) * scale / 2,
            w: width * scale};
  view();
  if (defiler && getComputedStyle(map.parentElement).order === '-1') map.scrollIntoView({block: 'center'});
}
el('fit').onclick = () => cadrerTrajet();
function play(){
  draw();const path=data.chemin.map(id=>places[id]);if(path.length<2)return;
  const dot=svg(map,'circle',{r:8,fill:'#2A3A55',stroke:'#F5EFED','stroke-width':3});
  const begin=performance.now();el('play').textContent='↻  Recommencer';
  function frame(t){
    const pos=Math.min((t-begin)/650,path.length-1),i=Math.min(Math.floor(pos),path.length-2);
    const a=path[i],b=path[i+1],f=pos-i;
    dot.setAttribute('cx',a.x+(b.x-a.x)*f);dot.setAttribute('cy',a.y+(b.y-a.y)*f);
    if(pos<path.length-1)animation=requestAnimationFrame(frame);
  }frame(begin);
}
el('play').onclick=play;
async function chargerTrajet(args) {
  if (typeof trajetStatique === 'function') return trajetStatique(args);
  const response = await fetch('/api/itineraire?' + args);
  if (!response.ok) throw Error();
  return response.json();
}
async function calculate(){
  const current=++version, goal=el('goal').value||'laboratoire_imprimante';
  const args=new URLSearchParams({depart:el('start').value||'Accueil',passage_ferme:+el('closed').checked,imprimante_retiree:+el('removed').checked});
  if(goal.startsWith('lieu/'))args.set('destination',goal.slice(5));else args.set('demande',goal);
  try{
    const next=await chargerTrajet(args);if(current!==version)return;
    const first=!places;data=next;places=Object.fromEntries(data.lieux.map(p=>[p.id,p]));
    if(first){setup();home();}
    if(data.chemin.length && (cadrage === 'trajet' || (first && map.clientWidth < 580))) cadrerTrajet(false);
    el('title').textContent=data.destination?places[data.destination].nom:'Aucun trajet';
    el('distance').textContent=data.distance_m===null?'':data.distance_m+' m';
    el('reason').textContent=data.message;el('steps').replaceChildren();
    for(const id of data.chemin){const li=document.createElement('li');li.textContent=places[id].nom;
      const index=el('steps').children.length;
      if(index>0){
        const previous=data.chemin[index-1];
        const passage=data.passages.find(p=>(p.de===previous&&p.vers===id)||(p.de===id&&p.vers===previous));
        if(passage){const length=document.createElement('small');length.textContent=passage.distance_m+' m';li.append(length);}
      }el('steps').append(li);}
    el('fit').disabled=!data.chemin.length;el('play').disabled=data.chemin.length<2;draw();
  }catch(error){if(current===version){el('title').textContent='Service indisponible';el('reason').textContent='Vérifiez le serveur puis actualisez la page.';el('distance').textContent='';el('steps').replaceChildren();map.replaceChildren();el('fit').disabled=true;el('play').disabled=true;}}
}
for(const id of ['start','goal','closed','removed'])el(id).onchange=calculate;
calculate();
