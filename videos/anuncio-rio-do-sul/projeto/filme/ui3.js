// camada grafica da versao 3. tudo depende so do tempo t (segundos) e dos marcos em TEMPO.
// MODO: 'pg' = tela do celular (390 x 859), 'tb' = texto preso na mesa, 'tp' = camada de cima (1080 x 1920)
const $=q=>document.querySelector(q),$$=q=>[...document.querySelectorAll(q)],C=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),P=(t,a,d)=>C((t-a)/d);
const o3=x=>1-(1-x)**3,o5=x=>1-(1-x)**5,io=x=>x<.5?4*x*x*x:1-(-2*x+2)**3/2,s5=x=>x*x*x*(x*(6*x-15)+10),L=(a,b,k)=>a+(b-a)*k;
const COR={design:'#6257f2',texto:'#0c9a77',fotos:'#ea8a06',codigo:'#e2463a'},NOME={design:'Design',texto:'Texto',fotos:'Fotos',codigo:'Código'},AG=['codigo','fotos','texto','design'];
const G0=k=>k>1e-4&&k<1-1e-4?' rotate(.03deg)':'';                       // giro invisivel durante o movimento: o texto anda em fracoes de pixel
const T=TEMPO,W0=6.02,D=T.design,Tx=T.texto,F=T.fotos,G=T.codigo;
const ln=(...a)=>a.map(x=>`<div class="ln"><span>${x}</span></div>`).join('');
const sobe=(q,t,as,d=.6)=>$$(q+' .ln>span').forEach((e,i)=>{const k=o5(P(t,as[i]??as[as.length-1],d));e.style.transform=`translateY(${(1-k)*122}%)`+G0(k);e.style.opacity=k<=0?0:1});
const ve=(q,on)=>{const e=$(q);if(e)e.style.visibility=on?'visible':'hidden';return on&&!!e};
// caminho por pontos-chave [t, ...valores], passagem suave
function via(t,p){if(t<=p[0][0])return p[0].slice(1);for(let i=0;i<p.length-1;i++)if(t<=p[i+1][0]){const k=io(C((t-p[i][0])/(p[i+1][0]-p[i][0])));return p[i].slice(1).map((v,j)=>L(v,p[i+1][j+1],k))}return p[p.length-1].slice(1)}

