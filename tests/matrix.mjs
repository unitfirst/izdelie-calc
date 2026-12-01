import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2],OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8170);
const b=await chromium.launch({channel:"chrome",headless:true});
const p=await (await b.newContext({viewport:{width:1400,height:900}})).newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e)));
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true")}catch(e){}});
await p.goto("http://localhost:8170/index.html"); await p.waitForTimeout(1300);
await p.click('[data-tab="orders"]'); await p.waitForTimeout(400); await p.click(".orow .oname"); await p.waitForTimeout(400); await p.click("#omCard"); await p.waitForTimeout(1500);
const rows=[]; let bad=0;
const combos=[["a6","port"],["a6","land"],["a5","port"],["a5","land"],["sq","port"]];
fs.mkdirSync(OUT+"/matrix",{recursive:true});
for(const tpl of ["tag","classic","minimal","band","stamp","stripe"]){
 for(const [fmt,or] of combos){
  const r=await p.evaluate(async([tpl,fmt,or])=>{cardData.tpl=tpl;cardData.format=fmt;cardData.orient=or;const rr=await drawCard(document.getElementById("cardCanvas"),cardOrder,cardData);return {fits:rr.fits,f:+rr.f.toFixed(2),W:rr.W,H:rr.H,png:document.getElementById("cardCanvas").toDataURL("image/png").split(",")[1]};},[tpl,fmt,or]);
  fs.writeFileSync(`${OUT}/matrix/${tpl}-${fmt}-${or}.png`,Buffer.from(r.png,"base64"));
  const ok=r.fits&&r.f>=0.6; if(!ok)bad++; rows.push(`${ok?"OK  ":"WARN"} ${tpl} ${fmt}-${or} ${r.W}×${r.H} кегль×${r.f}`);
 }}
console.log(rows.join("\n")); console.log(bad?`проблем: ${bad}`:"все 25 помещаются",errs);
await b.close(); srv.close();
