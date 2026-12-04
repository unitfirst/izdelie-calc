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
  const sli=await p.evaluate(()=>{const S=[...document.querySelectorAll('.gseg[data-seg="sli"]')],q=sel=>S.flatMap(x=>[...x.querySelectorAll(sel)]);return {vis:!S[0].hidden,panels:S.length,first:q("ol.gl")[0].children.length,steps:q("ol.gl")[1].children.length,shots:q(".gshot img").length,rows:q("table.wide tbody tr").length,sx:document.documentElement.scrollWidth>innerWidth};});
  ok(`${T}: «Слайсер» открыт: первый запуск 8 шагов, путь 8 шагов, 11 кадров, 15 параметров`,sli.vis&&sli.first===8&&sli.steps===8&&sli.shots===11&&sli.rows===15,JSON.stringify(sli));
  ok(`${T}: «Слайсер» без горизонтального скролла страницы`,!sli.sx);
  await p.screenshot({path:`${OUT}/sli-${w}-${th}.png`,fullPage:false});
  await p.locator('.gseg[data-seg="sli"] table.wide').first().scrollIntoViewIfNeeded(); await p.waitForTimeout(200);
  await p.screenshot({path:`${OUT}/sli-params-${w}-${th}.png`});
  // ссылка на «Вес и заполнение»
  await p.locator('.gseg[data-seg="sli"] [data-goseg="wt"]').first().click(); await p.waitForTimeout(400);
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
  const pr=await p.evaluate(()=>{const S=[...document.querySelectorAll('.gseg[data-seg="prob"]')],q=sel=>S.flatMap(x=>[...x.querySelectorAll(sel)]);const d=S.find(x=>x.querySelector("h2").textContent.includes("Дефекты по виду"));const t=d&&d.querySelector("table");
    const ext=q('a[href^="http"]');
    return {rows:t?t.querySelectorAll("tbody tr").length:0,wiki:t?t.querySelectorAll('a[href^="https://wiki.bambulab.com/ru/"]').length:0,chips:q(".glinks .chip").length,blank:ext.every(a=>a.target==="_blank"&&a.rel.includes("noopener")),sx:document.documentElement.scrollWidth>innerWidth};});
  ok(`${T}: «Дефекты по виду» 14 строк со ссылками на вики, 10 сообществ`,pr.rows===14&&pr.wiki===14&&pr.chips===10&&pr.blank,JSON.stringify(pr));
  ok(`${T}: «Проблемы» без горизонтального скролла`,!pr.sx);
  await p.locator('.gseg[data-seg="prob"] .glinks').first().scrollIntoViewIfNeeded(); await p.waitForTimeout(200); await p.screenshot({path:`${OUT}/prob-links-${w}-${th}.png`});
  await p.evaluate(()=>scrollTo(0,0));
  await p.fill("#gsQ","вертикальная линия"); await p.waitForTimeout(250);
  ok(`${T}: поиск находит дефект «вертикальная линия»`,await p.evaluate(()=>[...document.querySelectorAll("#gsRes .gsr")].some(b=>b.textContent.includes("Дефекты по виду"))));
  await p.fill("#gsQ","спагетти ИИ остановит"); await p.waitForTimeout(250);
  ok(`${T}: старого «P1S остановит сам» нет`,await p.evaluate(()=>!document.body.innerHTML.includes("У Bambu P1S есть камера и ИИ")));
  await p.focus("#gsQ"); await p.keyboard.press("Escape");
  ok(`${T}: ошибок JS нет`,errs.length===0,errs.join(" | "));
  await c.close();
}
// «Оборудование»: отметки сохраняются, идут в синхронизацию, переживают открытие заказа; идея 1001 с 3D-значком
{
  const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:2}); const p=await c.newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e).slice(0,200)));
  await p.addInitScript(()=>{if(!sessionStorage.getItem("seeded")){localStorage.clear();localStorage.setItem("p3dintro","1");localStorage.setItem("p3donb",JSON.stringify({i:0,max:0,ck:{},done:true,at:""}));sessionStorage.setItem("seeded","1");}});
  await p.goto("http://localhost:8174/index.html"); await p.waitForTimeout(800);
  await p.evaluate(()=>{setTab("guide");setGuideSeg("gear",false);}); await p.waitForTimeout(300);
  const g0=await p.evaluate(()=>({n:document.querySelectorAll('.gseg[data-seg="gear"] input[data-g]').length,tot:document.getElementById("gearTotal").textContent,small:[...document.querySelectorAll(".gitem")].filter(e=>e.getBoundingClientRect().height<44).length,sx:document.documentElement.scrollWidth>innerWidth}));
  ok("оборудование: 51 пункт, «Есть 0 из 51», строки ≥44 px, без скролла вбок",g0.n===51&&g0.tot==="Есть 0 из 51."&&g0.small===0&&!g0.sx,JSON.stringify(g0));
  await p.click('.gitem:has(input[data-g="dryer"])'); await p.click('.gitem:has(input[data-g="scales"])'); await p.waitForTimeout(200);
  const g1=await p.evaluate(()=>({tot:document.getElementById("gearTotal").textContent,grp:document.querySelector('.gcount[data-gc="start"]').textContent,st:!!(state.gear&&state.gear.ck.dryer&&state.gear.ck.scales&&state.gear.at),pick:"gear" in setPick()}));
  ok("оборудование: отметки считаются и попадают в настройки для синхронизации",g1.tot==="Есть 2 из 51."&&g1.grp==="· 2 из 6"&&g1.st&&g1.pick,JSON.stringify(g1));
  await p.screenshot({path:`${OUT}/gear-390.png`});
  await p.reload(); await p.waitForTimeout(800); await p.evaluate(()=>{setTab("guide");setGuideSeg("gear",false);});
  ok("оборудование: отметки на месте после перезагрузки",await p.evaluate(()=>document.querySelector('input[data-g="dryer"]').checked&&document.getElementById("gearTotal").textContent==="Есть 2 из 51."));
  // окупаемость: цена → строка «Оборудование» в печати → оплаченные заказы гасят покупку → «Окупилось»
  ok("окупаемость: без цены подсказка, срок по умолчанию 30",await p.evaluate(()=>{const g=document.querySelector('.gcell[data-id="dryer"] .gpay');return !g.hidden&&/Впиши цену/.test(g.textContent)&&document.getElementById("gearN").value==="30"&&document.querySelector('.gcell[data-id="caliper"] .gpay').hidden;}));
  await p.fill('input[data-gp="dryer"]',"3000"); await p.waitForTimeout(200);
  const pay1=await p.evaluate(()=>({st:document.querySelector('.gcell[data-id="dryer"] .gst').textContent,hint:document.getElementById("gearHint").textContent,sync:state.gear.pr&&state.gear.pr.dryer,row:[...document.querySelectorAll("#rows .row")].some(r=>/Оборудование/.test(r.textContent)),dry:document.querySelector('input[data-g="dryer"]').checked}));
  ok("окупаемость: цена 3000 → 100 ₽ в каждую печать, строка «Оборудование», в синхронизации",/0 из 3\s000/.test(pay1.st)&&/100\s₽/.test(pay1.hint)&&pay1.sync===3000&&pay1.row&&pay1.dry,JSON.stringify(pay1));
  // «Печать»: переключатель включён по умолчанию, доля видна, наценка на долю не начисляется
  await p.evaluate(()=>setTab("print")); await p.waitForTimeout(200);
  const pp=await p.evaluate(()=>{const num=id=>parseFloat($(id).textContent.replace(/\s/g,"").replace(",","."));const a={on:$("gearOn").checked,vis:!$("gearFields").hidden,v:$("gearShareV").textContent,sale:num("sale"),mk:state.markup};
    $("gearOn").click();const b={sale:num("sale"),vis:!$("gearFields").hidden,row:[...document.querySelectorAll("#rows .row")].some(r=>/Оборудование/.test(r.textContent))};$("gearOn").click();return {a,b,back:num("sale")};});
  ok("окупаемость в «Печати»: включена по умолчанию, 100 ₽, выключение убирает ровно долю без наценки",pp.a.on&&pp.a.vis&&pp.a.v==="100"&&pp.a.mk>0&&Math.abs(pp.a.sale-pp.b.sale-100)<=10&&!pp.b.vis&&!pp.b.row&&pp.back===pp.a.sale,JSON.stringify(pp));
  await p.evaluate(()=>$("gearOn").closest("section").scrollIntoView({block:"end"})); await p.waitForTimeout(150);
  await p.screenshot({path:`${OUT}/gear-print-390.png`});
  await p.evaluate(()=>{setTab("print");$("ordName").value="Тест окупаемости";$("ordName").dispatchEvent(new Event("input",{bubbles:true}));$("ordSave").click();});
  await p.waitForTimeout(300);
  const o1=await p.evaluate(()=>{const o=orders[orders.length-1];return {gear:o.gear,name:o.name};});
  ok("окупаемость: заказ хранит долю на оборудование",o1.gear===100,JSON.stringify(o1));
  // повторное сохранение того же заказа не меняет его вклад, даже если доля уже другая
  const o2=await p.evaluate(()=>{const id=orders[orders.length-1].id;state.curOrderId=id;const keep=gearS.n;gearS.n=10;calc();$("ordSave").click();const g=orders.find(x=>x.id===id).gear;gearS.n=keep;gearSave();calc();return g;});
  ok("окупаемость: повторное сохранение заказа не пересчитывает вклад",o2===100,String(o2));
  await p.evaluate(()=>{orders[orders.length-1].status="Оплачен";setTab("guide");setGuideSeg("gear",false);calc();}); await p.waitForTimeout(200);
  ok("окупаемость: оплаченный заказ засчитан: 100 из 3 000",await p.evaluate(()=>/100 из 3\s000/.test(document.querySelector('.gcell[data-id="dryer"] .gst').textContent)));
  await p.evaluate(()=>{orders.push({id:"t-pay",date:new Date().toISOString(),name:"t",status:"Оплачен",gear:2900});calc();}); await p.waitForTimeout(200);
  const pay2=await p.evaluate(()=>({st:document.querySelector('.gcell[data-id="dryer"] .gst').textContent,btn:document.querySelector('.gcell[data-id="dryer"] .gok').hidden,row:[...document.querySelectorAll("#rows .row")].some(r=>/Оборудование/.test(r.textContent)),hint:document.getElementById("gearHint").textContent}));
  ok("окупаемость: статус «Окупилось» зелёный",await p.evaluate(()=>getComputedStyle(document.querySelector('.gcell[data-id="dryer"] .gbadge')).backgroundColor==="rgb(58, 125, 107)"));
  ok("окупаемость: покрыто → «Окупилось», строка из ценника пропадает",/Окупилось/.test(pay2.st)&&pay2.btn&&!pay2.row&&/Все покупки окупились/.test(pay2.hint),JSON.stringify(pay2));
  await p.fill('input[data-gp="scales"]',"800"); await p.waitForTimeout(150);
  await p.click('.gcell[data-id="scales"] .gok'); await p.waitForTimeout(150);
  const pay3=await p.evaluate(()=>({st:document.querySelector('.gcell[data-id="scales"] .gst').textContent,b:document.querySelector('.gcell[data-id="scales"] .gok').textContent,man:!!state.gear.ok.scales,ck:document.querySelector('input[data-g="scales"]').checked}));
  ok("окупаемость: «Уже окупилось» вручную, можно вернуть, отметка «есть» не слетает",/Окупилось/.test(pay3.st)&&/отмечено вручную/.test(pay3.st)&&pay3.b==="Вернуть в окупаемость"&&pay3.man&&pay3.ck,JSON.stringify(pay3));
  await p.evaluate(()=>document.querySelector('.gcell[data-id="dryer"]').scrollIntoView({block:"center"})); await p.waitForTimeout(150);
  await p.screenshot({path:`${OUT}/gear-pay-390.png`});
  const gsx=await p.evaluate(()=>({sx:document.documentElement.scrollWidth>innerWidth,inp:Math.round(document.querySelector('input[data-gp="dryer"]').getBoundingClientRect().height)}));
  ok("окупаемость: без скролла вбок, поле цены ≥ 34 px",!gsx.sx&&gsx.inp>=34,JSON.stringify(gsx));
  await p.evaluate(()=>{orders=orders.filter(o=>o.id!=="t-pay"&&o.name!=="Тест окупаемости");saveOrders();});
  // пришло с другого устройства: новее — применяется
  await p.evaluate(()=>{state.gear={ck:{ams:1},at:new Date(Date.now()+60000).toISOString()};gearRemote();});
  ok("оборудование: более новые отметки с другого устройства применяются",await p.evaluate(()=>document.querySelector('input[data-g="ams"]').checked&&!document.querySelector('input[data-g="dryer"]').checked));
  // идея 1001
  const idea=await p.evaluate(()=>{const s=document.createElement("script");s.src="ideas.js?v=9";document.head.appendChild(s);return new Promise(r=>s.onload=()=>{const i=window.IDEAS[1000];r({n:window.IDEAS.length,slug:i[4],t:i[2]});});});
  const img=await p.evaluate(()=>new Promise(r=>{const im=new Image();im.onload=()=>r(im.naturalWidth);im.onerror=()=>r(0);im.src="icons/idea3d/idea-1001.webp";}));
  ok("идея 1001: маска сёгуна с 3D-значком",idea.n===1001&&idea.slug==="idea-1001"&&idea.t.includes("сёгуна")&&img>0,JSON.stringify({...idea,img}));
  ok("оборудование: ошибок JS нет",errs.length===0,errs.join(" | "));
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
