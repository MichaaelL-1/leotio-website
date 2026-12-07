
/* Karten: allgemeine Seite */
const BASE_CARDS=[
 {f:'eiffel',y:1888,de:['Der Eiffelturm wächst','In Paris entsteht für die Weltausstellung der höchste Turm der Welt. Noch fehlt die Spitze.'],en:['The Eiffel Tower rises',"In Paris the world's tallest tower is being built for the World's Fair. The top is still missing."],c:'Louis-Emile Durandelle',l:0},
 {f:'erde',y:1972,de:['Blue Marble: die ganze Erde','Die Besatzung von Apollo 17 fotografiert auf dem Weg zum Mond die voll beleuchtete Erde.'],en:['The Blue Marble','On the way to the Moon the Apollo 17 crew photographs the fully lit Earth.'],c:'Harrison Schmitt, NASA',l:0},
 {f:'zeppelin',y:1900,de:['Der erste Zeppelin steigt auf','Am Bodensee hebt das Luftschiff LZ 1 zum ersten Mal ab. Kinder schauen vom Ufer aus zu.'],en:['The first Zeppelin takes off','At Lake Constance the airship LZ 1 lifts off for the first time. Children watch from the shore.'],c:'',l:0},
 {f:'shuttle',y:1981,de:['Erster Start eines Space Shuttle','Die Raumfähre Columbia hebt in Florida ab, noch mit weiß lackiertem Tank.'],en:['The first space shuttle launch','The shuttle Columbia lifts off in Florida, its tank still painted white.'],c:'NASA',l:0},
 {f:'mondauto',y:1971,de:['Das erste Auto auf dem Mond','James Irwin grüßt neben dem Mondauto von Apollo 15 die Flagge.'],en:['The first car on the Moon',"James Irwin salutes the flag beside Apollo 15's lunar rover."],c:'David R. Scott, NASA',l:0},
 {f:'tour',y:1903,de:['Die erste Tour de France','Maurice Garin gewinnt das neue Radrennen quer durch Frankreich.'],en:['The first Tour de France','Maurice Garin wins the new bicycle race across France.'],c:'',l:0}];
