# Mapa do Alto Vale (malha municipal do IBGE) em camadas: base e um recorte por municipio
import json,math,numpy as np,cv2,os
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G=json.load(open(S+'/mapa/regiao.geojson')); NM=json.load(open(S+'/mapa/nomes.json'))
P=[]; 
for f in G['features']:
    g=f['geometry']; polys=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]; P.append((str(f['properties']['codarea']),[np.array(r[0],float) for r in polys]))
al=np.concatenate([q for _,ps in P for q in ps]); lat0=al[:,1].mean(); kx=math.cos(math.radians(lat0)); mn=al.min(0); mx=al.max(0); w=(mx[0]-mn[0])*kx; h=mx[1]-mn[1]; N=1500; m=60; k=(N-2*m)/max(w,h); W=int(w*k+2*m); H=int(h*k+2*m)
xy=lambda q:np.stack([(q[:,0]-mn[0])*kx*k+m,(mx[1]-q[:,1])*k+m],1)
SS=2; meta={'W':W,'H':H,'mun':{}}
def mask(ps,grow=0):
    a=np.zeros((H*SS,W*SS),np.uint8)
    for q in ps: cv2.fillPoly(a,[np.round(xy(q)*SS*16).astype(np.int32)],255,cv2.LINE_AA,4)
    if grow: a=cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*grow+1,)*2))
    return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
tot=np.zeros((H,W),np.uint8); lin=np.zeros((H*SS,W*SS),np.uint8)
for c,ps in P:
    a=mask(ps); tot=np.maximum(tot,a)
    for q in ps: cv2.polylines(lin,[np.round(xy(q)*SS*16).astype(np.int32)],True,255,4,cv2.LINE_AA,4)
    y,x=np.nonzero(a>127); x0,x1,y0,y1=x.min()-3,x.max()+4,y.min()-3,y.max()+4; dt=cv2.distanceTransform((a>127).astype(np.uint8),cv2.DIST_L2,5); py,px=np.unravel_index(np.argmax(dt),dt.shape)
    crop=a[y0:y1,x0:x1]; er=cv2.distanceTransform((crop>127).astype(np.uint8),cv2.DIST_L2,5); edge=np.clip(1-(er-1)/7,0,1)*(crop/255.); im=np.zeros(crop.shape+(4,),np.uint8); im[...,:3]=np.clip(205+50*edge,0,255)[...,None]; im[...,3]=crop; cv2.imwrite(f'{S}/film/tex/mun_{c}.png',im)
    meta['mun'][c]=dict(n=NM[c],box=[int(x0),int(y0),int(x1),int(y1)],c=[float(px),float(py)],r=float(dt.max()))
tot=cv2.morphologyEx(tot,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); lin=cv2.resize(lin,(W,H),interpolation=cv2.INTER_AREA)
b=np.zeros((H,W,4),np.uint8); L=lin[...,None]/255.; base=np.array([58,42,18.]); ln=np.array([150,128,62.]); b[...,:3]=np.clip(base*(1-L)+ln*L,0,255); b[...,3]=tot; cv2.imwrite(S+'/film/tex/mapa.png',b)
s=np.zeros((H,W,4),np.uint8); s[...,:3]=255; s[...,3]=tot; cv2.imwrite(S+'/film/tex/mapa_sil.png',s)
json.dump(meta,open(S+'/film/tex/mapa.json','w'),ensure_ascii=False); print(W,H,len(P),[ (v['n'],[round(z) for z in v['c']]) for v in meta['mun'].values() if v['n'] in('Rio do Sul','Taió','Ituporanga','Ibirama')])