// ------------------------------------------------------------------ pagina no celular
const Q={foto:[0,92,390,256],h1:[20,362,350,94],p:[20,466,350,46],cta:[20,526,350,56],h2:[20,604,350,34],c1:[20,648,169,140],c2:[201,648,169,140],c3:[20,828,169,140],c4:[201,828,169,140]};
const LEG={c1:'Bolos de festa',c2:'Cupcakes',c3:'Macarons',c4:'Biscoitos'},FOT={c1:'bolo',c2:'cupcake',c3:'macaron',c4:'biscoito'};
const bx=(id,r,st='',h='',cl='')=>`<div id="${id}" class="${cl}" style="position:absolute;left:${r[0]}px;top:${r[1]}px;width:${r[2]}px;height:${r[3]}px;${st}">${h}</div>`;
const ti='Bolos e doces|feitos no dia.',PARA=['Encomendas para festas e datas especiais','em Rio do Sul e região.'];
const sts=(c,h='14:32')=>`<div class="sts" style="color:${c}"><span>${h}</span><span style="display:flex;gap:6px;align-items:center"><svg width="17" height="12" viewBox="0 0 17 12" fill="${c}"><rect x="0" y="8" width="3" height="4" rx=".8"/><rect x="4.500" y="5.500" width="3" height="6.500" rx=".8"/><rect x="9" y="3" width="3" height="9" rx=".8"/><rect x="13.500" y="0" width="3" height="12" rx=".8"/></svg><svg width="25" height="12" viewBox="0 0 25 12"><rect x=".6" y=".6" width="21" height="10.800" rx="3" fill="none" stroke="${c}" stroke-opacity=".5" stroke-width="1.100"/><rect x="2.200" y="2.200" width="15" height="7.600" rx="1.700" fill="${c}"/><rect x="22.800" y="4" width="1.600" height="4" rx=".8" fill="${c}" fill-opacity=".6"/></svg></span></div>`;
const WI=[['w0',[20,51,26,26,7]],['w1',[56,57,128,15,7]],['w2',[344,57,26,15,6]],['w3',[20,370,262,30,7]],['w4',[20,416,226,30,7]],['w5',[20,471,330,11,5]],['w6',[20,493,206,11,5]],['w7',[20,610,168,22,7]]];
function pagina(){
 return `<div id="pg"><div id="site"><div style="position:absolute;inset:0;background:#fffaf5"></div>
 ${WI.map(([i,r])=>bx(i,r,`border-radius:${r[4]}px`,'','w')).join('')}
 ${bx('foto',Q.foto,'','<div id="foto2" style="position:absolute;inset:0;background:linear-gradient(135deg,#f3dcd8,#ecc9c6)"></div>','blo')}${bx('cta',Q.cta,'','','blo')}${['c1','c2','c3','c4'].map(k=>bx(k,Q[k],'','','blo')).join('')}
 <div id="cab"><span id="ic" style="position:absolute;left:20px;top:51px;height:25px">${ICO.bolo}</span><span id="me" style="position:absolute;left:345px;top:51px;height:25px">${ICO.menu}</span><div style="position:absolute;left:54px;top:50px;font:600 20px/27px F;letter-spacing:-.5px;color:#3a0d19;white-space:pre"><span id="nome"></span></div></div>
 <h1 id="ti" style="position:absolute;left:20px;top:362px;white-space:pre;color:#3a0d19"></h1>
 <div style="position:absolute;left:20px;top:466px" class="pp">${ln(...PARA)}</div>
 <div style="position:absolute;left:20px;top:526px;width:350px;height:56px;display:flex;align-items:center;justify-content:center" id="rot"><div class="ln" style="font:700 17.5px M;color:#fff;letter-spacing:-.2px"><span style="display:inline-flex;align-items:center;gap:10px">${ICO.zap(25)}Pedir pelo WhatsApp</span></div></div>
 <div style="position:absolute;left:20px;top:603px" id="mp"><h2>${ln('Mais pedidos')}</h2></div>
 ${['c1','c2'].map(k=>`<div class="leg" data-k="${k}" style="position:absolute;left:${Q[k][0]}px;top:${Q[k][1]+147}px;font:700 15px/20px M;color:#3a0d19;letter-spacing:-.1px"><div class="ln"><span>${LEG[k]}</span></div></div>`).join('')}
 <i id="onda"></i>
 </div>
 <div id="gal"></div>
 ${[4,3,2,1].map(i=>`<div class="ft" id="f${i}"><img src="${FOTO}${FOT['c'+i]}.jpg"></div>`).join('')}<div class="ft" id="f0"><img src="${FOTO}bruta.png"><div id="f0b"><img src="${FOTO}tratada.png"></div><i id="div"></i></div>
 <div id="sel"><i></i><i></i><i></i><i></i></div>
 ${[['&lt;img&gt;',300,322],['&lt;h1&gt;',292,374],['&lt;p&gt;',318,476],['&lt;a&gt;',326,536],['&lt;ul&gt;',160,700]].map(([x,a,b],i)=>`<div class="chip" id="k${i}" style="left:${a}px;top:${b}px">${x}</div>`).join('')}
 <div id="conv"><div class="cv0"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.200" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg><span class="av">${ICO.bolo}</span><span><b>Sua Confeitaria</b><small>online</small></span></div><div class="cv1"><span>Hoje</span></div><div class="cv2"><span id="dig"></span><i id="cur2"></i></div></div>
 <div id="lock"><img src="${FOTO}tratada.png"><div id="hora">14:33</div><div id="nota"><span class="zp">${ICO.zap(26)}</span><div><b>Novo pedido</b><p>Quero 20 cupcakes para sábado.</p></div></div></div>
 <div id="stE">${sts('#3a0d19')}</div><div id="stC">${sts('#ffffff')}</div><i id="home"></i></div>`}
