# recorte da mao direita da cliente (SAM 2.1 tiny, Apache 2.0): um passe por quadro, dedos da outra mao como pontos negativos
import os,sys,numpy as np,torch
from PIL import Image
torch.set_num_threads(int(os.environ.get('T','1'))); torch.set_grad_enabled(False)
from transformers import Sam2Model
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; m=Sam2Model.from_pretrained(D+'sam').eval()
MD,SD=torch.tensor([.485,.456,.406])[:,None,None],torch.tensor([.229,.224,.225])[:,None,None]; X0,Y0,W=600,56,1024
P=eval(open('pontos.txt').read()); ks=sorted(P)
def em(k,P,ks):
    a=max([q for q in ks if q<=k],default=ks[0]); b=min([q for q in ks if q>=k],default=ks[-1]); w=0 if a==b else (k-a)/(b-a); return [((1-w)*np.array(p)+w*np.array(q)).tolist() for p,q in zip(P[a],P[b])]
def passa(x,pos,neg):
    p=[[a-X0,b-Y0] for a,b in pos+neg]; o=m(pixel_values=x[None],input_points=torch.tensor([[p]]).float(),input_labels=torch.tensor([[[1]*len(pos)+[0]*len(neg)]]),multimask_output=False)
    s=torch.nn.functional.interpolate(o.pred_masks[0].float(),size=(W,W),mode='bilinear',align_corners=False)[0,0]; return torch.sigmoid(s).numpy(),float(o.iou_scores.ravel()[0])
for k in [int(x) for x in sys.argv[1:]]:
    i=np.asarray(Image.open(f'b/{k:04d}.jpg').convert('RGB'))[Y0:Y0+W,X0:X0+W]; x=(torch.tensor(i.copy()).permute(2,0,1).float()/255-MD)/SD
    pos=em(k,P,ks)[1:]; neg=[(940,560),(1000,300),(760,700),(1450,900),(1330,560),(1275,738) if k<149 else (1290,712)]
    if k<=138: neg.append((1210,838))
    a,n=passa(x,pos,neg); Image.fromarray((a*255).astype('u1')).save(f'm_{k:04d}.png'); print(k,'nota %.3f'%n,int((a>.5).sum()),flush=True)
print('RECORTE_OK')
