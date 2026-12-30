// Gera todas as texturas 2D (sites, baloes, placa, preco, rotulos). node tex.js [filtro]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const S=path.resolve(__dirname,'..'),N=S+'/fonts/node_modules',OUT=__dirname+'/tex',IMG=S+'/img/out',filtro=process.argv[2]?new RegExp(process.argv[2]):null;
fs.mkdirSync(OUT,{recursive:true});
const u=p=>'file://'+p, foto=k=>{for(const s of (fs.existsSync(S+'/img/escolha.json')?[JSON.parse(fs.readFileSync(S+'/img/escolha.json'))[k]??0]:[0])){for(const e of ['png','jpg']){const p=`${IMG}/${k}_${s}.${e}`; if(fs.existsSync(p)) return u(p);}} return null;};
const css=`@font-face{font-family:M;src:url(${u(N+'/@fontsource-variable/manrope/files/manrope-latin-wght-normal.woff2')});font-weight:200 800}
@font-face{font-family:Me;src:url(${u(N+'/@fontsource-variable/manrope/files/manrope-latin-ext-wght-normal.woff2')});font-weight:200 800}
@font-face{font-family:F;src:url(${u(N+'/@fontsource-variable/fraunces/files/fraunces-latin-full-normal.woff2')});font-weight:100 900}
@font-face{font-family:F;font-style:italic;src:url(${u(N+'/@fontsource-variable/fraunces/files/fraunces-latin-full-italic.woff2')});font-weight:100 900}
@font-face{font-family:D;src:url(${u(N+'/@fontsource/dm-mono/files/dm-mono-latin-500-normal.woff2')});font-weight:500}
@font-face{font-family:C;src:url(${u(N+'/@fontsource/comic-neue/files/comic-neue-latin-700-normal.woff2')});font-weight:700}
*{box-sizing:border-box;margin:0;padding:0;-webkit-font-smoothing:antialiased}html,body{background:transparent;overflow:hidden}body{font-family:M,Me,sans-serif;color:#0c1c2a}`;
const ic=(n,s=24,c='currentColor',w=2)=>fs.readFileSync(`${N}/lucide-static/icons/${n}.svg`,'utf8').replace(/<!--.*?-->/s,'').replace(/width="24"/,`width="${s}"`).replace(/height="24"/,`height="${s}"`).replace(/stroke="currentColor"/,`stroke="${c}"`).replace(/stroke-width="2"/,`stroke-width="${w}"`);
const wa=(s,c='#fff')=>fs.readFileSync(N+'/simple-icons/icons/whatsapp.svg','utf8').replace('<svg',`<svg width="${s}" height="${s}" fill="${c}"`);
const CO={design:'#FF2F45',texto:'#FF7A0A',fotos:'#FFC400',zap:'#16C95B',codigo:'#1F7BFF',publicar:'#8F43FF',luz:'#0E8FB8'};
const items=[]; const add=(name,w,h,dsf,html,o={})=>items.push({name,w,h,dsf,html,...o});
const im=(k,st='')=>{const f=foto(k); return f?`<img src="${f}" style="width:100%;height:100%;object-fit:cover;display:block;${st}">`:`<div style="width:100%;height:100%;background:linear-gradient(135deg,#ffb45e,#e4312b);${st}"></div>`;};