let MUSEUM={cards:[],game:[],jahre:[],thema:{de:'',en:''},name:{de:'',en:''},min:1900,max:2025,start:1960};
const LEO='<img class="szeichen" src="/when-in-history/img/studios-zeichen.webp" alt=""><svg class="leologo" viewBox="107.008 16 225.6 65.854" role="img" aria-label="Leotio Studios"><g fill="currentColor" transform="translate(107.01,18.59) scale(0.931) translate(-107.008,-28.577)"><rect x="107.008" y="28.577" width="4.477" height="40.700"/><rect x="107.008" y="65.158" width="28.779" height="4.119"/><rect x="148.437" y="28.577" width="4.477" height="40.700"/><rect x="148.437" y="28.577" width="24.420" height="4.119"/><rect x="148.437" y="65.158" width="26.048" height="4.119"/><rect x="148.437" y="45.647" width="21.978" height="4.119"/><path fill-rule="evenodd" d="M189.186,48.927a20.227,20.961 0 1,0 40.454,0a20.227,20.961 0 1,0 -40.454,0zM193.663,48.927a15.750,16.663 0 1,0 31.500,0a15.750,16.663 0 1,0 -31.500,0z"/><rect x="243.315" y="28.577" width="30.118" height="4.119"/><rect x="256.135" y="28.577" width="4.477" height="40.700"/><rect x="287.792" y="28.577" width="4.477" height="40.700"/><path fill-rule="evenodd" d="M308.679,48.927a20.227,20.961 0 1,0 40.454,0a20.227,20.961 0 1,0 -40.454,0zM313.156,48.927a15.750,16.663 0 1,0 31.500,0a15.750,16.663 0 1,0 -31.500,0z"/></g><rect x="107.008" y="61.508" width="43.510" height="2.236" fill="#E3A21A"/><rect x="152.518" y="61.508" width="43.510" height="2.236" fill="#2F8FC4"/><rect x="198.027" y="61.508" width="43.510" height="2.236" fill="#23379A"/><rect x="243.537" y="61.508" width="43.510" height="2.236" fill="#7B3F98"/><rect x="289.046" y="61.508" width="43.510" height="2.236" fill="#CC2E2A"/><g fill="none" stroke="currentColor" stroke-width="1.20" stroke-linejoin="miter"><path d="M111.72,70.18A2.33,2.33 0 1 0 109.94,74.00A2.33,2.33 0 1 1 108.15,77.83"/><path d="M116.65,69.34H124.43M120.54,68.74V79.26"/><path d="M128.82,68.74V75.47A3.19,3.19 0 0 0 135.19,75.47V68.74"/><path d="M140.17,69.34H142.73A4.66,4.66 0 0 1 142.73,78.66H140.17Z"/><path d="M152.37,68.74V79.26"/><path d="M157.36,74.00a4.66,4.66 0 1 0 9.32,0a4.66,4.66 0 1 0 -9.32,0Z"/><path d="M175.77,70.18A2.33,2.33 0 1 0 173.98,74.00A2.33,2.33 0 1 1 172.20,77.83"/></g></svg>';
const LIC={de:['gemeinfrei','CC0','CC BY 3.0','CC BY 2.0','CC BY 4.0'],en:['public domain','CC0','CC BY 3.0','CC BY 2.0','CC BY 4.0']};
const T={de:{
 
 brand:'When in History',by:'ein Spiel von Leotio Studios',eyebrow:'Das Fotospiel zur Weltgeschichte',h1:'Wann <em>war</em> das?',
 lead:'Ein Foto aus der Geschichte. Kein Jahr dabei. Du schaust auf Kleidung, Technik und Bildqualität und stellst dein Jahr ein. Je näher du liegst, desto mehr Punkte.',
 cta:'Gleich ausprobieren',cta2:'Spielmodi ansehen',soon:'Bald für iPhone und Android. Auf Deutsch und Englisch.',
 s1h:'Drei Handgriffe, ein Aha.',s1p:'Keine Anmeldung, keine Regeln zum Lernen. Eine Runde dauert zwei Minuten.',
 st1h:'Foto ansehen',st1p:'Echte Aufnahmen von 1838 bis heute: Erfindungen, Aufbrüche, große Momente aus aller Welt.',
 st2h:'Jahr einstellen',st2p:'Die Anzeige klappt wie eine alte Flughafentafel mit. Fein nachstellen geht Jahr für Jahr.',
 st3h:'Auflösen und sammeln',st3p:'Die Karte dreht sich und erzählt in zwei Sätzen, was zu sehen ist. Treffer wandern ins Album.',
 s2h:'Mehr als 1.000 Fotos. Jedes mit Geschichte.',s2p:'Alle Bilder sind frei verwendbar und mit Bildnachweis versehen. Tippe eine Karte an, dann dreht sie sich um.',
 cih:'Sechs Arten zu spielen.',cip:'Allein in der Bahn, zu sechst am Tisch oder nur ein Blick aufs Handy. So sieht es in der App aus.',app:'When in History',
 meye:'Für Museen und Archive',mh2:'Ihre Sammlung als Spiel.',msub:'When in History gibt es auch mit Ihren Fotos, in Ihren Farben und unter Ihrem Namen. Besucher spielen vor Ort oder zu Hause und lernen Ihre Bestände kennen.',
 ml1:'Ihre Bilder und Texte, auf Deutsch und Englisch',ml2:'Eigene Runden zu Ausstellungen, per QR-Code im Haus',ml3:'Für iPhone und Android, ohne eigene Entwicklung',ml4:'Bildnachweis und Rechte sauber an jeder Karte',
 mcta:'Vorschau anfragen',tsmall:'Beispiel',th3:'Wann war das, in Ihrem Haus?',tp:'Jedes Museum hat Fotos, bei denen Besucher staunen, wie alt oder wie jung sie sind. Daraus wird Ihre Tagesrunde.',
 foot:'When in History ist ein Spiel von Leotio Studios · Leotio GmbH, Düsseldorf',f1:'Datenschutz',f2:'Impressum',
 count:(a,b)=>'Foto '+a+' von '+b,done:'Geschafft',son:'Ton an',soff:'Ton aus',go:'Tipp abgeben',next:'Nächstes Foto',res:'Ergebnis',again:'Noch einmal',
 start:'Zieh den Regler auf dein Jahr.',hit:'Volltreffer!',off:d=>d+(d===1?' Jahr':' Jahre')+' daneben.',pts:p=>p+(p===1?' Punkt':' Punkte'),
 end:t=>t+' von 9 Punkten. In der App warten mehr als 1.000 Fotos.',hint:'Antippen dreht die Karte',alt:'Historisches Foto, Jahr gesucht',slider:'Jahr schätzen',photo:'Foto',via:'über Wikimedia Commons',unk:'unbekannt',cred:'Bildnachweise'
},en:{
 
 brand:'When in History',by:'a game by Leotio Studios',eyebrow:'The photo game about world history',h1:'When <em>was</em> that?',
 lead:'One photo from history. No year given. You look at clothes, technology and picture quality and set your year. The closer you are, the more points you get.',
 cta:'Try it now',cta2:'See the game modes',soon:'Coming soon for iPhone and Android. In English and German.',
 s1h:'Three moves, one aha.',s1p:'No sign-up, no rules to learn. A round takes two minutes.',
 st1h:'Look at the photo',st1p:'Real pictures from 1838 to today: inventions, departures and great moments from around the world.',
 st2h:'Set the year',st2p:'The display flips along like an old airport board. Fine-tune it year by year.',
 st3h:'Reveal and collect',st3p:'The card turns over and tells you in two sentences what you are looking at. Hits go into your album.',
 s2h:'More than 1,000 photos. Each with a story.',s2p:'All pictures are free to use and carry a credit. Tap a card and it turns over.',
 cih:'Six ways to play.',cip:'Alone on the train, six of you around a table, or just a glance at your phone. This is how it looks in the app.',app:'When in History',
 meye:'For museums and archives',mh2:'Your collection as a game.',msub:'When in History is also available with your photos, in your colours and under your name. Visitors play on site or at home and get to know your holdings.',
 ml1:'Your pictures and texts, in English and German',ml2:'Rounds for your exhibitions, by QR code in the building',ml3:'For iPhone and Android, with no development on your side',ml4:'Credits and rights clearly shown on every card',
 mcta:'Request a preview',tsmall:'Example',th3:'When was that, at your museum?',tp:'Every museum has photos that make visitors marvel at how old or how recent they are. They become your daily round.',
 foot:'When in History is a game by Leotio Studios · Leotio GmbH, Düsseldorf',f1:'Privacy',f2:'Legal notice',
 count:(a,b)=>'Photo '+a+' of '+b,done:'Done',son:'Sound on',soff:'Sound off',go:'Submit guess',next:'Next photo',res:'Result',again:'Play again',
 start:'Drag the slider to your year.',hit:'Spot on!',off:d=>d+(d===1?' year':' years')+' off.',pts:p=>p+(p===1?' point':' points'),
 end:t=>t+' of 9 points. More than 1,000 photos are waiting in the app.',hint:'Tap to turn the card',alt:'Historical photo, year wanted',slider:'Guess the year',photo:'Photo',via:'via Wikimedia Commons',unk:'unknown',cred:'Photo credits'
}};
/* Texte der Museums-Variante (überschreiben die allgemeinen) */
const mkTM=()=>{const M=MUSEUM,D=l=>M.dat?M.dat[l]:M.name[l],O=M.ort?', '+M.ort:'',F=l=>M.dat?(l==='de'?'für ':'for ')+M.dat[l]:(l==='de'?'für: ':'for: ')+M.name[l];return {de:{
 brand:'<span class="leo">'+LEO+'<em>Ihr persönlicher Entwurf</em></span>',ttl:'Wann war das? · '+M.name.de,app:'<strong>Wann war das?</strong> '+M.name.de,n1:'Ausprobieren',n2:'Die App',n3:'Spielmodi',n4:'Für Ihr Haus',cih:'So könnte Ihre App aussehen.',cip:M.logo?'Logo, Schrift und Farben Ihres Hauses, in allen sechs Spielarten. Sieben Ansichten als Entwurf.':'In den Farben Ihres Hauses, in allen sechs Spielarten. Logo und Schrift ergänzen wir gemeinsam mit Ihnen.',by:'',eyebrow:'So könnte es aussehen',off1:'Individuelle Präsentation '+F('de')+O,off2:'Nur für Sie erstellt und nur über diesen Link erreichbar. Nichts davon ist veröffentlicht, und nichts erscheint ohne Ihre Zustimmung.',who:'Ihr Ansprechpartner: <strong>Michael Leicht</strong>, Leotio GmbH',box1:'Ein Angebot, kein fertiges Produkt',box2:'Diese Seite ist ein unverbindlicher Entwurf von Leotio Studios. '+(M.logo?'Name, Logo und Erscheinungsbild':'Name und Farben')+' Ihres Hauses verwenden wir nur hier, um Ihnen die Idee zu zeigen. Eine App entsteht erst gemeinsam mit Ihnen und mit Ihren Bildern.',h1:M.thema.de+'. <em>Wann war das?</em>',
 lead:'So könnte es aussehen, wenn Ihre Besucher raten, aus welchem Jahr die Fotos Ihrer Sammlung stammen. Probieren Sie es gleich mit drei Beispielbildern aus.',cta:'Gespräch vereinbaren',cta2:'Erst ausprobieren',soon:'Unverbindlich: 20 Minuten am Telefon oder per Video genügen.',hcta:'Gespräch vereinbaren',usp:'<li><b>Neue Besucher erreichen.</b> Ein Spiel, das man täglich öffnet und weiterschickt.</li><li><b>Ihre Sammlung zeigen.</b> Jedes Foto führt zu einem Objekt und in Ihre Ausstellung.</li><li><b>Kein Aufwand im Haus.</b> Sie wählen Fotos aus, alles andere übernehmen wir.</li>',bandh:'Gefällt Ihnen der Entwurf?',bandp:'In 20 Minuten zeigen wir Ihnen, wie daraus Ihre App wird, was wir dafür von Ihnen brauchen und was es kostet. Unverbindlich.',subj:'When in History für '+D('de'),
 st1p:'Aufnahmen aus Ihrer Sammlung, von '+M.min+' bis heute. Sie wählen aus, wir bereiten auf.',s2h:'Ihre Fotos. Ihre Geschichten.',s2p:'Die Texte auf der Rückseite kommen aus Ihrem Haus oder von uns zur Freigabe. Tippen Sie eine Karte an, dann dreht sie sich um.',
 end:t=>t+' von 9 Punkten. So endet jede Runde mit Lust auf die Ausstellung.',
 meye:M.dat?'Für '+M.dat.de:M.name.de,mh2:'Unser Angebot für Ihr Haus.',msub:'Wir bauen Ihnen die App mit Ihren Fotos, in Ihren Farben und unter Ihrem Namen. Besucher spielen vor Ort oder zu Hause und lernen Ihre Bestände kennen.',
 ml2:'Eigene Runden zur Dauerausstellung und zu Wechselausstellungen, per QR-Code im Haus',tsmall:M.name.de+(M.ort?' · '+M.ort:''),th3:M.thema.de+', Jahr für Jahr.',tp:'Die Beispielfotos hier sind frei verwendbare Aufnahmen. In Ihrer Fassung stehen Bilder aus Ihrer Sammlung.',mcta:'Gespräch vereinbaren'
},en:{
 brand:'<span class="leo">'+LEO+'<em>Your personal draft</em></span>',ttl:'When was that? · '+M.name.en,app:'<strong>When was that?</strong> '+M.name.en,n1:'Try it',n2:'The app',n3:'Game modes',n4:'For your museum',cih:'This is how your app could look.',cip:M.logo?'Your logo, typeface and colours, in all six ways to play. Seven screens as a draft.':'In your museum’s colours, in all six ways to play. We add your logo and typeface together with you.',by:'',eyebrow:'This is how it could look',off1:'Individual presentation '+F('en')+O,off2:'Made only for you and reachable only through this link. None of it is published, and nothing goes live without your consent.',who:'Your contact: <strong>Michael Leicht</strong>, Leotio GmbH',box1:'An offer, not a finished product',box2:'This page is a non-binding draft by Leotio Studios. We use your museum’s '+(M.logo?'name, logo and look':'name and colours')+' only here, to show you the idea. An app is built only together with you and with your pictures.',h1:M.thema.en+'. <em>When was that?</em>',
 lead:'This is how it could look when your visitors guess the year of photos from your collection. Try it now with three sample pictures.',cta:'Arrange a call',cta2:'Try it first',soon:'No obligation: 20 minutes by phone or video are enough.',hcta:'Arrange a call',usp:'<li><b>Reach new visitors.</b> A game people open every day and pass on.</li><li><b>Show your collection.</b> Every photo leads to an object and into your exhibition.</li><li><b>No extra work for your team.</b> You choose photos, we take care of everything else.</li>',bandh:'Do you like the draft?',bandp:'In 20 minutes we show you how it becomes your app, what we need from you and what it costs. No obligation.',subj:'When in History for '+D('en'),
 st1p:'Pictures from your collection, from '+M.min+' to today. You choose, we prepare them.',s2h:'Your photos. Your stories.',s2p:'The texts on the back come from your team or from us for your approval. Tap a card and it turns over.',
 end:t=>t+' of 9 points. Every round ends with an appetite for the exhibition.',
 meye:M.dat?'For '+M.dat.en:M.name.en,mh2:'Our offer for your museum.',msub:'We build the app with your photos, in your colours and under your name. Visitors play on site or at home and get to know your holdings.',
 ml2:'Rounds for the permanent and temporary exhibitions, by QR code in the building',tsmall:M.name.en+(M.ort?' · '+M.ort:''),th3:M.thema.en+', year by year.',tp:'The sample photos here are freely usable pictures. Your version shows images from your collection.',mcta:'Arrange a call'
}}};
let TM=mkTM();
const TG={de:{
 by:'für Museen, Archive und Gedenkstätten',ttl:'When in History für Museen',eyebrow:'Für Museen, Archive und Gedenkstätten',h1:'Ihre Sammlung. <em>Als Spiel.</em>',
 lead:'Ihre Besucher sehen ein Foto aus Ihrem Bestand und schätzen das Jahr. Die Karte dreht sich und erzählt die Geschichte dahinter. Als eigene App, in Ihrem Erscheinungsbild.',
 cta:'Gespräch vereinbaren',cta2:'Erst ausprobieren',hcta:'Gespräch vereinbaren',soon:'Unverbindlich: 20 Minuten am Telefon oder per Video genügen.',
 usp:'<li><b>Neue Besucher erreichen.</b> Ein Spiel, das man täglich öffnet und weiterschickt.</li><li><b>Ihre Sammlung zeigen.</b> Jedes Foto führt in Ihre Ausstellung.</li><li><b>Kein Aufwand im Haus.</b> Sie wählen Fotos aus, alles andere übernehmen wir.</li>',
 st1p:'Aufnahmen aus Ihrer Sammlung. Sie wählen aus, wir bereiten auf. 50 bis 100 Fotos reichen für den Start.',s2h:'Ihre Fotos. Ihre Geschichten.',s2p:'Hier sechs Beispielkarten aus unserem Spiel. In Ihrer Fassung stehen Bilder und Texte aus Ihrem Haus. Tippen Sie eine Karte an, dann dreht sie sich um.',
 cih:'So sieht es in der App aus.',cip:'Sechs Spielarten, vom täglichen Rätsel bis zur Runde mit der Schulklasse. Farben, Schrift und Logo passen wir an Ihr Haus an.',
 bandh:'Passt das zu Ihrem Haus?',bandp:'In 20 Minuten zeigen wir Ihnen, wie daraus Ihre App wird, was wir dafür von Ihnen brauchen und was es kostet. Unverbindlich.',who:'Ihr Ansprechpartner: <strong>Michael Leicht</strong>, Leotio GmbH',
 box1:'Erst sehen, dann entscheiden',box2:'Auf Wunsch bauen wir Ihnen vor dem Gespräch einen persönlichen Entwurf: diese Seite und die App im Erscheinungsbild Ihres Hauses, nur für Sie sichtbar.',
 meye:'Unser Angebot',mh2:'When in History für Ihr Haus.',msub:'Wir bauen die App mit Ihren Fotos, in Ihren Farben und unter Ihrem Namen. Besucher spielen vor Ort oder zu Hause und lernen Ihre Bestände kennen.',
 ml2:'Eigene Runden zur Dauerausstellung und zu Wechselausstellungen, per QR-Code im Haus',mcta:'Gespräch vereinbaren',subj:'When in History für unser Haus',end:t=>t+' von 9 Punkten. So endet jede Runde mit Lust auf die Ausstellung.'
},en:{
 by:'for museums, archives and memorial sites',ttl:'When in History for museums',eyebrow:'For museums, archives and memorial sites',h1:'Your collection. <em>As a game.</em>',
 lead:'Your visitors see a photo from your holdings and guess the year. The card turns over and tells the story behind it. As your own app, in your own look.',
 cta:'Arrange a call',cta2:'Try it first',hcta:'Arrange a call',soon:'No obligation: 20 minutes by phone or video are enough.',
 usp:'<li><b>Reach new visitors.</b> A game people open every day and pass on.</li><li><b>Show your collection.</b> Every photo leads into your exhibition.</li><li><b>No extra work for your team.</b> You choose photos, we take care of everything else.</li>',
 st1p:'Pictures from your collection. You choose, we prepare them. 50 to 100 photos are enough to start.',s2h:'Your photos. Your stories.',s2p:'Here are six sample cards from our game. Your version shows pictures and texts from your museum. Tap a card and it turns over.',
 cih:'This is how it looks in the app.',cip:'Six ways to play, from the daily puzzle to a round with a school class. We match colours, typeface and logo to your museum.',
 bandh:'Would this suit your museum?',bandp:'In 20 minutes we show you how it becomes your app, what we need from you and what it costs. No obligation.',who:'Your contact: <strong>Michael Leicht</strong>, Leotio GmbH',
 box1:'See it first, then decide',box2:'If you like, we build a personal draft before the call: this page and the app in your museum’s look, visible only to you.',
 meye:'Our offer',mh2:'When in History for your museum.',msub:'We build the app with your photos, in your colours and under your name. Visitors play on site or at home and get to know your holdings.',
 ml2:'Rounds for the permanent and temporary exhibitions, by QR code in the building',mcta:'Arrange a call',subj:'When in History for our museum',end:t=>t+' of 9 points. Every round ends with an appetite for the exhibition.'
}};
const TV={museum:TM,museen:TG};
const mlogo=()=>MUSEUM.logo==='sq3'?'<span class="mlogo"><b></b><b></b><b></b></span>':'<span class="mlogo mono">'+(MUSEUM.mono||'')+'</span>';
const $=id=>document.getElementById(id);
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
let lang=(navigator.language||'de').toLowerCase().startsWith('de')?'de':'en',V='';
const H=()=>V==='museum';
const tx=k=>(V&&k in TV[V][lang])?TV[V][lang][k]:(T[lang][k]??'');
const cards=()=>H()?MUSEUM.cards:BASE_CARDS, game=()=>H()?MUSEUM.game:[0,1,3];
const credit=c=>tx('photo')+': '+(c.c||tx('unk'))+' · '+LIC[lang][c.l];
/* Ton */
let soundOn=false,ctx=null,buf=null,lastT=0;
function initAudio(){if(ctx||!soundOn)return;try{ctx=new (window.AudioContext||window.webkitAudioContext)();fetch('/when-in-history/klack.mp3').then(r=>r.arrayBuffer()).then(a=>ctx.decodeAudioData(a,b=>{buf=b},()=>{})).catch(()=>{})}catch(e){ctx=null}}
function clack(){if(!soundOn||!ctx||!buf)return;const t=ctx.currentTime;if(t-lastT<.03)return;lastT=t;try{if(ctx.state==='suspended')ctx.resume();const g=ctx.createGain();g.gain.value=.5+Math.random()*.3;g.connect(ctx.destination);const s=ctx.createBufferSource();s.buffer=buf;s.playbackRate.value=.9+Math.random()*.3;s.connect(g);s.start()}catch(e){}}
/* Klappanzeige */
const SET='0123456789?';
function makeBoard(el,n,sound){const ds=[];for(let i=0;i<n;i++){const d=document.createElement('div');d.className='d';d.innerHTML='<div class="half top"><span></span></div><div class="half bot"><span></span></div><div class="half ft"><span></span></div><div class="half fb"><span></span></div>';el.appendChild(d);const q=c=>d.querySelector(c+' span');const o={top:q('.top'),bot:q('.bot'),ft:q('.ft'),fb:q('.fb'),cur:10,target:10,busy:false};o.top.textContent=o.bot.textContent='?';ds.push(o)}
 function put(o,k){o.top.textContent=o.bot.textContent=SET[k];o.cur=k}
 function run(o){if(o.busy||o.cur===o.target)return;const N=SET.length,fwd=(o.target-o.cur+N)%N,dir=fwd<=N/2?1:-1,dist=Math.min(fwd,N-fwd),next=(o.cur+dir+N)%N;
  if(reduce){put(o,next);return run(o)}o.busy=true;const T=dist>2?70:120;o.ft.textContent=SET[o.cur];o.fb.textContent=SET[next];o.top.textContent=SET[next];const ft=o.ft.parentNode,fb=o.fb.parentNode;ft.style.visibility='visible';
  ft.animate([{transform:'rotateX(0deg)'},{transform:'rotateX(-90deg)'}],{duration:T/2,easing:'ease-in',fill:'forwards'}).onfinish=()=>{ft.style.visibility='hidden';fb.style.visibility='visible';
   fb.animate([{transform:'rotateX(90deg)'},{transform:'rotateX(0deg)'}],{duration:T/2,easing:'ease-out',fill:'forwards'}).onfinish=()=>{o.bot.textContent=SET[next];fb.style.visibility='hidden';o.cur=next;o.busy=false;if(sound)clack();run(o)}}}
 return{show(s,instant){[...String(s)].forEach((c,i)=>{const k=SET.indexOf(c);ds[i].target=k;if(instant)put(ds[i],k);else run(ds[i])})}}}
