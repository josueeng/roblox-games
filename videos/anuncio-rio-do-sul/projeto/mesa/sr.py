# super-resolucao 4x (Real-ESRGAN general x4v3, BSD-3) em blocos: sr.py entrada.npy saida.npy  (float 0..1, sRGB, RGB)
import sys,numpy as np,torch,torch.nn as nn,os
torch.set_num_threads(int(os.environ.get('T','2'))); torch.set_grad_enabled(False)
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
class Net(nn.Module):
    def __init__(s,nf=64,nc=32,up=4):
        super().__init__(); L=[nn.Conv2d(3,nf,3,1,1),nn.PReLU(nf)]
        for _ in range(nc): L+=[nn.Conv2d(nf,nf,3,1,1),nn.PReLU(nf)]
        L+=[nn.Conv2d(nf,3*up*up,3,1,1)]; s.body=nn.ModuleList(L); s.u=nn.PixelShuffle(up); s.up=up
    def forward(s,x):
        o=x
        for m in s.body: o=m(o)
        return s.u(o)+nn.functional.interpolate(x,scale_factor=s.up,mode='nearest')
def pesos(w):   # mistura dos dois modelos: w = forca da limpeza de ruido
    a=torch.load(S+'sr/realesr-general-x4v3.pth',map_location='cpu')['params']; b=torch.load(S+'sr/realesr-general-wdn-x4v3.pth',map_location='cpu')['params']; return {k:w*a[k]+(1-w)*b[k] for k in a}
n=Net(); n.load_state_dict(pesos(float(os.environ.get('DN','.5')))); n.eval()
x=np.load(sys.argv[1]).astype('f4'); h,w=x.shape[:2]; B,P=256,12; o=np.zeros((h*4,w*4,3),'f4'); X=np.pad(x,((P,P),(P,P),(0,0)),mode='reflect')
for y in range(0,h,B):
    for z in range(0,w,B):
        yb,zb=min(y+B,h),min(z+B,w); t=torch.tensor(X[y:yb+2*P,z:zb+2*P].transpose(2,0,1)[None].copy()); r=n(t)[0].numpy().transpose(1,2,0); o[y*4:yb*4,z*4:zb*4]=r[P*4:-P*4,P*4:-P*4]
np.save(sys.argv[2],np.clip(o,0,1).astype('f2')); print('SR_OK',o.shape)