// ---------- site da pizzaria, em pecas (base 390x844) ----------
const L={bar:[16,14,358,38],head:[16,64,358,46],h1:[16,122,358,128],photo:[16,262,358,262],c1:[16,540,112,132],c2:[139,540,112,132],c3:[262,540,112,132],cta:[16,692,358,66]};
const RED='#E4312B',CREAM='#FFF1DF',BR='#2B120B';
const page=(bg,inner)=>`<div style="position:relative;width:390px;height:844px;background:${bg};overflow:hidden">${inner}</div>`;
const box=(k,inner,st='')=>`<div style="position:absolute;left:${L[k][0]}px;top:${L[k][1]}px;width:${L[k][2]}px;height:${L[k][3]}px;${st}">${inner}</div>`;
const wl=(w,h,x,y,c)=>`<i style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${h/2}px;background:${c}"></i>`;
const X=(c,sw=2)=>`<svg width="100%" height="100%" preserveAspectRatio="none" viewBox="0 0 100 100" style="position:absolute;inset:0"><path d="M0 0L100 100M100 0L0 100" stroke="${c}" stroke-width="${sw}" vector-effect="non-scaling-stroke"/></svg>`;
const wire=(ln,fl,bg)=>page(bg,['bar','head','h1','photo','c1','c2','c3','cta'].map(k=>box(k,k=='h1'?wl(300,30,0,14,fl)+wl(210,30,0,60,fl)+wl(150,14,0,106,fl):k=='head'?wl(46,46,0,0,fl)+wl(150,16,60,15,fl)+wl(34,16,324,15,fl):(k=='photo'||k[0]=='c'&&k!='cta')?X(ln):'',`border:${k=='h1'||k=='head'?'0':`2.5px dashed ${ln}`};border-radius:${k=='bar'?19:k=='cta'?33:k=='photo'?26:18}px;overflow:hidden;`)).join(''));
add('p_wire',390,844,3,wire('#8fa7b5','#b9c9d2','#e3ebef'));
add('p_bg',390,844,3,wire('rgba(228,49,43,.32)','rgba(228,49,43,.16)',CREAM));
add('p_bar',358,38,3,`<div style="width:358px;height:38px;border-radius:19px;background:#fff;display:flex;align-items:center;gap:8px;padding:0 15px;font:700 15.5px M;color:#6b4a3d">${ic('lock',15,'#1fa552',2.6)}seurestaurante.com.br</div>`);
const head=`<div style="width:358px;height:46px;display:flex;align-items:center;gap:11px;color:${BR}"><div style="width:46px;height:46px;border-radius:23px;background:${RED};display:grid;place-items:center">${ic('pizza',27,'#fff',2.2)}</div><b style="font:800 21px M;letter-spacing:-.4px">Seu Restaurante</b><span style="margin-left:auto">${ic('menu',28,BR,2.6)}</span></div>`;
add('p_head',358,46,3,head);
const h1=`<div style="width:358px;height:128px;font:italic 800 63px/62px F;font-variation-settings:'SOFT' 60,'WONK' 1;letter-spacing:-1.6px;color:${RED};white-space:nowrap"><div>Sexta pede</div><div style="color:${BR}">pizza.</div></div>`;
add('p_h1',358,128,4,h1,{chars:true});
add('p_photo',358,262,3,`<div style="width:358px;height:262px;border-radius:26px;overflow:hidden;position:relative">${im('pizza_hero')}</div>`);
add('p_photo_vazia',358,262,2,`<div style="width:358px;height:262px;border-radius:26px;overflow:hidden;position:relative;background:#f7dcc0">${X('rgba(228,49,43,.35)',2.5)}</div>`);
['Margherita','Quatro queijos','Morango'].forEach((n,i)=>add('p_c'+(i+1),112,132,3,`<div style="width:112px;height:132px;border-radius:18px;background:#fff;overflow:hidden;color:${BR}"><div style="height:92px">${im('thumb'+(i+1))}</div><div style="height:40px;display:grid;place-items:center;font:800 13.5px M;letter-spacing:-.3px">${n}</div></div>`));
const cta=`<div style="width:358px;height:66px;border-radius:33px;background:linear-gradient(180deg,#2fe07a,#16b955);display:flex;align-items:center;justify-content:center;gap:12px;font:800 22px M;color:#fff;letter-spacing:-.3px">${wa(32)}Pedir no WhatsApp</div>`;
add('p_cta',358,66,3,cta);
add('p_full',390,844,3,()=>page(CREAM,Object.keys(L).map(k=>box(k,items.find(i=>i.name=='p_'+k).html)).join('')));

// ---------- site feio (gag) ----------
const est=(x,y,s,c)=>`<svg style="position:absolute;left:${x}px;top:${y}px" width="${s}" height="${s}" viewBox="0 0 24 24" fill="${c}" stroke="#000" stroke-width="1"><path d="M12 2l3 7h7l-5.500 4.500L19 21l-7-4.500L5 21l2.500-7.500L2 9h7z"/></svg>`;
add('feio',390,520,2,`<div style="position:relative;width:390px;height:520px;background:repeating-linear-gradient(45deg,#ffef00 0 26px,#00e5d0 26px 52px);border:10px ridge #d000ff;font-family:C;font-weight:700;text-align:center;overflow:hidden">
<div style="margin:14px 14px 0;background:#ff00c8;color:#fff700;font-size:44px;line-height:46px;padding:8px 0;border:5px outset #00ff2a;text-shadow:3px 3px 0 #0000ff">BEM VINDO AO MEU SITE!!!</div>
<div style="margin:14px auto 0;width:210px;height:112px;background:#c9c9c9;border:4px inset #888;display:grid;place-items:center;font-size:17px;color:#d00">[imagem não<br>encontrada]</div>
<div style="font-size:31px;color:#0000ee;text-decoration:underline;margin-top:12px;background:#fff">CLIQUE AQUI!!!</div>
<div style="margin:12px 14px 0;background:#000;color:#00ff2a;font-size:26px;padding:7px">EM CONSTRUÇÃO DESDE 2009</div>
<div style="margin:12px auto 0;width:236px;background:#333;color:#ff3b3b;font:500 25px D;padding:6px;border:4px ridge #999">VISITAS: 0000012</div>
${est(4,8,50,'#ff3b00')}${est(312,6,56,'#7dff00')}${est(8,190,60,'#ff00c8')}${est(306,196,58,'#ff8a00')}${est(150,452,50,'#fff')}${est(14,440,54,'#00a2ff')}${est(310,440,56,'#fff700')}</div>`);

