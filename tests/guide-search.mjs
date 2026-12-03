// «Полезное»: раздел «Слайсер» и поиск по всему разделу. Результаты, переход к найденному, термины, ссылки между разделами, ширины и темы.
// node tests/guide-search.mjs <корень сайта> <папка кадров> [ширины 320,390,1440] [темы light,dark]
import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const TYPES={".html":"text/html; charset=utf-8",".js":"text/javascript",".woff2":"font/woff2",".svg":"image/svg+xml",".png":"image/png",".webp":"image/webp",".json":"application/json"};
const [ROOT,OUT,WS="320,390,1440",TH="light,dark"]=process.argv.slice(2);
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":TYPES[path.extname(f)]||"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8174);
const b=await chromium.launch({channel:"chrome",headless:true});
let fails=0; const ok=(n,v,x="")=>{if(!v)fails++;console.log(v?"OK  ":"FAIL",n,x);};
const H={390:844,1440:900,320:568};
for(const w of WS.split(",").map(Number)) for(const th of TH.split(",")){
  const c=await b.newContext({viewport:{width:w,height:H[w]||900},deviceScaleFactor:2,colorScheme:th});
  const p=await c.newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e).slice(0,200)));
  await p.addInitScript(t=>{try{localStorage.setItem("p3dtheme",JSON.stringify(t));localStorage.setItem("p3dintro","1");localStorage.setItem("p3donb",JSON.stringify({i:0,max:0,ck:{},done:true,at:""}));}catch(e){}},th);
  await p.goto("http://localhost:8174/index.html"); await p.waitForTimeout(900);
  await p.evaluate(()=>setTab("guide")); await p.waitForTimeout(300);
  const T=`${w} ${th}`;
  // раздел «Слайсер»
  await p.click('#guideSeg [data-seg="sli"]'); await p.waitForTimeout(300);
  const sli=await p.evaluate(()=>{const s=document.querySelector('.gseg[data-seg="sli"]');return {vis:!s.hidden,steps:s.querySelectorAll("ol.gl>li").length,rows:s.querySelectorAll("table.wide tbody tr").length,sx:document.documentElement.scrollWidth>innerWidth};});
  ok(`${T}: «Слайсер» открыт, 8 шагов, 15 параметров`,sli.vis&&sli.steps===8&&sli.rows===15,JSON.stringify(sli));
  ok(`${T}: «Слайсер» без горизонтального скролла страницы`,!sli.sx);
  await p.screenshot({path:`${OUT}/sli-${w}-${th}.png`,fullPage:false});
  await p.locator('.gseg[data-seg="sli"] table.wide').scrollIntoViewIfNeeded(); await p.waitForTimeout(200);
  await p.screenshot({path:`${OUT}/sli-params-${w}-${th}.png`});
  // ссылка на «Вес и заполнение»
  await p.click('.gseg[data-seg="sli"] [data-goseg="wt"]'); await p.waitForTimeout(400);
  ok(`${T}: ссылка ведёт в «Вес и заполнение»`,await p.evaluate(()=>!document.querySelector('.gseg[data-seg="wt"]').hidden&&document.querySelector('#guideSeg [data-seg="wt"]').classList.contains("on")));
  // поиск
  await p.evaluate(()=>scrollTo(0,0));
  await p.fill("#gsQ","кайма"); await p.waitForTimeout(350);
  const r1=await p.evaluate(()=>({n:document.querySelectorAll("#gsRes .gsr").length,segsHidden:getComputedStyle(document.getElementById("guideSeg")).display==="none",anySli:[...document.querySelectorAll("#gsRes .gsw")].some(x=>x.textContent.includes("Слайсер")),marks:document.querySelectorAll("#gsRes mark").length,sx:document.documentElement.scrollWidth>innerWidth}));
  ok(`${T}: «кайма» находит, в т.ч. в «Слайсере», подсвечено`,r1.n>=3&&r1.anySli&&r1.marks>0&&r1.segsHidden,JSON.stringify(r1));
  ok(`${T}: результаты без горизонтального скролла`,!r1.sx);
  await p.screenshot({path:`${OUT}/search-${w}-${th}.png`});
  // форма слова: «каймы», «ёмкость/емкость», два слова
  for(const [q,min] of [["каймы",3],["сушка PETG",1],["поддержки",3],["крючок",2]]){
    await p.fill("#gsQ",q); await p.waitForTimeout(250);
    const n=await p.locator("#gsRes .gsr").count(); ok(`${T}: «${q}» находит (${n})`,n>=min);
  }
  // переход к найденному
  await p.fill("#gsQ","разглаживание"); await p.waitForTimeout(250);
  await p.locator("#gsRes .gsr").first().click(); await p.waitForTimeout(1700);   // плавная прокрутка на телефоне до ~1,5 с
  const g=await p.evaluate(()=>{const h=document.querySelector(".gs-hit");const r=h&&h.getBoundingClientRect();return {q:document.getElementById("gsQ").value,res:document.getElementById("gsRes").hidden,seg:[...document.querySelectorAll("#pane-guide .gseg")].find(s=>!s.hidden)?.dataset.seg,hit:!!h,inView:!!r&&r.top>=0&&r.bottom<=innerHeight};});
  ok(`${T}: клик по результату открывает раздел и показывает строку`,g.q===""&&g.res&&g.hit&&g.inView,JSON.stringify(g));
  // термин
  await p.fill("#gsQ","посадка"); await p.waitForTimeout(250);
  const tb=p.locator("#gsRes .gsr",{hasText:"Термины"}).first();
  if(await tb.count()){await tb.click();await p.waitForTimeout(700);ok(`${T}: термин открывается во вкладке «Термины»`,await p.evaluate(()=>!document.querySelector('.gseg[data-seg="terms"]').hidden));}
  else ok(`${T}: термин находится`,false);
  // пусто и Esc
  await p.fill("#gsQ","ззззз"); await p.waitForTimeout(250);
  ok(`${T}: пустой результат с подсказкой`,await p.evaluate(()=>document.querySelector("#gsRes .gnote")?.textContent.includes("Ничего")));
  await p.focus("#gsQ"); await p.keyboard.press("Escape"); await p.waitForTimeout(150);
  ok(`${T}: Esc возвращает разделы`,await p.evaluate(()=>document.getElementById("gsRes").hidden&&getComputedStyle(document.getElementById("guideSeg")).display!=="none"));
  // «Проблемы»: дефекты по виду и сообщества
  await p.click('#guideSeg [data-seg="prob"]'); await p.waitForTimeout(300);
  const pr=await p.evaluate(()=>{const s=document.querySelector('.gseg[data-seg="prob"]');const t=[...s.querySelectorAll("h3")].find(h=>h.textContent==="Дефекты по виду")?.nextElementSibling?.nextElementSibling;
    const ext=[...s.querySelectorAll('a[href^="http"]')];
    return {rows:t?t.querySelectorAll("tbody tr").length:0,wiki:t?t.querySelectorAll('a[href^="https://wiki.bambulab.com/ru/"]').length:0,chips:s.querySelectorAll(".glinks .chip").length,blank:ext.every(a=>a.target==="_blank"&&a.rel.includes("noopener")),sx:document.documentElement.scrollWidth>innerWidth};});
  ok(`${T}: «Дефекты по виду» 14 строк со ссылками на вики, 10 сообществ`,pr.rows===14&&pr.wiki===14&&pr.chips===10&&pr.blank,JSON.stringify(pr));
  ok(`${T}: «Проблемы» без горизонтального скролла`,!pr.sx);
  await p.locator(".glinks").scrollIntoViewIfNeeded(); await p.waitForTimeout(200); await p.screenshot({path:`${OUT}/prob-links-${w}-${th}.png`});
  await p.evaluate(()=>scrollTo(0,0));
  await p.fill("#gsQ","вертикальная линия"); await p.waitForTimeout(250);
  ok(`${T}: поиск находит дефект «вертикальная линия»`,await p.evaluate(()=>[...document.querySelectorAll("#gsRes .gsr")].some(b=>b.textContent.includes("Дефекты по виду"))));
  await p.fill("#gsQ","спагетти ИИ остановит"); await p.waitForTimeout(250);
  ok(`${T}: старого «P1S остановит сам» нет`,await p.evaluate(()=>!document.body.innerHTML.includes("У Bambu P1S есть камера и ИИ")));
  await p.focus("#gsQ"); await p.keyboard.press("Escape");
  ok(`${T}: ошибок JS нет`,errs.length===0,errs.join(" | "));
  await c.close();
}
// обучение: подписи кнопок Bambu Studio
{
  const c=await b.newContext({viewport:{width:1440,height:900}}); const p=await c.newPage();
  await p.goto("http://localhost:8174/index.html"); await p.waitForTimeout(500);
  const t=await p.evaluate(()=>JSON.stringify(onbSteps()));
  ok("обучение: «Нарезать пластину» вместо «Slice»",t.includes("Нарезать пластину")&&!t.includes("Slice"));
  await c.close();
}
await b.close(); srv.close();
console.log(fails?`FAIL ${fails}`:"ВСЁ OK");
