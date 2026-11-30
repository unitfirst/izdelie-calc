import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2], OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":"image/png"});r.end(fs.readFileSync(f));}).listen(8142);
const b=await chromium.launch({channel:"chrome",headless:true});
const c=await b.newContext({viewport:{width:1440,height:900}}); await c.route("https://script.google.com/**",r=>r.abort());
const p=await c.newPage(); await p.goto("http://localhost:8142/index.html"); await p.waitForTimeout(800);
const sels=[".newbtn",".pchip",".tab",".chip",".q",".st button",".savebtn","#ordSave","#dkSave",".reset","#syncLine"];
let bad=0;
for(const sel of sels){
  const els=await p.$$(sel);
  for(const el of els.slice(0,3)){
    if(!(await el.isVisible()))continue;
    const before=await el.evaluate(e=>getComputedStyle(e).borderRadius);
    await el.focus(); await p.keyboard.press("Shift+Tab"); await p.keyboard.press("Tab");   // клавиатурный фокус
    const after=await el.evaluate(e=>({r:getComputedStyle(e).borderRadius,f:e.matches(":focus-visible")}));
    if(after.r!==before){bad++;console.log("FAIL",sel,"радиус",before,"→",after.r);}
  }
}
console.log(bad?"FAIL: есть изменения формы при фокусе":"OK   форма (border-radius) не меняется при фокусе у всех кнопок, чипов и вкладок");
await p.focus(".pchip:nth-child(3)"); await p.keyboard.press("Shift+Tab"); await p.keyboard.press("Tab");
await p.locator("#partChips").screenshot({path:`${OUT}/focus-chip.png`});
await b.close(); srv.close();