// ---------- sites da montagem ----------
const site=(n,o)=>add('m_'+n,390,844,2,`<div style="position:relative;width:390px;height:844px;background:${o.bg};color:${o.tx};overflow:hidden">
<div style="position:absolute;left:0;top:0;width:390px;height:540px">${im(n,o.im||'')}</div>
<div style="position:absolute;left:0;top:0;width:390px;height:150px;background:linear-gradient(180deg,${o.sh||'rgba(0,0,0,.5)'},transparent)"></div>
<div style="position:absolute;left:0;top:360px;width:390px;height:181px;background:linear-gradient(0deg,${o.bg},transparent)"></div>
<div style="position:absolute;left:20px;right:20px;top:22px;display:flex;align-items:center;gap:11px;color:#fff"><div style="width:44px;height:44px;border-radius:${o.r}px;background:${o.ac};color:${o.ab};display:grid;place-items:center">${ic(o.ic,26,o.ab,2.3)}</div><b style="font:800 21px M;letter-spacing:-.3px">${o.nm}</b><span style="margin-left:auto">${ic('menu',28,'#fff',2.6)}</span></div>
<div style="position:absolute;left:22px;right:14px;top:486px;font:${o.ft};letter-spacing:${o.ls||'-1.2px'}">${o.h}</div>
<div style="position:absolute;left:20px;right:20px;top:664px;display:flex;gap:10px">${o.ch.map(c=>`<div style="flex:1;height:58px;border-radius:${o.r}px;border:2.5px solid ${o.ln};display:grid;place-items:center;font:800 15.5px M">${c}</div>`).join('')}</div>
<div style="position:absolute;left:20px;right:20px;top:742px;height:66px;border-radius:${Math.max(o.r,12)}px;background:${o.ac};color:${o.ab};display:flex;align-items:center;justify-content:center;gap:12px;font:800 21px M">${wa(30,o.ab)}${o.ct}</div></div>`);
site('loja',{nm:'Sua Loja',ic:'shirt',bg:'#FBEFE6',tx:'#40201A',ac:'#C4502B',ab:'#fff',ln:'rgba(64,32,26,.25)',r:8,ft:'800 50px/52px F',h:'Look novo<br>toda semana.',ch:['Jeans','Tricô','Vestidos'],ct:'Reservar o meu'});
site('oficina',{nm:'Sua Oficina',ic:'wrench',bg:'#0B1420',tx:'#fff',ac:'#FF7A0A',ab:'#0B1420',ln:'rgba(255,255,255,.28)',r:6,ft:'800 49px/52px M',ls:'-2px',h:'Seu carro em<br>boas mãos.',ch:['Revisão','Freios','Óleo'],ct:'Agendar revisão'});
site('salao',{nm:'Seu Salão',ic:'scissors',bg:'#FFF0F2',tx:'#4A1730',ac:'#D9447C',ab:'#fff',ln:'rgba(74,23,48,.22)',r:30,ft:'italic 600 52px/53px F',h:'Hoje é dia<br>de você.',ch:['Corte','Cor','Unhas'],ct:'Marcar horário'});
site('pousada',{nm:'Sua Pousada',ic:'mountain',bg:'#12241C',tx:'#F6EBD2',ac:'#E9B44C',ab:'#12241C',ln:'rgba(246,235,210,.3)',r:16,ft:'italic 500 51px/53px F',h:'Acorde acima<br>das nuvens.',ch:['Chalés','Café','Trilhas'],ct:'Reservar noite'});
site('pet',{nm:'Seu Pet Shop',ic:'paw-print',bg:'#E3FBF7',tx:'#063B3A',ac:'#0FA3A0',ab:'#fff',ln:'rgba(6,59,58,.22)',r:22,ft:'800 49px/52px M',ls:'-2px',h:'Banho, tosa<br>e carinho.',ch:['Banho','Tosa','Vacinas'],ct:'Agendar banho'});

