# render final retomavel: render.py parte total  -> quadros/NNNN.png (1080x1920). Cada parte pega quadros intercalados, com 1 thread de render por processo.
# render.py lista 10,20,30 parte total -> so esses quadros
import sys,os,time; LI=sys.argv[1]=='lista'; P,T_=(int(sys.argv[3]),int(sys.argv[4])) if LI else (int(sys.argv[1]),int(sys.argv[2])); from film import *
os.makedirs('quadros',exist_ok=True); q0=time.time(); n=0
SPP={'prisma':4,'equipe':4,'regiao':2,'final':2}; FILA=[int(x) for x in sys.argv[2].split(',')][P::T_] if LI else range(P,NF,T_)
for i in FILA:
    o='quadros/%04d.png'%i
    if os.path.exists(o): continue
    c=cena(i/30)[0]; im=quadro(i,1080,1920,K=16,spp=SPP.get(c,3),threads=1); cv2.imwrite(o+'.tmp.png',cv2.cvtColor(to8(im),cv2.COLOR_RGB2BGR),[cv2.IMWRITE_PNG_COMPRESSION,1]); os.replace(o+'.tmp.png',o); n+=1
print('PARTE',P,'ok',n,'quadros em %.0fs'%(time.time()-q0),flush=True)