const OI='Oi! Vi o site de vocês…';
// mao laranja (px da pagina): segura as fotos ate a hora de colocar
const SEG=t=>{const[x,y]=via(t,[[5.30,300,640],[6.05,262,640],[6.9,226,690],[7.86,222,684],[8.52,300,286],[9.4,308,292],[F+.02,300,286],[F+.52,352,300]]),m=C((t-6)/.6)*C((F-t)/.4);return[x+2.4*Math.sin(t*1.9)*m,y+3*Math.cos(t*1.45)*m]};
function desenhaPg(t){
 const E=t>=T.mesa&&t<T.mao,H=t>=T.pedido;
 ve('#lock',H);ve('#site',!H);ve('#stE',!H);
 // ---- fotos: galeria -> pilha no cursor -> lugar no site
 const pe=s5(P(t,5.42,.62)),fun=s5(P(t,5.50,.60));
 $('#gal').style.opacity=H?0:1; $('#gal').style.zIndex=0; $('#site').style.zIndex=1; $('#site').style.transform=`translateY(${(1-fun)*868}px)`; $('#site').style.borderRadius=`${34*(1-fun)}px ${34*(1-fun)}px 0 0`; $('#stC').style.opacity=H?1:1-P(fun,.86,.1); $('#stE').style.opacity=P(fun,.86,.1); $('#home').style.visibility=t>=T.mao&&!H?'hidden':'visible'; $('#home').style.background=(H||fun<.5)?'rgba(255,255,255,.85)':'rgba(40,12,20,.75)';
 const[sx,sy]=SEG(t),voo=s5(P(t,F+.05,.52)),apar=t<T.pedido?o3(P(t,T.mesa-.12,.34)):0;
 const r0=[0,108,390,520],rp=[sx-96,sy-132,104,139];
 const R=(a,b,k)=>a.map((v,i)=>L(v,b[i],k)); let r=R(R(r0,rp,pe),Q.foto,voo);
 const e0=$('#f0'),bor=pe*(1-voo); e0.style.cssText=`left:${r[0]}px;top:${r[1]}px;width:${r[2]}px;height:${r[3]}px;border-radius:${7*bor}px;transform:rotate(${5*pe*(1-voo)-3*Math.sin(Math.PI*voo)}deg);opacity:${H?0:apar};box-shadow:0 0 0 ${2.6*bor}px #fff,0 ${9*bor}px ${22*bor}px rgba(50,14,24,${.34*bor})`;
 const zf=1+.10*(1-voo)*0; $$('#f0 img').forEach(i=>i.style.objectPosition=`50% ${L(50,38,voo)}%`);
 // antes e depois: a linha passa e a foto ganha luz
 const wi=s5(P(t,F+.66,.56)); $('#f0b').style.clipPath=`inset(0 ${(1-wi)*100}% 0 0)`; const dv=$('#div'); dv.style.left=wi*100+'%'; dv.style.opacity=wi>0&&wi<1?1:0;
 [1,2,3,4].forEach(i=>{const k=s5(P(t,5.44+i*.03,.60)),v=s5(P(t,F+.44+i*.085,.50)),g=[52+(i-1)*73,664,66,66],a=[[-7,-5],[4,-7],[-10,3],[9,-2]][i-1],p=[sx-92+a[0],sy-112+a[1],96,96],c=Q['c'+i];let z=R(R(g,p,k),c,v);const b=k*(1-v),e=$('#f'+i);
  e.style.cssText=`left:${z[0]}px;top:${z[1]}px;width:${z[2]}px;height:${z[3]}px;border-radius:${L(L(5,6,k),18,v)}px;transform:rotate(${[-9,11,-4,16][i-1]*b}deg);opacity:${H?0:(t<5.4?apar*.92:1)};box-shadow:0 0 0 ${2.4*b}px #fff,0 ${7*b}px ${16*b}px rgba(50,14,24,${.26*b})`});
 ve('#conv',t>=T.toque&&t<T.pedido); $('#stC span').style.opacity=H?0:1; if(H){desenhaLock(t);return}
 // ---- esboco
 WI.forEach(([id],i)=>{const k=o5(P(t,W0+i*.035,.42)),e=$('#'+id);e.style.transform=`scaleX(${k})`;e.style.opacity=k});
 const some=(id,a)=>{$(id).style.opacity=(+$(id).style.opacity)*(1-P(t,a,.12))};
 // ---- design: caixas ganham forma e cor
 const d1=s5(P(t,D+.30,.50)),d2=s5(P(t,D+.98,.34)),d3=s5(P(t,D+1.40,.32)),wa=o5(P(t,W0+.04,.45)),wb=o5(P(t,W0+.20,.45)),wc=o5(P(t,W0+.28,.45));
 let h=R([34,118,322,196],Q.foto,d1); $('#foto').style.cssText+=`;left:${h[0]}px;top:${h[1]}px;width:${h[2]}px;height:${h[3]}px;border-radius:${10*(1-d1)}px;opacity:${wa};transform:scale(${.94+.06*wa})`; $('#foto2').style.opacity=d1;
 $('#cta').style.cssText+=`;border-radius:${L(8,28,d2)}px;background:color-mix(in srgb,#1a9f56 ${d2*100}%,#d9dfe2);opacity:${wb};transform:scale(${.94+.06*wb})`;
 ['c1','c2','c3','c4'].forEach((k,i)=>{const y=o5(P(t,W0+.26+i*.05,.45));$('#'+k).style.cssText+=`;border-radius:${L(8,18,d3)}px;background:color-mix(in srgb,#f3dad6 ${d3*100}%,#dfe4e7);opacity:${y};transform:scale(${.94+.06*y})`});
 // caixa de selecao do design
 const hr=R([34,118,322,196],Q.foto,d1),mv1=s5(P(t,D+.84,.26)),mv2=s5(P(t,D+1.28,.24)),c12=[20,648,350,140]; let q=R(R(hr,Q.cta,mv1),c12,mv2); const so=o3(P(t,D+.12,.18))*(1-P(t,D+1.80,.16)); $('#sel').style.cssText=`left:${q[0]}px;top:${q[1]}px;width:${q[2]}px;height:${q[3]}px;opacity:${so}`;
 // ---- texto
 const nn=Math.floor(15*P(t,D+.34,.72)+.001),car=(on)=>on?'<i class="ca"></i>':''; $('#nome').innerHTML='Sua Confeitaria'.slice(0,nn)+car(nn>0&&nn<15); some('#w1',D+.30); const ic=o5(P(t,D+.22,.4)); $('#ic').style.transform=$('#me').style.transform=`scale(${ic})`; $('#ic').style.opacity=$('#me').style.opacity=C(ic*2); some('#w0',D+.2); some('#w2',D+.2);
 const nt=Math.floor(ti.length*P(t,Tx+.24,.80)+.001),tx=ti.slice(0,nt).split('|'); $('#ti').innerHTML=tx.join('<br>')+car(nt>0&&t<Tx+1.10); some('#w3',Tx+.20); some('#w4',Tx+.52);
 sobe('.pp',t,[Tx+.92,Tx+.99]); some('#w5',Tx+.90); some('#w6',Tx+.95); sobe('#rot',t,[Tx+1.10]); sobe('#mp',t,[Tx+1.20]); some('#w7',Tx+1.16); $$('.leg').forEach((e,i)=>{const k=o5(P(t,F+1.02+i*.08,.45)),s=e.querySelector('span');s.style.transform=`translateY(${(1-k)*122}%)`+G0(k);s.style.opacity=k<=0?0:1});
 // ---- etiquetas de codigo, uma por bloco, no ritmo do cursor vermelho
 [[6.40,1.0],[6.95,.95],[7.45,.95],[8.00,.95],[8.70,1.0]].forEach(([a,d],i)=>{const k=o5(P(t,a,.26))*(1-P(t,a+d,.18)),e=$('#k'+i);e.style.opacity=k;e.style.transform=`translateY(${(1-k)*7}px)`+G0(k)});
 // ---- publicado: o botao respira uma vez
 const pu=P(t,T.publica+.05,.75); let sh=pu>0&&pu<1?`0 0 0 ${16*o3(pu)}px rgba(26,159,86,${.34*(1-pu)})`:'none';
 // ---- toque do cliente e conversa
 const ap=P(t,T.toque-.04,.07)*(1-P(t,T.toque+.10,.16)),on=P(t,T.toque,.42); $('#cta').style.filter=`brightness(${1-.20*ap})`; $('#cta').style.boxShadow=sh; const oe=$('#onda'); oe.style.opacity=on>0&&on<1?.42*(1-on):0; oe.style.transform=`translate(-50%,-50%) scale(${.3+2.6*o3(on)})`;
 const cv=o5(P(t,T.toque+.13,.36)); $('#conv').style.transform=`translateX(${(1-cv)*392}px)`; if(cv>0)$('#site').style.transform=`translateX(${-cv*90}px)`; $$('.ft').forEach(e=>{if(cv>0)e.style.translate=`${-cv*90}px 0`;else e.style.translate='none'}); $('#stC').style.opacity=cv>.6?1:$('#stC').style.opacity; $('#stE').style.opacity=cv>.6?0:$('#stE').style.opacity;
 $('#dig').textContent=OI.slice(0,Math.floor(OI.length*P(t,T.toque+.30,.5)));
}
function desenhaLock(t){
 const k=o3(P(t,T.pousa-.06,.20)),n=o5(P(t,T.pousa-.02,.5)); $('#lock').style.opacity=.0+k; $('#nota').style.transform=`translateY(${(1-n)*-46}px) scale(${.94+.06*n})`+G0(n); $('#nota').style.opacity=C(n*1.6); $('#home').style.opacity=$('#stC').style.opacity=k;
}