// ---------- falas: palavras em atlas ----------
const FA=JSON.parse(fs.readFileSync(__dirname+'/baloes.json'));
for(const [id,b] of Object.entries(FA)){ const c=CO[b.quem]||b.cor; const ab=b.quem=='fotos'?'#0c1c2a':'#fff'; const fs_=b.px||74;
  const lin=l=>l.map((w,i)=>{const hi=w[0]=='*',ph=i&&l[i-1][0]=='*',nh=i<l.length-1&&l[i+1][0]=='*'; const t=hi?w.slice(1):w; const st=hi?`background:${c};color:${ab};padding:.01em ${nh?'.27em':'.20em'} .09em ${ph?'0':'.20em'};border-radius:${ph?'0':'.22em'} ${nh?'0 0':'.22em .22em'} ${ph?'0':'.22em'};line-height:1.10;`:''; return `<span class="w" style="display:inline-block;${st}">${t}</span>${hi&&nh?'':' '}`;}).join('');
  add('b_'+id,b.w||900,Math.round(b.linhas.length*fs_*1.28+20),2,`<div style="font:800 ${fs_}px/1.28 M,Me;letter-spacing:-.028em;color:${b.tinta||'#0c1c2a'};padding:8px 10px;display:inline-block;white-space:nowrap">${b.linhas.map(l=>`<div>${lin(l)}</div>`).join('')}</div>`,{words:true}); }

// ---------- etiquetas de funcao ----------
for(const [k,t,i] of [['design','Design','paintbrush'],['texto','Texto','pen-line'],['fotos','Fotos','camera'],['codigo','Código','code-xml'],['zap','WhatsApp',null],['publicar','No ar','rocket']]) add('t_'+k,420,96,2,`<div class="w" style="display:inline-flex;align-items:center;gap:14px;height:84px;margin:6px;padding:0 32px 0 26px;border-radius:42px;background:${CO[k]};color:${k=='fotos'?'#0c1c2a':'#fff'};font:800 44px M;letter-spacing:-.02em">${i?ic(i,46,k=='fotos'?'#0c1c2a':'#fff',2.6):wa(46)}${t}</div>`,{words:true});

