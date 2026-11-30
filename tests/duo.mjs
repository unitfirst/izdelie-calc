import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8136);
const b=await chromium.launch({channel:"chrome",headless:true});
for(const w of [1440,1100,900,390]){
 const p=await (await b.newContext({viewport:{width:w,height:900}})).newPage();
 await p.goto("http://localhost:8136/index.html"); await p.waitForTimeout(1300);
 for(const tab of ["print","knit"]){ await p.click(`[data-tab="${tab}"]`); await p.waitForTimeout(500);
  const r=await p.evaluate(()=>[...document.querySelectorAll(".duo,.fbig")].filter(e=>e.offsetParent).map(e=>{const k=[...e.children].map(c=>{const v=c.querySelector(".cost,.price,.fv");return v?Math.round(v.getBoundingClientRect().bottom):null});return k.join("/")}));
  console.log(w,tab,"низ цифр (px):",r.join(" | ")); }
}
await b.close(); srv.close();