// ------------------------------------------------------------------ camada de cima
const cursor=k=>`<div class="cur" id="cu_${k}"><div class="glo" style="background:radial-gradient(circle,${COR[k]} 0%,${COR[k]}66 28%,${COR[k]}00 68%)"></div><div class="cc"><svg width="58" height="63" viewBox="0 0 23 25"><path d="M2 1.500 L20.500 10.200 L12.200 12.900 L8.300 21.500 Z" fill="${COR[k]}" stroke="#fff" stroke-width="1.700" stroke-linejoin="round"/></svg><b style="background:${COR[k]}">${NOME[k]}</b></div></div>`;
const COD=[['g','<a '],['a','href'],['','='],['s','"https://wa.me/"'],['g','>'],['','\n  Pedir pelo WhatsApp\n'],['g','</a>']],NC=COD.map(x=>x[1].length).reduce((a,b)=>a+b,0);
const MSG='Oi! Vi o site de vocês.<br>Quero 20 cupcakes<br>para sábado.';
function cima(){
 return `<div id="s1" class="leg1">${ln('Quem faz com capricho','merece ser encontrado.')}</div>
 <div id="s3a" class="leg1">${ln('O cliente encontra,')}</div><div id="s3" class="leg1">${ln('gosta e já pede','pelo WhatsApp.')}</div>
 ${AG.map(cursor).join('')}
 <div id="edi"><pre id="cod"></pre><div class="ok" id="okk"><div><svg width="42" height="42" viewBox="0 0 24 24"><circle cx="12" cy="12" r="11" fill="#fff"/><path d="M7.300 12.400l3.200 3.200 6.300-6.800" fill="none" stroke="#14894a" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round"/></svg>Site publicado</div></div></div>
 <div id="bal">${MSG}<small>14:32</small></div>
 <div id="of"><div class="t" id="of1">${ln('Site profissional','por apenas')}</div><div class="t" id="of2">${ln('<span class="rs">R$</span>300')}</div><div class="t" id="of3">${ln('Rio do Sul e região')}</div></div>
 <img id="logo" src="${LOGO}">
 <div id="num"><i id="bri"></i><svg width="92" height="92" viewBox="0 0 24 24" fill="#fff"><path d="${WAP}"/></svg><div><div style="font:600 36px/40px M;letter-spacing:-.015em;opacity:.95">Chame no WhatsApp</div><div style="font:800 74px/84px M;letter-spacing:-.035em;white-space:nowrap">(87) 98824-0460</div></div></div>`}