/* Spiel */
const board=makeBoard($('board'),4,true),r=$('r'),msg=$('msg'),photo=$('photo');
let round=0,total=0,revealed=false;
function fillBack(c){$('byr').textContent=c.y;$('bh').textContent=c[lang][0];$('bp').textContent=c[lang][1];$('bc').textContent='ⓘ '+credit(c)}
function load(){const G=game(),c=cards()[G[round]];photo.classList.remove('rev');$('hint').hidden=true;
 setTimeout(()=>{$('img').src='/when-in-history/img/'+c.f+'.jpg';fillBack(c)},reduce||!revealed?0:300);$('img').alt=tx('alt');$('board').classList.remove('hit');$('count').textContent=tx('count')(round+1,G.length);revealed=false;r.disabled=false;board.show(r.value);goLabel()}
function goLabel(){$('go').textContent=tx('go')+' · '+r.value}
function reset(){round=0;total=0;revealed=false;const mn=H()?MUSEUM.min:1835,mx=H()?MUSEUM.max:2025;r.min=mn;r.max=mx;r.value=H()?MUSEUM.start:1960;$('e0').textContent=mn;$('e1').textContent=mx;r.setAttribute('aria-label',tx('slider'));load();msg.textContent=tx('start');$('snd').textContent=tx(soundOn?'son':'soff');$('hint').textContent=tx('hint')}
r.addEventListener('input',()=>{if(!revealed){board.show(r.value);goLabel();msg.textContent=''}});
r.addEventListener('pointerdown',initAudio);
photo.onclick=()=>{if(revealed)photo.classList.toggle('rev')};
$('go').onclick=()=>{initAudio();const G=game();
 if(round>=G.length){reset();return}
 if(!revealed){const c=cards()[G[round]],g=+r.value,d=Math.abs(g-c.y),p=d===0?3:d<=2?2:d<=5?1:0;total+=p;revealed=true;r.disabled=true;board.show(c.y);
  setTimeout(()=>{$('board').classList.add('hit');photo.classList.add('rev');$('hint').hidden=false;msg.textContent=(d===0?tx('hit'):tx('off')(d))+' '+tx('pts')(p)},reduce?0:650);
  $('go').textContent=tx(round===G.length-1?'res':'next')}
 else{round++;if(round>=G.length){msg.textContent=tx('end')(total);$('go').textContent=tx('again');$('count').textContent=tx('done')}else{load();msg.textContent=''}}};
