# Mostra a capa como o Facebook corta: celular 16:9, celular 2,4:1 e computador 2,7:1, com a foto de perfil por cima. uso: simula_pagina.py capa.png perfil.png saida.jpg [nome]
import sys
from PIL import Image, ImageDraw, ImageFont
import os; FT=os.path.dirname(os.path.abspath(__file__))+'/fontes'
def sans(t):
    for p in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        try: return ImageFont.truetype(p,t)
        except OSError: pass
    return ImageFont.load_default(t)
def faixa(c,prop):   # recorte do meio, largura inteira
    h=c.width/prop; y=(c.height-h)/2; return c.crop((0,round(y),c.width,round(y+h)))
def circulo(p,d,aro):
    k=4; q=p.convert('RGB').resize((d*k,d*k),Image.LANCZOS); m=Image.new('L',(d*k,d*k),0); ImageDraw.Draw(m).ellipse((0,0,d*k-1,d*k-1),fill=255); D=d+2*aro
    o=Image.new('RGBA',(D*k,D*k),(0,0,0,0)); ImageDraw.Draw(o).ellipse((0,0,D*k-1,D*k-1),fill=(255,255,255,255)); o.paste(q,(aro*k,aro*k),m); return o.resize((D,D),Image.LANCZOS)
def tela(c,p,larg,prop,av,sobra,x,nome,resto):   # sobra: quanto a foto entra na capa (px da tela)
    f=faixa(c,prop); h=round(larg/prop); f=f.convert('RGB').resize((larg,h),Image.LANCZOS); T=Image.new('RGB',(larg,h+resto),(255,255,255)); T.paste(f,(0,0)); a=circulo(p,av,max(3,av//36)); T.paste(a,(x,h-sobra),a)
    d=ImageDraw.Draw(T); pc=larg>1500; xn=x+a.width+22 if pc else x+4; yn=h+26 if pc else h-sobra+a.height+16
    d.text((xn,yn),nome,font=sans(46 if pc else 48),fill=(15,15,15)); d.text((xn,yn+62),'0 seguidores',font=sans(28 if pc else 30),fill=(110,110,110)); return T
def tudo(c,p,nome='professor birutin'):
    A=tela(c,p,1080,16/9,400,210,42,nome,420); B=tela(c,p,1080,2.4,400,110,42,nome,500); C=tela(c,p,1900,2.7,336,76,60,nome,300)
    W=1080*2+60; S=Image.new('RGB',(W,max(A.height,B.height)+C.height+150),(205,208,214)); d=ImageDraw.Draw(S); f=sans(28)
    d.text((10,8),'celular, 16:9 (foto cobrindo bastante)',font=f,fill=(20,20,20)); S.paste(A,(0,46)); d.text((1150,8),'celular, 2,4:1',font=f,fill=(20,20,20)); S.paste(B,(1140,46)); y=max(A.height,B.height)+70; d.text((10,y),'computador, 2,7:1',font=f,fill=(20,20,20)); S.paste(C,(160,y+40)); return S
if __name__=='__main__':
    tudo(Image.open(sys.argv[1]),Image.open(sys.argv[2]),*(sys.argv[4:5])).save(sys.argv[3],quality=88); print('ok',sys.argv[3])
