import { chromium } from "playwright-core";
import http from "http"; import fs from "fs"; import path from "path";
const ROOT=process.argv[2],OUT=process.argv[3];
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";const f=path.join(ROOT,p);if(!fs.existsSync(f)){r.writeHead(404);return r.end();}r.writeHead(200,{"Content-Type":f.endsWith(".html")?"text/html; charset=utf-8":f.endsWith(".woff2")?"font/woff2":f.endsWith(".png")?"image/png":"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(8155);
const b=await chromium.launch({channel:"chrome",headless:true});
for(const [w,h,n] of [[1280,900,"d"],[390,844,"m"]]){
const p=await (await b.newContext({viewport:{width:w,height:h}})).newPage(); const errs=[]; p.on("pageerror",e=>errs.push(String(e)));
await p.addInitScript(()=>{try{localStorage.setItem("p3dintro","true");localStorage.setItem("p3demo2","1")}catch(e){}});
await p.goto("http://localhost:8155/index.html"); await p.waitForTimeout(1300);
await p.screenshot({path:`${OUT}/fin-${n}-top.png`});
await p.fill("#ordName",""); await p.evaluate(()=>window.scrollTo(0,350)); await p.waitForTimeout(600);
// пустое название → кнопка в панели ведёт к полю
await p.evaluate(()=>document.getElementById("dkSave").click()); await p.waitForTimeout(900);
console.log(n,"ошибка под полем:",await p.locator("#ordName").locator("xpath=ancestor::div[contains(@class,'of-name')]").textContent().then(t=>t.includes("Впишите")),"фокус в поле:",await p.evaluate(()=>document.activeElement&&document.activeElement.id));
await p.fill("#ordName","Мишка"); await p.fill("#ordCustomer","Лена"); await p.click("#ordSave"); await p.waitForTimeout(500);
console.log(n,"сохранено:",await p.evaluate(()=>JSON.parse(localStorage.getItem("p3dorders")||"[]").filter(o=>o.name==="Мишка"&&o.customer==="Лена").length),errs);
await p.locator("#saveBox").scrollIntoViewIfNeeded(); await p.waitForTimeout(300); await p.screenshot({path:`${OUT}/fin-${n}-box.png`});
}
await b.close(); srv.close();
