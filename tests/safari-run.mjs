import http from "http"; import fs from "fs"; import path from "path"; import {execSync} from "child_process";
import {open} from "/Users/mattthewprokofev/Desktop/vault/projects/work/swissmoney/code/safari/wd.mjs";
const ROOT=process.argv[2], OUT=process.argv[3], PORT=4793;
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);
  if(p==="/frame.html"){r.writeHead(200,{"Content-Type":"text/html"});return r.end('<body style="margin:0"><iframe id="f" src="/index.html" style="width:390px;height:844px;border:0"></iframe></body>');}
  if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":f.endsWith(".js")?"text/javascript":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(PORT);
const idle=()=>parseFloat(execSync("ioreg -c IOHIDSystem | awk '/HIDIdleTime/ {print $NF/1000000000; exit}'").toString());
const res=[]; const ok=(n,c,v="")=>{res.push([c?"OK  ":"FAIL",n,v]);console.log(c?"OK  ":"FAIL",n,v);};
let s;
try{
  if(idle()<5){console.log("СТОП: Matt за компьютером, простой",idle());process.exit(2);}
  s=await open(4455,{width:1440,height:900});
  const raw=s.js.bind(s); s.js=async(c,a)=>{const r=await raw(c,a);return (r&&typeof r==='object'&&!Array.isArray(r)&&'value' in r&&Object.keys(r).length===1)?r:{value:r}};
  const guard=()=>{if(idle()<5)throw new Error("СТОП: простой <5 с");};
  await s.goto(`http://localhost:${PORT}/index.html`); await s.sleep(1500);
  await s.js("localStorage.setItem('p3dintro','true');localStorage.setItem('p3dtheme','\"light\"');return 1"); await s.goto(`http://localhost:${PORT}/index.html`); await s.sleep(2500); guard();
  const vis=(await s.js("return document.visibilityState")).value; ok("окно видимо (visibilityState)",vis==="visible",vis);
  const fonts=(await s.js("return [...document.fonts].filter(f=>f.status==='loaded').map(f=>f.family).join(',')")).value; ok("шрифты загружены Midflite и Inter",/Midflite/.test(fonts)&&/Inter/.test(fonts),fonts);
  const zero=(await s.js("const c=document.createElement('canvas').getContext('2d');c.font='400 40px Inter';return typeof c.letterSpacing")).value; ok("canvas letterSpacing поддержан",zero==="string",zero);
  const vt=(await s.js("return typeof document.startViewTransition")).value; ok("View Transitions доступны",vt==="function",vt);
  // стабильность: кнопка «Новый заказ» на месте за 8 перезагрузок
  const pos=[]; for(let i=0;i<8;i++){await s.goto(`http://localhost:${PORT}/index.html`);await s.sleep(900);pos.push((await s.js("const r=document.getElementById('newOrder').getBoundingClientRect();return Math.round(r.left)+','+Math.round(r.top)")).value);}
  ok("кнопка «Новый заказ» стоит на месте (8 загрузок)",new Set(pos).size===1,[...new Set(pos)].join(" | ")); guard();
  await s.shot(OUT+"/safari-1440-top.png");
  // вкладки и пересчёт
  for(const t of ["knit","ship","orders","guide","print"]){await s.js(`document.querySelector('[data-tab="${t}"]').click();return 1`);await s.sleep(500);
    const o=(await s.js(`const e=document.querySelector('#pane-${t} .panel, #pane-${t}');const sh=document.documentElement.scrollWidth>innerWidth;return {op:+getComputedStyle(document.querySelector('#pane-${t}')).opacity,hs:sh,disp:getComputedStyle(document.querySelector('#pane-${t}')).display}`)).value; ok(`вкладка ${t}: открывается, без горизонтального скролла`,o.disp!=="none"&&!o.hs,JSON.stringify(o));} guard();
  // блоки не исчезают при смене значения
  await s.sleep(2200);
  await s.js("window.__min=1;window.__r=true;const f=()=>{document.querySelectorAll('.payback .pb,.rows .row,.fbody .crow,.fbig>div').forEach(e=>{if(e.offsetParent){const o=+getComputedStyle(e).opacity;if(o<window.__min)window.__min=o}});if(window.__r)requestAnimationFrame(f)};f();return 1");
  for(const v of ["60","70","80"]){await s.js(`const i=document.getElementById('weight');i.value='${v}';i.dispatchEvent(new Event('input',{bubbles:true}));return 1`);await s.sleep(300);}
  const mn=(await s.js("window.__r=false;return window.__min")).value; ok("блоки не исчезают при смене значений",mn>=0.99,String(mn));
  // sticky-колонка не уходит за кадр
  let bad=0; for(const y of [0,500,1200,2000]){await s.js(`window.scrollTo(0,${y});return 1`);await s.sleep(250);const r=(await s.js("const e=document.querySelector('.side');if(!e||!e.offsetParent)return null;const b=e.getBoundingClientRect();return {t:Math.round(b.top),b:Math.round(b.bottom),vh:innerHeight}")).value;if(r&&r.t<=118&&r.b>r.vh-90)bad++;}
  ok("правая колонка не выходит за кадр при прокрутке",bad===0,"нарушений "+bad); guard();
  await s.js("window.scrollTo(0,0);return 1");
  // смена темы без мерцания
  await s.js("window.__min=1;window.__r=true;const f=()=>{document.querySelectorAll('.panel,.tabs,.receipt,header').forEach(e=>{if(e.offsetParent){const o=+getComputedStyle(e).opacity;if(o<window.__min)window.__min=o}});if(window.__r)requestAnimationFrame(f)};f();return 1");
  await s.js("document.getElementById('themeBtn').click();return 1"); await s.sleep(1800);
  const th=(await s.js("window.__r=false;return {m:window.__min,t:document.documentElement.dataset.theme}")).value; ok("смена темы: блоки не мерцают",th.m>=0.99&&th.t==="dark",JSON.stringify(th));
  await s.shot(OUT+"/safari-1440-dark.png");
  await s.js("document.getElementById('themeBtn').click();return 1"); await s.sleep(1500); guard();
  // простой режим
  await s.js("document.getElementById('calmBtn').click();return 1"); await s.sleep(1500);
  const cm=(await s.js("return document.documentElement.dataset.mode")).value; ok("простой режим включается",cm==="calm",cm); await s.shot(OUT+"/safari-1440-calm.png");
  await s.js("document.getElementById('calmBtn').click();return 1"); await s.sleep(1500);
  // открытка
  await s.js("document.querySelector('[data-tab=\"orders\"]').click();return 1"); await s.sleep(500);
  await s.js("document.querySelector('.orow .oname').click();return 1"); await s.sleep(500);
  await s.js("document.getElementById('omCard').click();return 1"); await s.sleep(2000);
  const cd=(await s.js("const c=document.getElementById('cardCanvas');return {w:c.width,h:c.height,px:c.getContext('2d').getImageData(620,300,1,1).data.join(',')}")).value; ok("открытка рисуется (1240×1754)",cd.w===1240&&cd.h===1754,JSON.stringify(cd));
  await s.shot(OUT+"/safari-card.png"); guard();
  // градиентная тема: иконки с SVG-фильтром
  await s.js("document.querySelector('[data-close]').click();return 1"); await s.sleep(400);
  await s.js("document.querySelector('.schemes .sw[data-sc=\"sunset\"]').click();return 1"); await s.sleep(1500);
  const gf=(await s.js("return getComputedStyle(document.querySelector('.tab .t3d')).filter")).value; ok("градиентная тема: фильтр на иконках",/url/.test(gf),gf); await s.shot(OUT+"/safari-1440-sunset.png");
  await s.js("document.querySelector('.schemes .sw[data-sc=\"terracotta\"]').click();return 1"); await s.sleep(800);
  // 390 в iframe
  await s.goto(`http://localhost:${PORT}/frame.html`); await s.sleep(3000);
  const mob=(await s.js("const d=document.getElementById('f').contentDocument;const w=d.documentElement;return {sw:w.scrollWidth,cw:w.clientWidth,tabs:d.querySelector('.tabs').scrollWidth>d.querySelector('.tabs').clientWidth,theme:!!d.getElementById('themeBtn')}")).value; ok("390: без горизонтального скролла страницы, вкладки прокручиваются",mob.sw<=mob.cw+1&&mob.tabs,JSON.stringify(mob));
  await s.shot(OUT+"/safari-390.png");
}catch(e){console.log("ОБРЫВ:",String(e).slice(0,160));}
finally{ if(s)await s.close(); srv.close(); fs.writeFileSync(OUT+"/safari-result.txt",res.map(r=>r.join(" ")).join("\n")); console.log("замок снят"); }
