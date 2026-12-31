# diz que instrumentos e sons aparecem num áudio (AST treinado no AudioSet, BSD-3). uso: que_som.py a.wav ...
import sys,warnings; warnings.filterwarnings('ignore'); import torch,librosa,numpy as np
torch.set_num_threads(3); torch.set_grad_enabled(False)
from transformers import ASTForAudioClassification, ASTFeatureExtractor
D='/tmp/claude-0/s/656662862081/scratchpad/prof/baixado/ast'; m=ASTForAudioClassification.from_pretrained(D).eval(); fe=ASTFeatureExtractor.from_pretrained(D); N=m.config.id2label
for f in sys.argv[1:]:
    y,_=librosa.load(f,sr=16000,mono=True,duration=60); P=[]
    for a in range(0,max(1,len(y)-80000),160000): P.append(torch.sigmoid(m(**fe(y[a:a+160000],sampling_rate=16000,return_tensors='pt')).logits[0]).numpy())
    p=np.mean(P,0); i=np.argsort(-p)[:14]; print(f.split('/')[-1],' | '.join('%s %.2f'%(N[k],p[k]) for k in i)); q={v:k for k,v in N.items()}; print('   voz cantada',' '.join('%s %.3f'%(z,p[q[z]]) for z in ('Singing','Speech','Vocal music','Accordion','Triangle','Bass drum','Harmonica') if z in q))
