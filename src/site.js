/* Phil-Andreou: shared behaviour for every page. Each block runs only when its elements exist. */
(()=>{
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const fine=matchMedia('(pointer:fine)').matches;

/* Images fade in once decoded */
$$('.ph img').forEach(i=>{const on=()=>i.classList.add('ld');if(i.complete&&i.naturalWidth)on();else i.addEventListener('load',on)});

/* Nav state and hero parallax */
const nav=$('#nav');
const px=$$('[data-px]').map(el=>[el,el.querySelector('.hm-px,.pg-px')]).filter(x=>x[1]);
const onScroll=()=>{const y=scrollY;nav.classList.toggle('sc',y>12);if(reduce)return;
 px.forEach(([el,inner])=>{const top=el.offsetTop,h=el.offsetHeight;if(y<top+h)inner.style.transform=`translate3d(0,${((y-Math.max(0,top-innerHeight))*.08).toFixed(1)}px,0)`})};
addEventListener('scroll',onScroll,{passive:true});addEventListener('resize',onScroll);onScroll();

/* Smooth wheel scrolling on mouse and trackpad, native on touch */
let smoothTo=null;
if(!reduce&&fine){
 let cur=scrollY,tgt=scrollY,run=false,last=0;
 const max=()=>document.documentElement.scrollHeight-innerHeight;
 const loop=t=>{const dt=last?Math.min(48,t-last):16.7;last=t;cur+=(tgt-cur)*(1-Math.pow(.9,dt/16.7));
  if(Math.abs(tgt-cur)<.4){cur=tgt;run=false;last=0}scrollTo(0,cur);if(run)requestAnimationFrame(loop)};
 const go=()=>{if(!run){run=true;requestAnimationFrame(loop)}};
 addEventListener('wheel',e=>{if(e.ctrlKey||Math.abs(e.deltaX)>Math.abs(e.deltaY))return;
  if(e.target.closest&&e.target.closest('textarea,select,.dd-p'))return;
  e.preventDefault();if(!run)cur=tgt=scrollY;
  const d=e.deltaY*(e.deltaMode===1?40:e.deltaMode===2?innerHeight:1);
  tgt=Math.max(0,Math.min(max(),tgt+d));go()},{passive:false});
 addEventListener('scroll',()=>{if(!run)cur=tgt=scrollY},{passive:true});
 smoothTo=y=>{if(!run)cur=scrollY;tgt=Math.max(0,Math.min(max(),y));go()};
}
document.addEventListener('click',e=>{const a=e.target.closest('a[href^="#"]');if(!a)return;const id=a.getAttribute('href');
 const el=id.length>1?document.querySelector(id):document.body;if(!el)return;e.preventDefault();
 const y=id==='#top'||id.length<2?0:el.getBoundingClientRect().top+scrollY-88;
 if(smoothTo)smoothTo(y);else scrollTo({top:y,behavior:reduce?'auto':'smooth'})});

/* Mobile menu */
const bg=$('.burger'),dr=$('#drawer');
if(bg){const lo=bg.getAttribute('aria-label'),lc=bg.dataset.close;
 const setM=o=>{dr.classList.toggle('open',o);nav.classList.toggle('open',o);document.documentElement.classList.toggle('m-open',o);bg.setAttribute('aria-expanded',o);bg.setAttribute('aria-label',o?lc:lo)};
 bg.addEventListener('click',()=>setM(!dr.classList.contains('open')));
 dr.addEventListener('click',e=>{if(e.target.closest('a'))setM(false)});
 const acc=dr.querySelector('.dr-acc');if(acc)acc.addEventListener('click',()=>{const o=acc.getAttribute('aria-expanded')!=='true';acc.setAttribute('aria-expanded',o);dr.querySelector('.dr-sv').classList.toggle('on',o)});
 addEventListener('keydown',e=>{if(e.key==='Escape'&&dr.classList.contains('open')){setM(false);bg.focus()}});
 addEventListener('resize',()=>{if(innerWidth>1080&&dr.classList.contains('open'))setM(false)});}

/* Reveal: blur and rise, headings word by word, staggered children */
const io=new IntersectionObserver(es=>es.forEach(x=>{if(x.isIntersecting){x.target.classList.add('in');io.unobserve(x.target)}}),{rootMargin:'0px 0px -10% 0px'});
$$('h2.rv,h3.rv').forEach(h=>{h.classList.add('rv-w');let i=0;
 const walk=n=>[...n.childNodes].forEach(c=>{if(c.nodeType===3){const f=document.createDocumentFragment();
  c.textContent.split(/(\s+)/).forEach(t=>{if(!t)return;if(/^\s+$/.test(t)){f.append(' ');return}
   const o=document.createElement('span'),w=document.createElement('span');o.className='wo';w.className='wi';w.textContent=t;w.style.setProperty('--i',i++);o.append(w);f.append(o)});
  c.replaceWith(f)}else if(c.nodeType===1&&c.tagName!=='BR')walk(c)});walk(h)});
$$('[data-st]').forEach(c=>[...c.children].forEach((k,i)=>k.style.setProperty('--i',Math.min(i,14))));
$$('.rv,[data-st],.rv-m,.rvp').forEach(el=>io.observe(el));

/* Footer wordmark spans the content width exactly */
const fm=$('.ft-mark');if(fm){const fs=fm.querySelector('span');
 const fit=()=>{fm.style.fontSize='100px';fm.style.fontSize=(100*fm.clientWidth/fs.scrollWidth*.995).toFixed(2)+'px'};
 fit();addEventListener('resize',fit);document.fonts&&document.fonts.ready.then(fit);}

/* Statement that inks in as you scroll */
const say=$('#say');if(say){say.innerHTML=say.textContent.trim().split(/\s+/).map(w=>`<span class="w">${w}</span>`).join(' ');
 const ws=[...say.querySelectorAll('.w')];
 const ink=()=>{const r=say.getBoundingClientRect(),vh=innerHeight,p=Math.min(1,Math.max(0,(vh*.85-r.top)/(r.height+vh*.35)));const n=Math.round(p*ws.length);ws.forEach((w,i)=>w.classList.toggle('on',i<n))};
 if(reduce)ws.forEach(w=>w.classList.add('on'));else{addEventListener('scroll',ink,{passive:true});ink()}}

/* Home services: the section pins and the row slides sideways; cards fan and tilt */
const hs=$('#hs');if(hs){const track=$('#stack'),cards=[...track.children],hsb=$('#hsb'),hsn=$('#hsn');let hsLen=0,hsNative=false;
 const hsTick=()=>{if(hsNative)return;const p=Math.min(1,Math.max(0,-hs.getBoundingClientRect().top/Math.max(1,hsLen)));
  track.style.transform=`translate3d(${(-p*hsLen).toFixed(1)}px,0,0)`;hsb.style.transform=`scaleX(${p.toFixed(4)})`;
  hsn.textContent=String(Math.round(p*(cards.length-1))+1).padStart(2,'0')+' / '+String(cards.length).padStart(2,'0');
  const vw=innerWidth;cards.forEach(c=>{const b=c.getBoundingClientRect();const a=Math.max(-1,Math.min(1,((b.left+b.width/2)-vw/2)/(vw*.6)));
   c.firstElementChild.style.transform=`translate3d(0,${(Math.abs(a)*34).toFixed(1)}px,0) rotate(${(a*4).toFixed(2)}deg) scale(${(1-Math.abs(a)*.06).toFixed(4)})`})};
 const hsSetup=()=>{hsNative=reduce||innerWidth<=900;hs.classList.toggle('native',hsNative);
  if(hsNative){hs.style.height='';track.style.transform='';cards.forEach(c=>c.firstElementChild.style.transform='');return}
  const last=cards[cards.length-1],pad=parseFloat(getComputedStyle(track).paddingLeft)||0;
  hsLen=Math.max(0,last.offsetLeft+last.offsetWidth+pad-innerWidth);hs.style.height=(hsLen+innerHeight)+'px';hsTick()};
 let hq=0;addEventListener('scroll',()=>{if(!hq){hq=1;requestAnimationFrame(()=>{hq=0;hsTick()})}},{passive:true});
 addEventListener('resize',hsSetup);hsSetup();addEventListener('load',hsSetup);}

/* Mobile call-to-action bar appears after the hero */
const mb=$('#mbar'),mt=$('.hero-acts,.h-acts,.pg-hero,.u-hero');
if(mb&&mt)new IntersectionObserver(([x])=>mb.classList.toggle('show',!x.isIntersecting&&x.boundingClientRect.top<0)).observe(mt);


/* Wix Forms: the quote form posts into the "Quote request" form (dashboard: Wix Forms > Quote request) */
const WF={client:'710e5e43-6292-4dd0-8e74-367f46678f91',form:'85797502-f61e-4af0-a9f4-8e2baa91a267',api:'https://www.wixapis.com',
 f:{svc:'services_ocgwzk',name:'name_8k1922',phone:'phone_q7vrqf',email:'email_4348rn',company:'company_l69i28',size:'size_and_quantity_xotfhk',date:'needed_by_11f801',msg:'details_7rtrls',page:'page_wdv2cb'}};
async function wfToken(fresh){const K='pa-wix-token';if(!fresh){try{const t=JSON.parse(localStorage.getItem(K)||'null');if(t&&t.exp>Date.now()+60000)return t.access}catch(_){}}
 const r=await fetch(WF.api+'/oauth2/token',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({clientId:WF.client,grantType:'anonymous'})});
 if(!r.ok)throw new Error('token '+r.status);const j=await r.json();try{localStorage.setItem(K,JSON.stringify({access:j.access_token,exp:Date.now()+(j.expires_in||3600)*1000}))}catch(_){}return j.access_token}
async function wfSubmit(values,retry){const tok=await wfToken(retry);
 const r=await fetch(WF.api+'/form-submission-service/v4/submissions',{method:'POST',headers:{'Content-Type':'application/json',Authorization:tok},body:JSON.stringify({submission:{formId:WF.form,submissions:values}})});
 if((r.status===401||r.status===403)&&!retry)return wfSubmit(values,true);
 if(!r.ok)throw new Error('submit '+r.status+' '+(await r.text()).slice(0,300));return r.json()}

/* Enquiry form: two steps, inline checks, then the thank-you page */
const qf=$('#qf');if(qf){const p1=$('#p1'),p2=$('#p2'),sp=$$('#steps span');
 const pre=new URLSearchParams(location.search).get('s');
 if(pre)$$('#picks input').forEach(b=>{if(b.dataset.k===pre)b.checked=true});
 document.addEventListener('click',e=>{const g=e.target.closest('[data-pick]');if(!g)return;const b=qf.querySelector(`#picks input[data-k="${g.dataset.pick}"]`);if(b)b.checked=true});
 $('#go').addEventListener('click',()=>{p1.hidden=true;p2.hidden=false;sp[1].classList.add('on');$('#name').focus()});
 $('#back').addEventListener('click',()=>{p2.hidden=true;p1.hidden=false;sp[1].classList.remove('on')});
 const bad=(id,on)=>$('#f-'+id).classList.toggle('bad',on);
 ['name','phone','email'].forEach(id=>$('#'+id).addEventListener('input',()=>bad(id,false)));
 qf.addEventListener('submit',e=>{e.preventDefault();const n=$('#name').value.trim(),ph=$('#phone').value.trim(),em=$('#email').value.trim();
  bad('name',!n);bad('phone',!ph&&!em);bad('email',!!em&&!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(em));
  const f=qf.querySelector('.field.bad input');if(f){f.focus();return}
  const btn=$('#send'),bt=$('#send .bt'),lbl=bt.textContent,fe=$('#fe');fe.hidden=true;btn.disabled=true;bt.textContent=qf.dataset.sending;
  const v=id=>$('#'+id).value.trim(),svc=[...qf.querySelectorAll('#picks input:checked')].map(b=>b.dataset.k);
  let tel=ph.replace(/[^\d+]/g,'');if(tel&&!tel.startsWith('+'))tel=(tel.startsWith('00')?'+'+tel.slice(2):(tel.length===8?'+357'+tel:'+'+tel));
  const vals={[WF.f.name]:n,[WF.f.page]:location.pathname+' ('+qf.dataset.lang+')'};
  if(svc.length)vals[WF.f.svc]=svc;if(tel)vals[WF.f.phone]=tel;if(em)vals[WF.f.email]=em;
  [['company','company'],['size','size'],['date','date'],['msg','msg']].forEach(([id,k])=>{const x=v(id);if(x)vals[WF.f[k]]=x});
  wfSubmit(vals).then(()=>{location.href=qf.dataset.next})
   .catch(err=>{console.warn('Quote form',err);fe.textContent=qf.dataset.err;fe.hidden=false;btn.disabled=false;bt.textContent=lbl})});}

/* Work slider on the home page */
const ws=$('#ws');if(ws){const st=$('#wsStage'),T=$('#wsT'),N=$('#wsN'),S=[...st.children],B=[...$('#wsTh').children],D=6000;let cur=0,busy=false,tm=null,vis=false;
 const meta=(i,dir)=>{const o=T.firstElementChild,n=document.createElement('div');const s=S[i].dataset;n.innerHTML=`<b>${s.t}</b><span>${s.c}</span>`;
  if(!o||reduce){T.innerHTML='';T.append(n);return}
  n.className=dir>0?'up':'gone';T.append(n);requestAnimationFrame(()=>requestAnimationFrame(()=>{n.className='';o.className=dir>0?'gone':'up';setTimeout(()=>o.remove(),900)}))};
 const restart=()=>{const b=B[cur];b.classList.remove('on');void b.offsetWidth;b.classList.add('on')};
 const arm=()=>{clearTimeout(tm);if(vis&&!ws.classList.contains('pause')&&!reduce)tm=setTimeout(()=>go(cur+1,1),D)};
 const go=(i,dir)=>{i=(i+S.length)%S.length;if(i===cur||busy)return;dir=dir||(i>cur?1:-1);busy=true;
  const a=S[cur],b=S[i];B[cur].classList.remove('on');void B[i].offsetWidth;B[i].classList.add('on');
  N.textContent=String(i+1).padStart(2,'0');meta(i,dir);$('#wsL').href=b.dataset.h;
  if(reduce){a.className='ws-s';b.className='ws-s on';cur=i;busy=false;arm();return}
  b.className='ws-s'+(dir<0?' rev':'');void b.offsetWidth;
  a.className='ws-s out'+(dir<0?' rv2':'');b.className='ws-s go on';
  setTimeout(()=>{a.className='ws-s';b.className='ws-s on';busy=false},1300);cur=i;arm()};
 ws.style.setProperty('--wsd',D+'ms');meta(0,1);
 $('#wsP').onclick=()=>go(cur-1,-1);$('#wsX').onclick=()=>go(cur+1,1);
 B.forEach((b,i)=>b.onclick=()=>go(i));
 ws.addEventListener('keydown',e=>{if(e.key==='ArrowRight')go(cur+1,1);if(e.key==='ArrowLeft')go(cur-1,-1)});
 ws.addEventListener('mouseenter',()=>{ws.classList.add('pause');clearTimeout(tm)});
 ws.addEventListener('mouseleave',()=>{ws.classList.remove('pause');restart();arm()});
 let x0=null;st.addEventListener('pointerdown',e=>{x0=e.clientX;st.classList.add('drag')});
 addEventListener('pointerup',e=>{if(x0===null)return;const dx=e.clientX-x0;x0=null;st.classList.remove('drag');if(Math.abs(dx)>50)go(cur+(dx<0?1:-1),dx<0?1:-1)});
 new IntersectionObserver(([x])=>{vis=x.isIntersecting;if(vis){restart();arm()}else clearTimeout(tm)},{threshold:.35}).observe(ws);}

/* Work filters: cards fade out, the grid re-flows, the matching cards rise back in */
const flt=$('.flt');if(flt){const g=$('.pj-g'),items=[...g.children];
 flt.addEventListener('click',e=>{const b=e.target.closest('button');if(!b||b.getAttribute('aria-pressed')==='true')return;
  flt.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x===b));const k=b.dataset.f;
  items.forEach(it=>it.classList.add('fade'));
  setTimeout(()=>{g.classList.toggle('filtered',k!=='all');items.forEach(it=>it.classList.toggle('hide',k!=='all'&&it.dataset.s!==k));
   requestAnimationFrame(()=>items.filter(it=>!it.classList.contains('hide')).forEach((it,i)=>setTimeout(()=>it.classList.remove('fade'),i*70)))},reduce?0:380);
  history.replaceState(null,'',k==='all'?location.pathname:'?s='+k)});
 const pre=new URLSearchParams(location.search).get('s');const pb=pre&&flt.querySelector(`[data-f="${pre}"]`);if(pb)pb.click();}

