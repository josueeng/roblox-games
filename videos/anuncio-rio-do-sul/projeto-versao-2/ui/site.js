// pecas do site da confeitaria, usadas em todas as cenas
const ICO={
 menu:'<svg width="25" height="25" viewBox="0 0 24 24" fill="none" stroke="#3a0d19" stroke-width="2" stroke-linecap="round"><path d="M4 8h16M4 16h16"/></svg>',
 bolo:'<svg width="25" height="25" viewBox="0 0 24 24" fill="none" stroke="#c4213f" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M20 21v-8a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8"/><path d="M4 16s.5-1 2-1 2.500 2 4 2 2.500-2 4-2 2.500 2 4 2 2-1 2-1"/><path d="M2 21h20"/><path d="M7 8v3"/><path d="M12 8v3"/><path d="M17 8v3"/><path d="M7 4h.01"/><path d="M12 4h.01"/><path d="M17 4h.01"/></svg>',
 zap:s=>`<svg width="${s}" height="${s}" viewBox="0 0 24 24" fill="#fff"><path d="${WAP}"/></svg>`};
const CX={topo:[0,0,390,58],foto:[0,58,390,236],h1:[20,312,350,94],p:[20,414,350,46],cta:[20,474,350,56],h2:[20,566,350,34],c1:[20,612,169,196],c2:[201,612,169,196],c3:[20,826,169,196],c4:[201,826,169,196],faixa:[0,1054,390,250],pe:[0,1304,390,196]};
const FT={c1:['bolo','Bolos de festa','58% 30%'],c2:['cup','Cupcakes','60% 62%'],c3:['conf','Doces finos','56% 40%'],c4:['bisc','Biscoitos','42% 50%']};
const cx=(k,inner,cls='',st='')=>`<div class="ab ${cls}" data-k="${k}" style="left:${CX[k][0]}px;top:${CX[k][1]}px;width:${CX[k][2]}px;height:${CX[k][3]}px;${st}">${inner}</div>`;
function siteHTML(){
 let h='';
 h+=cx('topo',`<div class="topo" style="width:390px"><span class="i" data-p="ico">${ICO.bolo}</span><span class="marca" data-p="marca" style="margin-left:9px">Sua Confeitaria</span><span class="i" data-p="menu" style="margin-left:auto;height:25px">${ICO.menu}</span></div>`);
 h+=cx('foto',`<img src="${FOTO}hero.jpg" style="object-position:72% 40%">`,'foto','overflow:hidden;background:#f1ddd8');
 h+=cx('h1',`<h1><span data-l="0">Bolos e doces</span><br><span data-l="1">feitos no dia.</span></h1>`);
 h+=cx('p',`<p>Encomendas para festas e datas especiais em Rio do Sul e região.</p>`);
 h+=cx('cta',`<span data-p="ctat" style="display:flex;align-items:center;gap:10px">${ICO.zap(25)}Pedir pelo WhatsApp</span>`,'cta');
 h+=cx('h2',`<h2>Mais pedidos</h2>`);
 for(const k of ['c1','c2','c3','c4']) h+=cx(k,`<div class="card" data-p="img" style="height:164px"><img src="${FOTO}${FT[k][0]}.jpg" style="object-position:${FT[k][2]}"></div><div class="leg" style="margin-top:9px">${FT[k][1]}</div>`);
 h+=cx('faixa',`<img src="${FOTO}mesa.jpg" style="object-position:42% 50%">`,'foto','overflow:hidden');
 h+=cx('pe',`<h2 style="color:#fff;margin:26px 0 8px 20px">Encomende hoje</h2><p style="color:#f3d5d9;margin:0 20px">Retirada na loja ou entrega em Rio do Sul e região.</p>`,'','background:#7d1530');
 return `<div class="site">${h}</div>`;
}
