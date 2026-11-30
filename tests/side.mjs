import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2],OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8160);
const b=await chromium.launch({channel:"chrome",headless:true});
let bad=0;
for(const [w,h] of [[1440,700],[1440,900],[1100,760]]){
 const p=await (await b.newContext({viewport:{width:w,height:h}})).newPage();
 await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
 await p.goto("http://localhost:8161/index.html".replace("8161","8160")); await p.waitForTimeout(1500);
 for(const tab of ["print","knit","ship"]){await p.click(`[data-tab="${tab}"]`);await p.waitForTimeout(500);
  for(const y of [0,400,900,1600]){await p.evaluate(v=>window.scrollTo(0,v),y);await p.waitForTimeout(150);
   const r=await p.evaluate(()=>{const e=document.querySelector(".side");if(!e||!e.offsetParent)return null;const b=e.getBoundingClientRect();return {top:Math.round(b.top),bottom:Math.round(b.bottom),vh:innerHeight,scroll:e.scrollHeight>e.clientHeight+2}});
   if(r&&r.top<=118&&(r.bottom>r.vh-90||r.top<0)){bad++;console.log("ВНЕ КАДРА",w,h,tab,y,JSON.stringify(r));}}
  const sc=await p.evaluate(()=>{const e=document.querySelector(".side");return e&&e.offsetParent?{h:e.clientHeight,sh:e.scrollHeight}:null});console.log(w+"x"+h,tab,"колонка:",JSON.stringify(sc));}
 await p.close();
}
console.log(bad?"FAIL":"OK"); await b.close(); srv.close();
