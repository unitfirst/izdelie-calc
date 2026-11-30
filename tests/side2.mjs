import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8172);
const b=await chromium.launch({channel:"chrome",headless:true});
let bad=0;
for(const [w,h] of [[1440,700],[1440,900],[1100,760]]){
 const p=await (await b.newContext({viewport:{width:w,height:h}})).newPage();
 await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
 await p.goto("http://localhost:8172/index.html"); await p.waitForTimeout(1500);
 for(const tab of ["print","knit","ship"]){await p.click(`[data-tab="${tab}"]`);await p.waitForTimeout(500);
  const info=await p.evaluate(()=>{const s=document.querySelector(".side");return {h:s.offsetHeight,top:s.style.top,vh:innerHeight}});
  // колесо вниз по колонке, потом вверх: страница должна ехать, колонка не должна вылезать за низ
  const pos=await p.evaluate(()=>{const r=document.querySelector(".side").getBoundingClientRect();return [r.left+r.width/2,Math.min(innerHeight-200,Math.max(200,r.top+200))]});
  await p.mouse.move(pos[0],pos[1]);
  let prev=-1,stuck=0; for(let i=0;i<30;i++){await p.mouse.wheel(0,200);await p.waitForTimeout(30);const y=await p.evaluate(()=>scrollY);if(y===prev)stuck++;prev=y;}
  const st=await p.evaluate(()=>{const s=document.querySelector(".side").getBoundingClientRect();return {bottom:Math.round(s.bottom),vh:innerHeight,y:Math.round(scrollY),max:document.documentElement.scrollHeight-innerHeight,inner:document.querySelector(".side").scrollTop}});
  const reached=st.y>=st.max-2; const inFrame=st.bottom<=st.vh+1;
  if(!reached||!inFrame||st.inner!==0)bad++;
  console.log((reached&&inFrame&&st.inner===0?"OK  ":"FAIL"),w+"x"+h,tab,"колонка",info.h,"px; страница доехала до низа:",reached,"; низ колонки в кадре:",inFrame,JSON.stringify(st));
  await p.evaluate(()=>window.scrollTo(0,0));
 }
 await p.close();
}
console.log(bad?"FAIL":"OK"); await b.close(); srv.close();
