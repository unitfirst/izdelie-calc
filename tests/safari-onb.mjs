// Онбординг в настоящем Safari: 1440 окном и 390 во фрейме. Все шаги без вылезаний, после «Начать работу» подсветка на калькуляторе
// (поле в кадре, подсказка его не закрывает), закрытие. Ждёт простоя Matt ≥ 20 с (окно Safari выходит вперёд).
// node tests/safari-onb.mjs <корень сайта> <папка кадров>
import http from "http"; import fs from "fs"; import path from "path"; import {execSync} from "child_process";
import {open} from "/Users/mattthewprokofev/Desktop/vault/projects/work/swissmoney/code/safari/wd.mjs";
const ROOT=process.argv[2], OUT=process.argv[3], PORT=4794;
const T={".html":"text/html; charset=utf-8",".js":"text/javascript",".woff2":"font/woff2",".svg":"image/svg+xml",".png":"image/png",".webp":"image/webp"};
const srv=http.createServer((q,r)=>{let p=decodeURIComponent(q.url.split("?")[0]);if(p==="/")p="/index.html";
  if(p==="/frame.html"){r.writeHead(200,{"Content-Type":"text/html"});return r.end('<body style="margin:0"><iframe id="f" src="/index.html?onb" style="width:390px;height:844px;border:0"></iframe></body>');}
  const f=path.join(ROOT,p); if(!fs.existsSync(f)||fs.statSync(f).isDirectory()){r.writeHead(404);return r.end();}
  r.writeHead(200,{"Content-Type":T[path.extname(f)]||"application/octet-stream"});r.end(fs.readFileSync(f));}).listen(PORT);
const idle=()=>parseFloat(execSync("ioreg -c IOHIDSystem | awk '/HIDIdleTime/ {print $NF/1000000000; exit}'").toString());
let fails=0; const ok=(n,c,v="")=>{if(!c)fails++;console.log(c?"OK  ":"FAIL",n,v);};
const t0=Date.now(); while(idle()<20){ if(Date.now()-t0>3*3600e3){console.log("СТОП: 3 ч без простоя");process.exit(3);} await new Promise(r=>setTimeout(r,15000)); }
let s;
try{
  s=await open(4456,{width:1440,height:900});
  // окно Safari вперёд: иначе visibilityState=hidden и rAF/анимации стоят
  const front=()=>{try{execSync("osascript -e 'tell application \"Safari\" to activate'");}catch(e){}};
  const J=async c=>{const r=await s.js(c);return r&&typeof r==="object"&&"value" in r?r.value:r;};
  for(const [mode,url,W] of [["1440",`http://localhost:${PORT}/index.html?onb`,"window"],["390",`http://localhost:${PORT}/frame.html`,"document.getElementById('f').contentWindow"]]){
    await s.goto(url); front(); await s.sleep(2500);
    const w=W; // окно, в котором живёт сайт
    ok(`${mode}: окно видимо`,(await J("return document.visibilityState"))==="visible");
    ok(`${mode}: онбординг открыт`,await J(`const w=${w};return !!w.document.getElementById('onb')&&!w.document.getElementById('onb').hidden`));
    const n=await J(`return ${w}.document.querySelectorAll('.onb-prog button').length`);
    for(let i=0;i<n;i++){
      await s.sleep(600);
      const st=await J(`const w=${w},d=w.document,card=d.querySelector('.onb-card').getBoundingClientRect();
        const bad=[...d.querySelectorAll('.onb-main *,.onb-foot *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&(r.right>card.right+1||r.left<card.left-1)}).length;
        return {id:w.eval('onbSteps_[onbS.i].id'),bad,sx:d.documentElement.scrollWidth>w.innerWidth,h2:d.getElementById('onbTitle').getBoundingClientRect().height}`);
      ok(`${mode}: шаг ${i+1} ${st.id} без вылезаний`,st.bad===0&&!st.sx&&st.h2>20,JSON.stringify(st));
      await s.shot(`${OUT}/safari-${mode}-${i+1}-${st.id}.png`);
      await J(`${w}.document.querySelector('.onb-next').click();return 1`);
    }
    await s.sleep(700);
    ok(`${mode}: «Начать работу» закрыл`,await J(`return ${w}.document.getElementById('onb').hidden`));
    await s.sleep(2100);
    // подсветка — уже на калькуляторе, после паузы (страница видна целиком)
    let j=0; while(j<14&&await J(`const t=${w}.document.getElementById('tour');return !!t&&!t.hidden`)){
      const v=await J(`const w=${w},r=w.eval('tourTarget').getBoundingClientRect(),p=w.document.querySelector('.tour-pop').getBoundingClientRect();
        return {k:w.document.querySelector('.tour-k').textContent,inView:r.top>=-2&&r.bottom<=w.innerHeight+2,inter:!(r.bottom<=p.top||r.top>=p.bottom||r.right<=p.left||r.left>=p.right)}`);
      ok(`  ${mode}: подсветка ${v.k}`,v.inView&&!v.inter,JSON.stringify(v));
      if(j===0||j===5)await s.shot(`${OUT}/safari-${mode}-tour-${j+1}.png`);
      await J(`${w}.document.querySelector('.tour-next').click();return 1`); await s.sleep(900); j++;
    }
    ok(`${mode}: подсветка прошла все 11 стопов`,j===11,String(j));
  }
}catch(e){ok("прогон без исключений",false,String(e).slice(0,200));}
finally{ if(s)await s.close(); srv.close(); }
console.log(fails?`FAIL ${fails}`:"ВСЁ OK");
