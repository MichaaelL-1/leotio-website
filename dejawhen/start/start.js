// Stempelspiel der Déjà-when-Startseite (DE und EN). Wertung wie in der App.
const B=new URL('.',import.meta.url).href,L=document.documentElement.lang=='de'?'de':'en';
const t={
 "de": {
  "q1": "Wann war das?",
  "s1": "Dreh den Stempel aufs richtige Jahr und drück ab.",
  "q2": "Und wo?",
  "s2": "Tipp auf die Karte und setz deine Nadel.",
  "q3": "So war es",
  "s3": "Datum, Ort und Punkte auf einen Blick.",
  "none": "Ort: nicht getippt",
  "hit": "Ort: genau getroffen",
  "exact": "Genau das Jahr!",
  "nx": "Nächstes Foto",
  "re": "Zum Ergebnis",
  "f": "Fertig!",
  "fs": "Drei Fotos, drei Erinnerungen."
 },
 "en": {
  "q1": "When was this?",
  "s1": "Turn the stamp to the right year and press it down.",
  "q2": "And where?",
  "s2": "Tap the map to drop your pin.",
  "q3": "Here it is",
  "s3": "Date, place and points at a glance.",
  "none": "Place: no guess",
  "hit": "Place: spot on",
  "exact": "Exactly the year!",
  "nx": "Next photo",
  "re": "See your score",
  "f": "Done!",
  "fs": "Three photos, three memories."
 }
}[L];
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
// Drehstempel aus der App (YearRollStamp.swift): vier Trommeln, Wert mit Nachkommastelle rollt.
const BL=[4.6,27.8,51,73.6],WD=[21.9,21.5,21.1,21.8];
class Roll{
  constructor(el){
    this.el=el;
    el.insertAdjacentHTML('beforeend',`<img class="top" src="${B}img/roller-top.webp" alt=""><img class="knob" src="${B}img/roller-knob.webp" alt=""><div class="front"><img src="${B}img/roller-front.webp" alt=""><div class="mk">DÉJÀ-WHEN</div>${BL.map((l,i)=>`<div class="band" style="left:${l}%;width:${WD[i]}%">${'<i></i>'.repeat(6)}</div>`).join('')}</div>`);
    this.b=[...el.querySelectorAll('.band')].map(b=>[...b.children]);
    this.v=[0,0,0,0];
  }
  // y = Jahr, auch gebrochen. Höhere Stellen drehen nur beim Übertrag mit.
  set(y){
    let c=y;const v=[0,0,0,0];
    v[3]=y;
    for(let i=2,u=10;i>=0;i--,u*=10){const n=Math.floor(y/u),r=y/u-n,s=1/u;v[i]=n+(r>1-s?(r-(1-s))/s:0)}
    this.draw(v);
  }
  draw(v){
    this.v=v;
    const h=this.b[0][0].parentElement.clientHeight||1,R=h/2;
    v.forEach((x,k)=>{const c=Math.floor(x);
      this.b[k].forEach((e,j)=>{const n=c+j-2,a=(n-x)*Math.PI/5;
        if(Math.abs(a)>=1.57){e.style.opacity=0;return}
        const d=String(((n%10)+10)%10);if(e.textContent!==d)e.textContent=d;
        e.style.opacity=.15+.85*Math.cos(a)**2;
        e.style.transform=`translateY(${R*Math.sin(a)}px) scaleY(${Math.cos(a)})`})});
  }
}
const $=i=>document.getElementById(i),M={"L0": -11.5, "L1": 31, "B1": 60.5, "H": 942, "SC": 23.529411764705884};
const F=[
 {f:'dolomites-peaks',y:2021,la:46.643,lo:11.716,de:['Felsgipfel über grünen Wiesen','Juli 2021 · Dolomiten'],en:['Rocky peaks above green meadows','July 2021 · Dolomites']},
 {f:'north-sea-dunes',y:2020,la:53.681,lo:7.009,de:['Sandweg durch die Dünen','Juli 2020 · Ostfriesland'],en:['Sandy path through the dunes','July 2020 · East Frisia']},
 {f:'lower-rhine-field',y:2018,la:51.322,lo:6.747,de:['Hund auf einem Feldweg','Oktober 2018 · Niederrhein'],en:['Dog on a path through the fields','October 2018 · Lower Rhine']}];