// ponto da pagina -> tela, pela camera do quadro (tabela a 96 por segundo)
function naTela(t,x,y){const q=QUAD,i=C((t-q.t0)*q.f,0,q.h.length-1.001),a=Math.floor(i),k=i-a,h=q.h[a].map((v,j)=>L(v,q.h[a+1][j],k)),w=h[6]*x+h[7]*y+1;return[(h[0]*x+h[1]*y+h[2])/w,(h[3]*x+h[4]*y+h[5])/w,Math.hypot(h[0],h[3])]}
// trabalho de cada agente em px da pagina: [t, x, y]
const PG={
 design:[[6.45,300,250],[D+.10,356,314],[D+.30,356,314],[D+.80,384,342],[D+.86,384,342],[D+1.12,366,578],[D+1.28,366,578],[D+1.52,366,784],[D+1.95,300,742],[Tx+.9,322,716],[F+.2,318,690],[F+.9,336,622],[G+.4,342,470],[13.2,336,470]],
 texto:[[6.55,120,196],[D+.30,60,74],[D+1.08,188,76],[D+1.45,196,392],[Tx+.22,30,384],[Tx+.64,252,386],[Tx+.70,30,432],[Tx+1.04,236,432],[Tx+1.20,226,500],[Tx+1.52,176,622],[F+.8,146,640],[F+1.2,150,806],[G+.4,190,806],[13.2,186,806]],
 fotos:null,
 codigo:[[6.45,130,330],[6.95,214,330],[7.40,214,420],[7.98,214,500],[8.25,214,500],[8.72,70,690],[Tx+.5,60,700],[F+.10,60,700],[F+.56,262,374],[G-.06,262,380],[G+.42,344,556],[13.2,346,559]]};
