# recebe imagens pela entrada padrao, faz a media dos subquadros e grava um arquivo por quadro (iguais viram referencia)
import sys,struct,json,os,cv2,numpy as np
cv2.setNumThreads(1); out,modo=sys.argv[1],sys.argv[2]; os.makedirs(out,exist_ok=True); e=sys.stdin.buffer; ult=None; ac=None; k=0
def le(n):
    b=b''
    while len(b)<n:
        c=e.read(n-len(b))
        if not c: return None
        b+=c
    return b
while True:
    h=le(8)
    if h is None: break
    a,b=struct.unpack('<II',h); m=json.loads(le(a)); i=cv2.imdecode(np.frombuffer(le(b),'u1'),-1)
    if modo=='pg': i=i[...,:3].astype('f4')
    else: i=i.astype('f4'); i[...,:3]*=i[...,3:]/255
    ac=i if m['j']==0 else ac+i
    if m['j']==m['n']-1:
        r=(ac/m['n']+.5).astype('u1'); f=f"{out}/{m['q']:04d}"
        if modo=='pg': cv2.imwrite(f+'.jpg',r,[cv2.IMWRITE_JPEG_QUALITY,94,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
        else: cv2.imwrite(f+'.png',r,[cv2.IMWRITE_PNG_COMPRESSION,6])
        k+=1
print('ACUMULA_OK',k)