F.forEach(f=>{new Image().src=`${B}img/${f.f}.webp`});
const roll=new Roll($('roll'));let i=0,sum=0,year=2016,shown=2010,guess=null,busy=false,tp=0;
const small=()=>{if(innerWidth<761)$('tool').scrollIntoView({behavior:calm?'auto':'smooth',block:'end'})};
const nf=n=>n.toLocaleString(L=='de'?'de-DE':'en-GB'),wait=ms=>new Promise(r=>setTimeout(r,calm?0:ms));
// Klänge der App, erst nach der ersten Berührung geladen
let ac,buf={};async function wake(){if(ac)return;try{ac=new AudioContext();for(const n of['stamp','tick','pin','paper'])fetch(`${B}snd/${n}.mp3`).then(r=>r.arrayBuffer()).then(b=>ac.decodeAudioData(b)).then(b=>buf[n]=b).catch(()=>{})}catch{}}
const play=(n,v=.6)=>{if(!buf[n])return;const s=ac.createBufferSource(),g=ac.createGain();s.buffer=buf[n];g.gain.value=v;s.connect(g).connect(ac.destination);s.start()};
addEventListener('pointerdown',wake,{once:true});addEventListener('keydown',wake,{once:true});
let raf=0;function spin(){cancelAnimationFrame(raf);const go=()=>{const d=year-shown;if(Math.abs(d)<.004||calm){shown=year;roll.set(shown);return}shown+=d*.16;roll.set(shown);raf=requestAnimationFrame(go)};go()}
$('yr').oninput=e=>{const n=+e.target.value;if(n!==year)play('tick',.35);year=n;spin()};
$('roll').onclick=e=>{const r=$('roll').getBoundingClientRect();const f=r.bottom-r.height*.713/2;$('yr').value=year+(e.clientY<f?-1:1);$('yr').oninput({target:$('yr')})};
const say=(a,b)=>{$('q').textContent=a;$('s').textContent=b};
function load(){const f=F[i];$('ph').src=`${B}img/${f.f}.webp`;$('ph').alt=f[L][0];$('cap').textContent=t.q1;$('imp').style.opacity=$('pmk').style.opacity=0;$('mk').innerHTML='';guess=null;$('hereBtn').disabled=true;$('tool').dataset.s='when';spin()}
$('stampBtn').onclick=async()=>{if(busy)return;busy=true;const R=$('roll'),im=$('imp');im.textContent=year;
 const front=R.querySelector('.front'),knob=R.querySelector('.knob'),top=R.querySelector('.top');
 if(!calm){const a=R.getBoundingClientRect(),b=im.getBoundingClientRect(),k=b.width*1.25/a.width;
  const dx=b.left+b.width/2-(a.left+a.width/2),dy=b.top+b.height/2-(a.bottom-a.height*.36);
  R.style.transformOrigin='50% 64%';
  const T=(x,y,s,r=0)=>`translate(${x}px,${y}px) scale(${s}) rotate(${r}deg)`;
  const o={duration:620,fill:'forwards',easing:'cubic-bezier(.5,0,.3,1)'};
  const m1=R.animate([{transform:T(0,0,1)},{transform:T(dx*.45,Math.min(dy,0)-90,(1+k)*.55,-4),offset:.55},{transform:T(dx,dy-46,k*1.28,-6)}],o);
  front.animate([{transform:'scaleY(1)',opacity:1,offset:.35},{transform:'scaleY(.02)',opacity:0}],o);
  knob.animate([{opacity:1,offset:.3},{opacity:0,offset:.5},{opacity:0}],o);
  top.animate([{opacity:0,transform:'scaleY(.05)',offset:.35},{opacity:1,transform:'scaleY(1)'}],o);
  await m1.finished;
  const m2=R.animate([{transform:T(dx,dy-46,k*1.28,-6)},{transform:T(dx,dy,k,-6)}],{duration:110,fill:'forwards',easing:'ease-in'});await m2.finished;
  play('stamp',.9);im.style.opacity=.92;
  $('card').animate([{transform:'rotate(1.6deg)'},{transform:'rotate(2.5deg) translateY(7px) scale(.99)'},{transform:'rotate(1.6deg)'}],{duration:260});
  await wait(200);
  R.animate([{transform:T(dx,dy,k,-6),opacity:1},{transform:T(dx*.8,dy-130,k*1.3,-2),opacity:0}],{duration:320,fill:'forwards',easing:'ease-out'});await wait(420);
  for(const e of[R,front,knob,top])e.getAnimations().forEach(x=>x.cancel())
 }else im.style.opacity=.92;
 $('cap').textContent=t.q2;say(t.q2,t.s2);$('tool').dataset.s='where';$('skip').focus({preventScroll:true});busy=false;small()};