function desenhaTp(t){
 if(ve('#s1',t<T.mesa)) sobe('#s1',t,[T.fala1a,T.fala1b],.55);
 const naMesa=t>=T.prisma+.1&&t<13.37;
 AG.forEach((k,i)=>{const e=$('#cu_'+k); if(!naMesa){e.style.visibility='hidden';return} e.style.visibility='visible';
  // nasce na cor do arco e se afasta sobre a madeira; depois acompanha o mergulho ate a pagina
  const a0=T.prisma+.16+i*.10,n=o5(P(t,a0,.70)),[bx0,by0]=ARCO[k],[mx,my]=MESA[k],fl=8*Math.sin((t-a0)*1.7+i*1.9)*n,gl=6*Math.cos((t-a0)*1.3+i*2.3)*n;
  let x=L(bx0,mx,n)+fl,y=L(by0,my,n)-44*Math.sin(Math.PI*n)+gl;
  const en=5.22+i*.05,ch=s5(P(t,en,1.22)); let pg=PG[k]?via(t,PG[k]):SEG(t);
  if(k=='fotos'&&t>F+.52){const w=s5(P(t,F+.66,.56));pg=t<F+1.30?[L(352,L(6,384,w),io(P(t,F+.52,.12))),L(300,262,io(P(t,F+.52,.12)))]:via(t,[[F+1.30,384,262],[F+1.80,322,206],[G+.6,326,214],[13.2,316,200]])}
  if(ch>0){const[a,b]=naTela(t,...pg);x=L(x,a,ch);y=L(y,b,ch)}
  const ini={design:D,texto:Tx,fotos:F,codigo:G}[k],fim={design:Tx,texto:F,fotos:G,codigo:13.0}[k],atv=o3(P(t,ini-.08,.24))*(1-io(P(t,fim-.02,.30))),emE=P(t,6.6,.3);
  const sai=io(P(t,12.98+i*.03,.24)),es=L(.24,1,n)*(1+.30*atv)*(1-.12*emE*(1-atv));
  e.style.transform=`translate(${x}px,${y+sai*30}px)`; e.querySelector('.cc').style.transform=`scale(${es}) rotate(.03deg)`; const tb=e.querySelector('b'),tw=tb.offsetWidth,dx=Math.min(0,1044-(x+(40+tw)*es))/es; tb.style.transform=`translateX(${dx}px)`; e.querySelector('.cc').style.opacity=C(n*2.2)*(1-sai)*(1-.10*emE*(1-atv)); e.querySelector('b').style.opacity=C((n-.45)*3);
  const lu=C(P(t,a0-.10,.16))*(1-P(t,a0+.28,.75)); e.querySelector('.glo').style.opacity=lu*.95; e.querySelector('.glo').style.transform=`translate(-50%,-50%) scale(${.5+.8*n})`; e.style.zIndex=atv>.02?9:3+i;});
 if(ve('#edi',t>=G&&t<T.mao)){const pe=o5(P(t,G+.26,.42)),pf=1,[x,y]=naTela(t,28,588); $('#edi').style.opacity=C(pe*1.6)*pf; $('#edi').style.transform=`translate(${x}px,${y+(1-pe)*44}px)`+G0(pe); let n=Math.floor(NC*P(t,G+.38,.44)+.001),h='';for(const[c,s]of COD){const z=s.slice(0,Math.max(0,n));n-=s.length;if(z)h+=c?`<span class="${c}">${z.replace(/</g,'&lt;')}</span>`:z} $('#cod').innerHTML=h; $('#okk').style.height=80*o5(P(t,T.publica,.34))+'px'}
 if(ve('#s3a',t>=T.mao&&t<T.sorriso)) sobe('#s3a',t,[T.fala3a],.55); if(ve('#s3',t>=T.sorriso&&t<T.pedido)) sobe('#s3',t,[T.fala3b,T.fala3c],.55);
 // mensagem: sai do celular da cliente, atravessa o corte e entra no celular da confeiteira
 if(ve('#bal',t>=T.msg&&t<T.pousa+.12)){const k=o5(P(t,T.msg,.55)),v=io(P(t,T.cai,T.pousa-T.cai)),[px,py]=naTela(99,195,330),x0=L(830,1080-84-330,k*k),y0=L(1470,1034,k),X=L(x0,px,v),Y=L(y0,py,v)-70*Math.sin(Math.PI*v),z=L(.12+.88*Math.pow(k,1.9),.30,v); const tx=1-P(v,.42,.40); $('#bal').style.color=`rgba(19,33,42,${tx})`; $('#bal small').style.opacity=tx; $('#bal').style.opacity=C(k*2.4)*(1-P(t,T.pousa-.02,.10)); $('#bal').style.transform=`translate(${X}px,${Y}px) translate(-50%,-50%) scale(${z}) rotate(${14*v}deg)`+(v>0?'':G0(k))}
 if(ve('#of',t>=T.fala4a-.05)){sobe('#of1',t,[T.fala4a,T.fala4b],.6);sobe('#of2',t,[T.valor],.72);sobe('#of3',t,[T.cidade],.62)}
 const g=o5(P(t,T.marca,.7)); $('#logo').style.opacity=C(g*1.4); $('#logo').style.transform=`translateY(${(1-g)*36}px)`+G0(g); const n=o5(P(t,T.chame-.06,.7)); $('#num').style.opacity=C(n*1.6); $('#num').style.transform=`translateY(${(1-n)*70}px)`+G0(n); const b=io(P(t,T.chame+1.35,.95)); $('#bri').style.transform=`translateX(${-420+b*1400}px) skewX(-20deg)`;
}
function mesaTxt(){return `<div id="s2" class="t">${ln('Vários agentes')}<div class="s2b">${ln('constroem o seu site','ao mesmo tempo.')}</div></div>`}
function desenhaTb(t){sobe('#s2',t,[T.fala2a,T.fala2b,T.fala2c],.6)}
function monta(){document.body.className=MODO;document.body.innerHTML=MODO=='pg'?pagina():MODO=='tb'?mesaTxt():cima()}
const draw=t=>MODO=='pg'?desenhaPg(t):MODO=='tb'?desenhaTb(t):desenhaTp(t);