$('snd').onclick=()=>{soundOn=!soundOn;$('snd').textContent=tx(soundOn?'son':'soff');$('snd').setAttribute('aria-pressed',soundOn);initAudio()};
/* Karten-Streifen, Spielmodi, Nachweise */

/* Karussell: die Spielarten als App-Ansichten, allgemein im App-Stil, je Museum in dessen Stil */
const SH={de:{tabs:['Heute','Spielen','Sammlung','Party'],gtab:'Gruppe',day:'Tagesrunde',play:'Heute spielen',wk:'Diese Woche',n:'Foto 2 von 5',lock:'Tipp abgeben',pts:'+2 Punkte · 2 Jahre daneben',see:'In der Ausstellung ansehen →',tl:'Zeitleiste',tlh:'Was war zuerst?',chk:'Reihenfolge prüfen',col:'Sammlung',got:'38 % gesammelt',q:['Raumfahrt','Erfindungen','Sport'],qm:['Nachkriegsjahre','Geteiltes Land','Einheit'],grp:'Partymodus',grpm:'Gruppenmodus',code:'Raum-Code',join:'5 spielen mit',pl:['Anna','Ben','Carla'],plm:['Klasse 9b','Team Rhein','Anna & Ben'],wd:'Foto des Tages',
 cap:[['Tagesrunde','Fünf Fotos, für alle dieselben. Ergebnis teilen und die Serie halten.'],['Freies Spiel','So viele Runden, wie du magst. Regler ziehen, die Anzeige klappt mit.'],['Auflösung','Die Karte dreht sich und erzählt, was zu sehen ist.'],['Zeitleiste','Fotos in die richtige Reihenfolge schieben. Klingt leicht, ist es nicht.'],['Quartette','Jeder Treffer landet im Album. Vier Karten ergeben ein Quartett.'],['Partymodus','Raum öffnen, Code weitersagen, alle tippen am eigenen Handy.'],['Widget','Das Foto des Tages auf dem Startbildschirm.']],
 capm:[['Tagesrunde','Jeden Tag fünf Fotos aus Ihrer Sammlung, für alle dieselben.'],['Freies Spiel','Foto, Klappanzeige und Regler, in Ihren Farben.'],['Auflösung','Ihr Text auf der Rückseite, mit Weg in die Ausstellung.'],['Zeitleiste','Besucher ordnen Ihre Fotos in die richtige Reihenfolge.'],['Quartette','Sammeln nach Ihren Ausstellungsbereichen.'],['Gruppenmodus','Für Führungen und Schulklassen: Code an die Wand, alle raten mit.'],['Widget','Ihr Foto des Tages auf dem Startbildschirm Ihrer Besucher.']]},
en:{tabs:['Today','Play','Collection','Party'],gtab:'Group',day:'Daily round',play:'Play today',wk:'This week',n:'Photo 2 of 5',lock:'Submit guess',pts:'+2 points · 2 years off',see:'See it in the exhibition →',tl:'Timeline',tlh:'What came first?',chk:'Check the order',col:'Collection',got:'38 % collected',q:['Spaceflight','Inventions','Sport'],qm:['Post-war years','A divided country','Unity'],grp:'Party mode',grpm:'Group mode',code:'Room code',join:'5 playing',pl:['Anna','Ben','Carla'],plm:['Class 9b','Team Rhine','Anna & Ben'],wd:'Photo of the day',
 cap:[['Daily round','Five photos, the same for everyone. Share your result and keep your streak.'],['Free play','As many rounds as you like. Drag the slider and the display flips along.'],['Reveal','The card turns over and tells you what you are looking at.'],['Timeline','Put photos in the right order. Sounds easy. It is not.'],['Quartets','Every hit goes into your album. Four cards make a quartet.'],['Party mode','Open a room, pass on the code, everyone guesses on their own phone.'],['Widget','The photo of the day on your home screen.']],
 capm:[['Daily round','Five photos from your collection every day, the same for everyone.'],['Free play','Photo, flap display and slider, in your colours.'],['Reveal','Your text on the back, with a path into the exhibition.'],['Timeline','Visitors put your photos in the right order.'],['Quartets','Collecting by your exhibition areas.'],['Group mode','For tours and school classes: code on the wall, everyone joins in.'],['Widget','Your photo of the day on your visitors’ home screens.']]}};
