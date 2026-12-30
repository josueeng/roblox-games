import os
import json
P='v2/g5_s1.wav'; PT="O seu próximo cliente está procurando agora. Ele vai encontrar você? Vários agentes constroem o seu site. Ao mesmo tempo."
L=["O seu próximo cliente está procurando agora. Ele vai encontrar você?","Vários agentes constroem o seu site. Ao mesmo tempo.","Um no design. Um no texto. Um nas fotos. Um no código.","E um só objetivo: levar o cliente até o seu WhatsApp.","Site profissional, para Rio do Sul e região, por apenas trezentos reais.","Mandacódex. Chame no WhatsApp e peça o seu."]
J=[]
for s in (1,2,3):
    for i,t in enumerate(L,1): J.append(dict(n=f'l{i}_s{s}',t=t,seed=100*s+i,steps=14,reference_wav_path=P,prompt_wav_path=P,prompt_text=PT))
json.dump(J,open('j4.json','w'),ensure_ascii=False); print(len(J))