/* Services menu: hovering a row swaps the preview photo */
const dl=$('.dd-list');if(dl){const rs=[...dl.children],ims=$$('.dd-im');
 const set=i=>{rs.forEach((r,k)=>r.classList.toggle('on',k===i));ims.forEach((m,k)=>m.classList.toggle('on',k===i))};
 rs.forEach((r,i)=>{r.addEventListener('mouseenter',()=>set(i));r.addEventListener('focus',()=>set(i))});}

/* Remember the chosen language */
$$('.lang a').forEach(a=>a.addEventListener('click',()=>{try{localStorage.setItem('pa-lang',a.getAttribute('hreflang'))}catch(e){}}));
})();

(()=>{const h=document.querySelector('[data-hx]');if(!h)return;const s=[...h.querySelectorAll('.hx-s')],t=[...h.querySelectorAll('.hx-t')],cap=h.querySelector('.hx-cap span');
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;let i=0,tm=null,hov=false,left=6000,st=0;const D=6000;
function go(n,user){s[i].classList.remove('on');s[i].setAttribute('aria-hidden','true');t[i].classList.remove('on');t[i].setAttribute('aria-selected','false');
i=(n+s.length)%s.length;s[i].classList.add('on');s[i].setAttribute('aria-hidden','false');t[i].classList.add('on');t[i].setAttribute('aria-selected','true');
cap.style.opacity=0;setTimeout(()=>{cap.textContent=t[i].dataset.cap;cap.style.opacity=1},250);
const bar=h.querySelector('.hx-tabs');const r=t[i].offsetLeft-bar.offsetLeft;if(r<bar.scrollLeft||r+t[i].offsetWidth>bar.scrollLeft+bar.clientWidth)bar.scrollTo({left:r-16,behavior:'smooth'});
left=D;arm()}
function arm(){clearTimeout(tm);if(RM||hov)return;st=Date.now();tm=setTimeout(()=>go(i+1),left)}
t.forEach((b,n)=>b.addEventListener('click',()=>{if(n!==i)go(n,true)}));
h.querySelector('.hx-tabs').addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();go(i+(e.key==='ArrowRight'?1:-1));t[i].focus()}});
const st0=h.querySelector('.hx-stage,.hero-media');st0.addEventListener('mouseenter',()=>{hov=true;clearTimeout(tm);left=Math.max(600,left-(Date.now()-st));h.classList.add('paused')});
st0.addEventListener('mouseleave',()=>{hov=false;h.classList.remove('paused');arm()});
if(RM)h.classList.add('stopped');
s.slice(1).forEach(f=>{const im=f.querySelector('img');im.loading='eager'});
setTimeout(arm,1500)})();