function shots(){const L=SH[lang],c=cards(),N=c.length,C=k=>c[k%N],im=(k,h)=>`<img class="ph" style="height:${h}px" alt="" src="/when-in-history/img/${C(k).f}.jpg">`,sm=(k,i)=>`<img alt="" style="object-position:${i*33}% 50%" src="/when-in-history/img/${C(k).f}.jpg">`,
 logo=H()?mlogo():'<span class="wl"><b></b><b></b><b></b><b></b></span>',ah=`<div class="ah">${logo}<span>${tx('app')}</span></div>`,tb=V?[...L.tabs.slice(0,3),L.gtab]:L.tabs,
 tabs=i=>'<div class="tabs">'+tb.map((t,k)=>`<span${k===i?' class="on"':''}>${t}</span>`).join('')+'</div>',tiles=(t,b)=>'<div class="row">'+[...String(t)].map(x=>`<span class="tile${b?' b':''}">${x}</span>`).join('')+'</div>';
 const a=C(1),ord=[4,0,1].map(C),thema=H()?MUSEUM.thema[lang]:V?(lang==='de'?'Ihr Thema. Jeden Tag.':'Your theme. Every day.'):(lang==='de'?'Fünf Fotos. Ein Tag.':'Five photos. One day.');
 const S=[
 `<div class="bd"><span class="lbl">${L.day}</span><span class="ttl">${thema}</span>${im(4,200)}<div class="bt">${L.play}</div><span class="lbl g">${L.wk}</span><div class="row"><span class="dot on">✓</span><span class="dot on">✓</span><span class="dot on">✓</span><span class="dot"></span><span class="dot"></span><span class="dot"></span><span class="dot"></span></div></div>${tabs(0)}`,
 `<div class="bd"><span class="lbl">${L.n}</span>${im(1,226)}${tiles(a.y-2)}<div class="sl"></div><div class="bt">${L.lock} · ${a.y-2}</div></div>${tabs(1)}`,
 `<div class="bd"><div class="bk"><span class="yr">${a.y}</span><b>${a[lang][0]}</b><span>${a[lang][1]}</span>${V?`<span class="ln">${L.see}</span>`:''}<span class="cr">ⓘ ${credit(a)}</span></div>${tiles(a.y,1)}<span class="lbl" style="text-align:center;padding-bottom:10px">${L.pts}</span></div>${tabs(1)}`,
 `<div class="bd"><span class="lbl">${L.tl}</span><span class="ttl">${L.tlh}</span>`+ord.map((x,i)=>`<div class="tl"><b>${i+1}</b><img alt="" src="/when-in-history/img/${x.f}.jpg"><span>${x[lang][0]}</span><i>≡</i></div>`).join('')+`<div class="bt" style="margin-top:auto;margin-bottom:12px">${L.chk}</div></div>${tabs(1)}`,
 `<div class="bd"><span class="lbl">${L.col}</span><span class="ttl">${L.got}</span>`+[[0,'4/4',[0,2,3,5]],[1,'3/4',[1,2,3]],[2,'1/4',[4]]].map(q=>`<div class="q"><div class="hd">${(H()?(MUSEUM.q?MUSEUM.q[lang]:L.qm):L.q)[q[0]]}<span>${q[1]}</span></div><div class="row">${q[2].map(sm).join('')}${'<span class="e">?</span>'.repeat(4-q[2].length)}</div></div>`).join('')+`</div>${tabs(2)}`,
 `<div class="bd"><span class="lbl">${V?L.grpm:L.grp}</span><span class="lbl g">${L.code}</span>${tiles('K7QX')}<div class="qr"></div><span class="lbl g">${L.join}</span><div>`+(V?L.plm:L.pl).map((n,i)=>`<div class="pl"><span>${i+1}. ${n}</span><b>${[11,9,8][i]}</b></div>`).join('')+`</div></div>${tabs(3)}`,
 `<div class="home"><div class="icons">${'<i></i>'.repeat(8)}</div><div class="wdg"><img alt="" src="/when-in-history/img/${C(0).f}.jpg"><span class="wlbl">${logo}${L.wd}</span><div class="wt">${'<i>1</i><i>9</i><i>?</i><i>?</i>'}</div></div><div class="icons">${'<i></i>'.repeat(4)}</div></div>`];
 const cap=V?L.capm:L.cap;
 return S.map((h,i)=>`<figure class="shot"><div class="scr">${i<6?ah:''}${h}</div><figcaption><b>${cap[i][0]}</b>${cap[i][1]}</figcaption></figure>`).join('')}