// ---------- placa ----------
add('placa_los',512,512,1.6,`<div style="width:512px;height:512px;background:#FFC400;position:relative"><div style="position:absolute;inset:24px;border:20px solid #111820;border-radius:52px"></div></div><div style="position:absolute;inset:0;display:grid;place-items:center;transform:rotate(45deg)"><svg width="350" height="350" viewBox="22 40 270 270" fill="#111820"><path d="M84 262 L128 148 Q142 124 156 148 L200 262 Q204 280 186 280 L98 280 Q80 280 84 262Z"/><path d="M98 136 a44 44 0 0 1 88 0z"/><rect x="84" y="131" width="116" height="14" rx="7"/><path d="M184 214 L246 122" stroke="#111820" stroke-width="16" stroke-linecap="round"/><path d="M214 96 L278 140" stroke="#111820" stroke-width="30" stroke-linecap="round"/><circle cx="127" cy="200" r="9" fill="#FFC400"/><circle cx="159" cy="200" r="9" fill="#FFC400"/><path d="M125 222 q18 17 36 0" stroke="#FFC400" stroke-width="8" fill="none" stroke-linecap="round"/></svg></div>`);
add('placa_txt',940,300,1.4,`<div style="width:940px;height:300px;background:#FFC400;position:relative;overflow:hidden"><div style="position:absolute;inset:0 0 auto 0;height:46px;background:repeating-linear-gradient(-45deg,#111820 0 34px,#FFC400 34px 68px)"></div><div style="position:absolute;inset:auto 0 0 0;height:46px;background:repeating-linear-gradient(-45deg,#111820 0 34px,#FFC400 34px 68px)"></div><div style="position:absolute;inset:46px 0;display:grid;place-content:center;text-align:center;font:800 88px/0.98 M;letter-spacing:-.03em;color:#111820">AGENTES<br>TRABALHANDO</div></div>`);
add('noar',900,220,1.6,`<div style="width:900px;height:220px;display:flex;align-items:center;justify-content:center;font:800 168px M;letter-spacing:-.03em;color:#fff">TÁ NO AR!</div>`);
add('publicar',520,130,2,`<div style="width:520px;height:130px;display:grid;place-items:center;font:800 86px M;letter-spacing:-.02em;color:#fff">PUBLICAR</div>`);
add('wa',512,512,1,`<div style="width:512px;height:512px;display:grid;place-items:center">${wa(470)}</div>`);
add('cod',512,360,1.4,`<div style="width:512px;height:360px;display:grid;place-items:center">${ic('code-xml',400,'#fff',2.7)}</div>`);
add('seta',200,220,1.6,`<svg width="200" height="220" viewBox="0 0 100 110"><path d="M14 8 L14 88 L36 68 L52 102 L68 95 L53 62 L82 60 Z" fill="#0c1c2a" stroke="#fff" stroke-width="7" stroke-linejoin="round"/></svg>`);
add('p_nada',390,844,3,`<div style="position:relative;width:390px;height:844px;background:#14222d;color:#e6eef3"><div style="position:absolute;left:20px;right:20px;top:196px;height:66px;border-radius:33px;background:#22343f;border:2.5px solid #38505e;display:flex;align-items:center;gap:12px;padding:0 20px;font:700 25px M">${ic('search',28,'#8fb0c0',2.6)}seu negócio</div><div style="position:absolute;left:0;right:0;top:318px;display:grid;place-items:center">${ic('search-x',140,'#6d8b9b',1.7)}</div><div style="position:absolute;left:0;right:0;top:484px;text-align:center;font:800 45px/50px M;letter-spacing:-.03em">Nenhum site<br>encontrado</div></div>`);
const grad='linear-gradient(90deg,#FF2F45 0%,#FF7A0A 22%,#F5B400 40%,#16B455 58%,#1F7BFF 77%,#8F43FF 100%)';
add('r300cor',1200,460,1.6,`<div style="width:1200px;height:460px;display:flex;align-items:flex-start;justify-content:center;font:800 430px/430px M;letter-spacing:-.055em;color:transparent;background:${grad};-webkit-background-clip:text;background-clip:text"><span style="font-size:170px;line-height:260px;letter-spacing:-.04em;margin-right:26px">R$</span>300</div>`);
add('logo',626,391,2,`<img src="${u(process.env.LOGO||__dirname+'/logo-mandacodex.png')}" style="width:626px;height:391px;display:block">`);
add('pizza',1024,1024,1,()=>`<div style="width:1024px;height:1024px;border-radius:50%;overflow:hidden">${im('pizza_top','transform:scale(1.215)')}</div>`);
add('toast',760,190,2,`<div style="width:760px;height:190px;border-radius:46px;background:#fff;display:flex;align-items:center;gap:26px;padding:0 34px"><div style="width:120px;height:120px;border-radius:32px;background:#25D366;display:grid;place-items:center;flex:none">${wa(80)}</div><div><div style="font:800 35px M;color:#0c1c2a;display:flex;gap:14px;align-items:baseline">Novo pedido<span style="font:600 28px M;color:#7b8b96">agora</span></div><div style="font:700 41px/1.2 M;color:#30404c;letter-spacing:-.02em;margin-top:5px">Oi! Quero uma pizza!</div></div></div>`);
add('rabo',120,110,2,`<svg width="120" height="110" viewBox="0 0 120 110"><path d="M8 0 C20 40 26 74 60 108 C64 70 84 34 112 0 Z" fill="#fff"/></svg>`);
add('disco',400,400,1.4,`<svg width="400" height="400"><circle cx="200" cy="200" r="198" fill="#fff"/></svg>`);
add('anel',400,400,1.4,`<svg width="400" height="400"><circle cx="200" cy="200" r="186" fill="none" stroke="#fff" stroke-width="22"/></svg>`);

// ---------- preco ----------
add('r300',1200,460,1.6,`<div style="width:1200px;height:460px;display:flex;align-items:flex-start;justify-content:center;font:800 430px/430px M;letter-spacing:-.055em;color:#fff"><span style="font-size:170px;line-height:260px;letter-spacing:-.04em;margin-right:26px">R$</span>300</div>`);
add('so',620,380,1.4,`<div style="width:620px;height:380px;display:grid;place-items:center;font:800 300px M;letter-spacing:-.05em;color:#fff">SÓ?!</div>`);
add('apenas',900,150,2,`<div style="width:900px;height:150px;display:grid;place-items:center;font:700 92px M;letter-spacing:-.03em;color:#fff">por apenas</div>`);

