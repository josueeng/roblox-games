// captura a camada grafica com desfoque de movimento: 1 a 28 subquadros por quadro, conforme a velocidade (obturador de 180 graus)
// node captura.js parte partes [q0 q1]   LISTA=1,2,3 node captura.js   SAIDA=pasta
const {chromium}=require('playwright'),fs=require('fs'); const S=require('path').resolve(__dirname,'..'),U=S+'/ui';
const [pa='0',ps='1',q0,q1]=process.argv.slice(2),FPS=24,T=JSON.parse(fs.readFileSync(U+'/tempo.json','utf8')),N=Math.round(T.fim*FPS),out=U+'/'+(process.env.SAIDA||'cap2'); fs.mkdirSync(out,{recursive:true});
(async()=>{const wa=fs.readFileSync(S+'/fonts/node_modules/simple-icons/icons/whatsapp.svg','utf8').match(/ d="([^"]+)"/)[1];
 const medir=`function mede(t){draw(t);const r=[];for(const e of document.querySelectorAll('.ln>span,#cel,.cur,.bal,#of,#logo,#num,#pilula,#edi,#rol,#bri,.ft img')){const s=getComputedStyle(e);if(s.visibility=='hidden'||+s.opacity<.02){r.push(null);continue}const b=e.getBoundingClientRect();r.push(b.bottom<-50||b.top>1970||b.width<1?null:[b.left,b.top,b.right,b.bottom])}return r}
 function anda(a,b){const x=mede(a),y=mede(b);let d=0;x.forEach((p,i)=>{const q=y[i];if(p&&q)for(let k=0;k<4;k++)d=Math.max(d,Math.abs(p[k]-q[k]))});const T=TEMPO;for(const[i,l]of[[T.faixas,.40],[T.preco,.36],[T.design+.38,.58],[T.fotos+.12,.9]])if(b>i&&a<i+l)d=Math.max(d,40);return d}`;
 const html=`<!doctype html><meta charset="utf-8"><style>${fs.readFileSync(U+'/base.css','utf8')}${fs.readFileSync(U+'/ui.css','utf8')}</style><body><script>const WAP=${JSON.stringify(wa)},FOTO='file://${S}/site/f/',LOGO='file://${S}/ui/logo.png',TEMPO=${JSON.stringify(T)};${fs.readFileSync(U+'/site.js','utf8')};${fs.readFileSync(U+'/ui.js','utf8')};${medir};monta();</script>`;
 const LI=process.env.LISTA?process.env.LISTA.split(',').map(Number):null,f=`${U}/_cap_${LI?'l':'p'+pa}.html`; fs.writeFileSync(f,html); const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1}); p.on('pageerror',e=>console.log('ERRO',e.message));
 await p.goto('file://'+f); await p.evaluate(()=>document.fonts.ready); await p.evaluate(()=>Promise.all([...document.images].map(i=>i.decode().catch(()=>0))));
 let c=0,tot=0,mx=0; const foto=async t=>{await p.evaluate(t=>draw(t),t); return p.screenshot({omitBackground:true})};
 const Q=LI||[...Array((+(q1??N))-(+(q0??0))).keys()].map(i=>i+ +(q0??0)).filter(q=>q%+ps==+pa);
 for(const q of Q){ const d=await p.evaluate(([a,b])=>anda(a,b),[q/FPS+1e-5,(q+.5)/FPS]),n=d<.5?1:Math.min(28,Math.max(3,Math.ceil(d/3.5)+1));
  for(let j=0;j<n;j++) fs.writeFileSync(`${out}/${String(q).padStart(5,'0')}_${String(j).padStart(2,'0')}.png`,await foto((q+j/n*.5)/FPS+1e-5)); fs.writeFileSync(`${out}/${String(q).padStart(5,'0')}.n`,String(n)); c++; tot+=n; mx=Math.max(mx,n); }
 console.log('CAPTURA_OK',pa,'quadros',c,'imagens',tot,'maximo por quadro',mx); await b.close();})();