$('cl').onclick=()=>$('shots').scrollBy({left:-290,behavior:'smooth'});$('cr').onclick=()=>$('shots').scrollBy({left:290,behavior:'smooth'});
function render(){
 document.documentElement.lang=lang;document.querySelectorAll('[data-t]').forEach(e=>e.innerHTML=tx(e.dataset.t));
 document.querySelectorAll('.lang button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.l===lang));
 $('strip').innerHTML=cards().map(c=>`<button class="flip" aria-label="${c[lang][0].replace(/"/g,'')}"><div class="inner"><div class="face front"><img loading="lazy" src="/when-in-history/img/${c.f}.jpg" alt=""></div><div class="face back"><span class="yr">${c.y}</span><h4>${c[lang][0]}</h4><p>${c[lang][1]}</p><small>ⓘ ${credit(c)}</small></div></div></button>`).join('');
 $('strip').querySelectorAll('.flip').forEach(b=>b.onclick=()=>b.classList.toggle('rev'));
 $('credits').textContent=tx('cred')+': '+cards().map(c=>c[lang][0]+' ('+c.y+'): '+credit(c)+', '+tx('via')).join(' · ');
 document.title=V?tx('ttl'):(lang==='de'?'When in History – Wann war das?':'When in History – When was that?');
 $('shots').innerHTML=shots();const al=$('alogo');if(al)al.innerHTML=mlogo();
 if(MODE){const e=lang==='en',H=(q,u)=>document.querySelectorAll(q).forEach(x=>x.href=u);H('a.by',e?'/studios/':'/de/studios/');H('footer a[data-t=f1]',e?'/privacy/':'/de/datenschutz/');H('footer a[data-t=f2]',e?'/imprint/':'/de/impressum/')}
 const mail='mailto:info@leotio.com'+(V?'?subject='+encodeURIComponent(tx('subj')):'');document.querySelectorAll('.mail').forEach(a=>a.href=mail);$('c1').classList.toggle('call',!!V);$('c1').href=V?mail:'#spiel';$('c2').href=V?'#spiel':'#ci';
 reset()}
/* Tafel im Museums-Teil blättert durch Jahre */
const mb=makeBoard($('mboard'),4,false);let mi=0;const YEARS=['19??','1888','1903','1972','18??','1900','1981'];mb.show(YEARS[0],true);
if(!reduce)setInterval(()=>{const Y=H()?MUSEUM.jahre:YEARS;mi=(mi+1)%Y.length;mb.show(Y[mi])},2600);
/* Varianten und Sprache */
function variant(v){V=v;document.body.dataset.v=v;document.querySelectorAll('#preview button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.v===v));const st=document.documentElement.style,m=v==='museum',M=MUSEUM;st.setProperty('--acc',m?M.ink||M.acc:'#E0A458');st.setProperty('--acc2',m?M.ink||M.acc:'#C96B3C');
 [['--mc',M.acc],['--mct',M.acct||'#fff'],['--mt',M.ink||M.acc],['--mcta',M.cta||M.acc],['--mctat',M.ctat||M.acct||'#fff'],['--mfont',M.font],['--mhf',M.hf],['--mhw',M.hw],['--mhw2',M.hw2||M.hw],['--mht',M.ht],['--mhs',M.hs],['--mhc',M.hc],['--mhe',M.he],['--mr',M.r],['--mband',M.band],['--mbandt',M.bandt],['--mbg2',M.bg2]].forEach(([k,x])=>m&&x?st.setProperty(k,x):st.removeProperty(k));render()}
function setMuseum(m){MUSEUM=m;TM=mkTM();TV.museum=TM}

document.querySelectorAll('.lang button').forEach(b=>b.onclick=()=>{lang=b.dataset.l;render()});
/* Start. MODE '' = Vorschau mit Schalter, 'museen' = allgemeine Museums-Seite, 'p' = persönliche Seite unter /p/CODE/ (Daten und Zählung über den Zähldienst) */
const MODE='p',API='https://leotio-seiten.michaelleicht.workers.dev';
let CODE='';
const NZ=(()=>{try{const q=new URLSearchParams(location.search);if(q.has('nz')){q.get('nz')==='0'?localStorage.removeItem('wih-nz'):localStorage.setItem('wih-nz','1')}return localStorage.getItem('wih-nz')==='1'}catch(e){return false}})();
function hit(kind){if(NZ||!CODE)return;try{fetch(API+'/h/'+CODE+'/'+kind,{method:'POST',keepalive:true,mode:'cors'}).catch(()=>{})}catch(e){}}
document.addEventListener('click',e=>{if(MODE&&e.target.closest&&e.target.closest('.mail'))hit('kontakt')});
if(MODE==='p'){CODE=(location.pathname.match(/\/p\/(\d{6})(\/|$)/)||[])[1]||'';let done=false;
 const fin=m=>{if(done)return;done=true;if(m&&m.name){setMuseum(m);if(m.lang)lang=m.lang;variant('museum')}else variant('museen');document.body.classList.remove('wait')};
 setTimeout(()=>fin(null),4000);
 fetch(API+'/m/'+CODE+(NZ?'?nz=1':''),{mode:'cors'}).then(r=>r.ok?r.json():null).then(fin).catch(()=>fin(null))}
else if(MODE==='museen'){const c=new URLSearchParams(location.search).get('c');CODE=/^\d{6}$/.test(c||'')?c:'museen-'+lang;variant('museen');hit('aufruf')}
else render();