// ---------- mapa: rotulos ----------
const nomes=JSON.parse(fs.readFileSync(S+'/mapa/nomes.json')); for(const n of ['Rio do Sul','Ituporanga','Ibirama','Taió','Presidente Getúlio','Pouso Redondo','Lontras','Trombudo Central','Laurentino','Agronômica','Aurora','Salete','Rio do Campo','Rio do Oeste','Santa Terezinha']) if(Object.values(nomes).includes(n)){ const g=n=='Rio do Sul'; add('c_'+n.normalize('NFD').replace(/[^a-zA-Z]/g,'').toLowerCase(),g?560:620,g?130:84,2,`<span class="w" style="display:inline-block;margin:6px 10px;font:${g?800:700} ${g?92:46}px/1.2 M,Me;letter-spacing:-.03em;color:#fff;text-shadow:0 2px 14px rgba(3,10,18,.95),0 0 5px rgba(3,10,18,.9)">${n}</span>`,{words:true}); }

// ---------- cartao final ----------
const T=(n,w,h,st,t,d=2)=>add(n,w,h,d,`<div style="width:${w}px;height:${h}px;display:grid;place-items:center;text-align:center;white-space:nowrap;${st}">${t}</div>`);
T('f_slogan1',1000,130,'font:800 92px M;letter-spacing:-.035em;color:#0c1c2a','Entra uma ideia.'); T('f_slogan2',1000,130,'font:800 92px M;letter-spacing:-.035em;color:#0c1c2a','Sai um site.');
T('f_por',700,90,'font:700 60px M;letter-spacing:-.03em;color:#0c1c2a','Sites por apenas'); T('f_300',1000,360,'font:800 330px/360px M;letter-spacing:-.055em;color:#fff','<span><span style="font-size:.42em;vertical-align:.95em;letter-spacing:-.03em;margin-right:.10em">R$</span>300</span>',1.6);
T('f_reg',900,96,'font:800 64px M;letter-spacing:-.03em;color:#0d4e62','Rio do Sul e região');
T('f_zap',900,150,'font:800 74px M;letter-spacing:-.025em;color:#fff',`<span style="display:inline-flex;align-items:center;gap:24px">${wa(92)}(87) 99919-6460</span>`);
T('f_chama',700,80,'font:700 46px M;letter-spacing:-.02em;color:#0c1c2a','Chama no WhatsApp');

(async()=>{ const b=await chromium.launch(); const meta=fs.existsSync(OUT+'/meta.json')?JSON.parse(fs.readFileSync(OUT+'/meta.json')):{}; meta._L=L; let n=0; const lista=items.filter(i=>!filtro||filtro.test(i.name)); const ps=[0,1].map(async w=>{ for(;;){ const it=lista[n++]; if(!it) break; const cx=await b.newContext({viewport:{width:Math.ceil(it.w),height:Math.ceil(it.h)},deviceScaleFactor:it.dsf}); const p=await cx.newPage(); const html=typeof it.html=='function'?it.html():it.html; const tmp=`${OUT}/_${it.name}.html`; fs.writeFileSync(tmp,`<!doctype html><meta charset=utf-8><style>${css}</style>${html}`); await p.goto(u(tmp)); await p.evaluate(()=>document.fonts.ready); if(it.chars){ meta[it.name]={w:it.w,h:it.h,chars:await p.evaluate(()=>{const o=[]; const tw=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT); let t; while(t=tw.nextNode()){ for(let i=0;i<t.data.length;i++){ if(!t.data[i].trim()) continue; const r=document.createRange(); r.setStart(t,i); r.setEnd(t,i+1); const q=r.getBoundingClientRect(); o.push([t.data[i],q.x,q.y,q.width,q.height]); } } return o;})}; }
  if(it.words) meta[it.name]={w:it.w,h:it.h,words:await p.evaluate(()=>[...document.querySelectorAll('.w')].map(e=>{const q=e.getBoundingClientRect(); return [e.textContent,q.x,q.y,q.width,q.height];}))};
  await p.screenshot({path:`${OUT}/${it.name}.png`,omitBackground:true}); await cx.close(); fs.unlinkSync(tmp); } }); await Promise.all(ps); fs.writeFileSync(OUT+'/meta.json',JSON.stringify(meta)); await b.close(); console.log('TEXTURAS',lista.length); })();