const X=lo=>(lo-M.L0)*M.SC,me=b=>Math.log(Math.tan(Math.PI/4+b*Math.PI/360))*180/Math.PI,Y=la=>(me(M.B1)-me(la))*M.SC;
const pin=(x,y)=>`<image href="${B}img/pin.webp" x="${x-10}" y="${y-134}" width="96" height="137"/>`;
$('map').onclick=e=>{const s=$('map'),p=new DOMPoint(e.clientX,e.clientY).matrixTransform(s.getScreenCTM().inverse());guess=[p.x,p.y];$('mk').innerHTML=pin(...guess);play('pin',.7);$('hereBtn').disabled=false};
$('hereBtn').onclick=()=>res();$('skip').onclick=()=>{guess=null;res()};
async function res(){const f=F[i],off=Math.abs(year-f.y);
 // gleiche Wertung wie in der App (ScoringService.swift)
 const p1=off?(off>5?0:3000-(off-1)*500):5000;let p2=0,o=t.none;
 if(guess){const lo=guess[0]/M.SC+M.L0,la=(2*Math.atan(Math.exp((me(M.B1)-guess[1]/M.SC)*Math.PI/180))-Math.PI/2)*180/Math.PI,q=Math.PI/180;
  const h=Math.sin((la-f.la)*q/2)**2+Math.cos(la*q)*Math.cos(f.la*q)*Math.sin((lo-f.lo)*q/2)**2,km=12742*Math.asin(Math.sqrt(h));
  p2=km<=1?5000:km>=2000?0:Math.round(5000*(1-Math.log(1+km/60)/Math.log(1+2000/60)));o=km<1?t.hit:L=='de'?`Ort: ${nf(Math.round(km))} km daneben`:`Place: ${nf(Math.round(km))} km off`;
  $('mk').innerHTML=`<path d="M${guess}L${X(f.lo)} ${Y(f.la)}" stroke="#b8323a" stroke-width="7" stroke-dasharray="16 12"/><circle cx="${X(f.lo)}" cy="${Y(f.la)}" r="17" fill="#24467a" stroke="#fff" stroke-width="6"/>`+$('mk').innerHTML}
 else $('mk').innerHTML=`<circle cx="${X(f.lo)}" cy="${Y(f.la)}" r="17" fill="#24467a" stroke="#fff" stroke-width="6"/>`;
 $('hereBtn').disabled=true;$('cap').textContent=f[L][1];$('pmk').style.opacity=.85;say(t.q3,t.s3);await wait(1500);
 sum+=p1+p2;$('r1').textContent=off?(L=='de'?`${off} ${off>1?'Jahre':'Jahr'} daneben: ${f.y}`:`${off} ${off>1?'years':'year'} off: ${f.y}`):t.exact;$('r2').textContent=o;$('p1').textContent='+'+nf(p1);$('p2').textContent='+'+nf(p2);$('p3').textContent='+'+nf(p1+p2);
 $('next').textContent=i<F.length-1?t.nx:t.re;$('tool').dataset.s='res';$('next').focus({preventScroll:true});small()}
$('next').onclick=async()=>{if(busy)return;busy=true;if(i<F.length-1){play('paper',.7);$('card').classList.add('out');await wait(380);i++;load();if(innerWidth<761)scrollTo({top:0,behavior:'smooth'});$('card').classList.remove('out');say(t.q1,(L=='de'?`Foto ${i+1} von ${F.length}. `:`Photo ${i+1} of ${F.length}. `)+t.s1)}else{$('f1').textContent=L=='de'?nf(sum)+' von 30.000 Punkten':nf(sum)+' of 30,000 points';say(t.f,t.fs);$('tool').dataset.s='fin';$('again').focus({preventScroll:true})}busy=false};
$('again').onclick=()=>{i=0;sum=0;load();say(t.q1,t.s1);$('yr').focus({preventScroll:true})};
spin();addEventListener('resize',()=>roll.set(shown));
