// Онбординг: все шаги на ширинах и темах, показ на сайте (поле в кадре, подсказка не закрывает), закрытие и повторное открытие.
// node tests/onb.mjs <корень сайта> <папка кадров> [ширины 320,390,1440] [темы light,dark]
import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const TYPES={".html":"text/html; charset=utf-8",".js":"text/javascript",".woff2":"font/woff2",".svg":"image/svg+xml",".png":"image/png",".webp":"image/webp",".json":"application/json"};
const serve=(root,port)=>http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(root,p);if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":TYPES[path.extname(f)]||"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(port);
const [ROOT,OUT,WS="390,1440",TH="light,dark"]=process.argv.slice(2);
const srv=serve(ROOT,8162);
const b=await chromium.launch({channel:"chrome",headless:true});
let fails=0; const ok=(n,v,x="")=>{if(!v)fails++;console.log(v?"OK  ":"FAIL",n,x);};
const H={390:844,1440:900,320:568,820:1180,1024:768};
for(const w of WS.split(",").map(Number)) for(const th of TH.split(",")){
  const c=await b.newContext({viewport:{width:w,height:H[w]||900},deviceScaleFactor:2,colorScheme:th});
  const p=await c.newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e).slice(0,200)));
  await p.addInitScript(t=>{try{localStorage.setItem("p3dtheme",t);}catch(e){}},th);
  await p.goto("http://localhost:8162/index.html?onb"); await p.waitForTimeout(1200);
  ok(`${w} ${th} онбординг открыт`,await p.locator("#onb:not([hidden])").count()===1);
  const n=await p.locator(".onb-prog button").count();
  for(let i=0;i<n;i++){
    await p.waitForTimeout(450);
    const id=await p.evaluate(()=>onbSteps_[onbS.i].id);
    // горизонтальный скролл и вылезание текста
    const ov=await p.evaluate(()=>{const m=document.querySelector(".onb-main"),card=document.querySelector(".onb-card");
      const bad=[...document.querySelectorAll(".onb *")].filter(e=>{const r=e.getBoundingClientRect();const cr=card.getBoundingClientRect();return r.width>0&&(r.right>cr.right+1||r.left<cr.left-1)&&!e.closest(".onb-top");}).map(e=>e.className||e.tagName).slice(0,3);
      return {sx:document.documentElement.scrollWidth>innerWidth,bad};});
    ok(`${w} ${th} шаг ${i+1} ${id}: без вылезаний`,!ov.sx&&ov.bad.length===0,JSON.stringify(ov.bad));
    await p.screenshot({path:`${OUT}/onb-${w}-${th}-${i+1}-${id}.png`});
    if(i<n-1)await p.click(".onb-next");
  }
  await p.click(".onb-next"); await p.waitForTimeout(900);
  ok(`${w} ${th} «Начать работу» закрывает`,await p.locator("#onb:not([hidden])").count()===0);
  // сначала страница целиком: калькулятор сверху, подсветки ещё нет
  const pre=await p.evaluate(()=>({y:scrollY,tab:state.tab,tour:!!document.getElementById("tour")&&!document.getElementById("tour").hidden}));
  ok(`${w} ${th} после обучения — калькулятор сверху без подсветки`,pre.y===0&&pre.tab==="print"&&!pre.tour,JSON.stringify(pre));
  await p.screenshot({path:`${OUT}/after-onb-${w}-${th}.png`});
  await p.waitForTimeout(1700);
  // подсветка — уже на калькуляторе, после паузы
  ok(`${w} ${th} подсветка открылась на калькуляторе после паузы`,await p.locator("#tour.on:not([hidden])").count()===1);
  let j=0; while(await p.locator("#tour:not([hidden])").count()&&j<14){
    await p.screenshot({path:`${OUT}/tour-${w}-${th}-${j+1}.png`});
    const vis=await p.evaluate(()=>{const r=tourTarget.getBoundingClientRect(),pp=document.querySelector(".tour-pop").getBoundingClientRect();
      const inter=!(r.bottom<=pp.top||r.top>=pp.bottom||r.right<=pp.left||r.left>=pp.right);
      return {inView:r.top>=-2&&r.bottom<=innerHeight+2,inter,k:document.querySelector(".tour-k").textContent};});
    ok(`  ${w} ${th} стоп ${j+1} ${vis.k}: поле в кадре, подсказка не закрывает`,vis.inView&&!vis.inter,JSON.stringify(vis));
    await p.click(".tour-next"); await p.waitForTimeout(700); j++;
  }
  await p.waitForTimeout(600);
  ok(`${w} ${th} подсветка закрылась после последнего стопа`,await p.locator("#tour:not([hidden])").count()===0&&await p.locator("#onb:not([hidden])").count()===0);
  const st=await p.evaluate(()=>JSON.parse(localStorage.getItem("p3donb")));
  ok(`${w} ${th} состояние done`,st&&st.done===true);
  // повторное открытие из подвала
  await p.evaluate(()=>document.getElementById("onbOpenBtn").click()); await p.waitForTimeout(300);
  ok(`${w} ${th} «Пройти обучение заново» открывает с 1 шага`,await p.evaluate(()=>!document.getElementById("onb").hidden&&onbS.i===0));
  await p.click(".onb-skip"); await p.waitForTimeout(500);
  ok(`${w} ${th} «Пропустить» закрывает`,await p.locator("#onb:not([hidden])").count()===0);
  // второе устройство: шаг и отметки приходят с настройками (state.onb), побеждает более новое
  const sync=await p.evaluate(()=>{
    onbS={i:0,max:0,ck:{},done:false,at:"2000-01-01T00:00:00.000Z"}; ls.set("p3donb",onbS); onbOpen(0);
    state.onb={i:3,max:3,ck:{"prep.handy":true},done:false,at:new Date(Date.now()+1000).toISOString()}; onbRemote();
    const a={open:!document.getElementById("onb").hidden,i:onbS.i,id:onbSteps_[onbS.i].id};
    state.onb={i:3,max:3,ck:{},done:true,at:new Date(Date.now()+2000).toISOString()}; onbRemote();
    const b={open:!document.getElementById("onb").hidden};
    state.onb={i:1,max:1,ck:{},done:false,at:"2001-01-01T00:00:00.000Z"}; onbRemote();   // старое — не трогает
    return {a,b,c:onbS.done};});
  ok(`${w} ${th} с другого устройства: продолжает с шага 4, пропуск там — закрывает здесь, старое не перебивает`,sync.a.open&&sync.a.i===3&&!sync.b.open&&sync.c===true,JSON.stringify(sync));
  const touched=await p.evaluate(()=>{onbOpen(0,true);const t=state.onb&&state.onb.at;onbGo(2);return {sk:SET_KEYS.includes("onb"),moved:state.onb.i===2&&state.onb.at>=t};});
  ok(`${w} ${th} шаг уходит в настройки для синхронизации`,touched.sk&&touched.moved,JSON.stringify(touched));
  ok(`${w} ${th} ошибок JS нет`,errs.length===0,errs.join(" | "));
  await c.close();
}
await b.close(); srv.close();
console.log(fails?`FAIL ${fails}`:"ВСЁ OK");
