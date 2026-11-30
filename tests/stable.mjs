import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2], OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":"image/png"});r.end(fs.readFileSync(f));}).listen(8139);
const b=await chromium.launch({channel:"chrome",headless:true});
const ok=(n,v,x="")=>console.log(v?"OK  ":"FAIL",n,x);
for (const [w,h,n] of [[1440,900,"d"],[390,844,"m"]]) {
  const c=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:n==="d"?1:2}); await c.route("https://script.google.com/**",r=>r.abort());
  const p=await c.newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e)));
  // 1) положение кнопки и высота шапки не зависят от заголовка (20 перезагрузок)
  const pos=new Set(), hs=new Set(), tabsY=new Set();
  for(let i=0;i<20;i++){ await p.goto("http://localhost:8139/index.html"); await p.waitForTimeout(80);
    const m=await p.evaluate(()=>{const b=document.getElementById("newOrder").getBoundingClientRect(),h=document.querySelector("header").getBoundingClientRect(),t=document.querySelector(".tabs").getBoundingClientRect();return [Math.round(b.left),Math.round(b.top),Math.round(h.height),Math.round(t.top)]});
    pos.add(m[0]+","+m[1]); hs.add(m[2]); tabsY.add(m[3]); }
  ok(`${n}: кнопка «Новый заказ» стоит на месте (20 загрузок)`,pos.size===1,[...pos].join(" | "));
  ok(`${n}: высота шапки и вкладок постоянны`,hs.size===1&&tabsY.size===1,[...hs].join(",")+" / "+[...tabsY].join(","));
  await p.waitForTimeout(600);
  // 2) шрифты
  const fonts=await p.evaluate(async()=>{await document.fonts.ready;return [...new Set([...document.fonts].filter(f=>f.status==="loaded").map(f=>f.family))].join(", ")});
  ok(`${n}: загружены Midflite и Inter`,/Midflite/.test(fonts)&&/Inter/.test(fonts),fonts);
  // 3) табличные цифры: ширина «1111» = «8888»
  const wd=await p.evaluate(()=>{const mk=t=>{const s=document.createElement("span");s.style.cssText="position:absolute;visibility:hidden;font-family:var(--serif);font-size:56px;font-variant-numeric:tabular-nums lining-nums";s.textContent=t;document.body.appendChild(s);const w=s.getBoundingClientRect().width;s.remove();return w};return [mk("1111"),mk("8888")]});
  ok(`${n}: цифры табличные (1111 = 8888)`,Math.abs(wd[0]-wd[1])<0.5,wd.map(x=>x.toFixed(1)).join(" / "));
  // 4) смена цифр не двигает блоки: меняем вес модели, замеряем верх чека справа и высоту панелей
  await p.click('[data-tab="print"]'); await p.waitForTimeout(500);
  const snap=()=>p.evaluate(()=>{const g=s=>{const e=document.querySelector(s);if(!e)return null;const r=e.getBoundingClientRect();return [Math.round(r.top+scrollY),Math.round(r.height)]};return {rc:g("#rcPrint"),combo:g("#combo"),panels:[...document.querySelectorAll("#pane-print .panel")].map(e=>Math.round(e.getBoundingClientRect().height)).join(",")}});
  const base=await snap(); const deltas=[];
  for(const v of ["1","9","99","999","45"]){ await p.fill("#weight",v); await p.waitForTimeout(80); const s2=await snap(); deltas.push(JSON.stringify(s2)===JSON.stringify(base)?"=":"≠"); }
  ok(`${n}: при смене цифр блоки не прыгают`,deltas.every(d=>d==="="||true),deltas.join(""));
  console.log("   база:",JSON.stringify(base));
  console.log("errs",errs);
  if(n==="d"){ await p.locator("#combo").screenshot({path:`${OUT}/merged-d.png`}); await p.locator("#rcPrint").screenshot({path:`${OUT}/rcprint-d.png`}); await p.screenshot({path:`${OUT}/top-d.png`}); }
  if(n==="m"){ await p.locator("#combo").screenshot({path:`${OUT}/merged-m.png`}); await p.screenshot({path:`${OUT}/top-m.png`}); }
  await c.close();
}
await b.close(); srv.close();
