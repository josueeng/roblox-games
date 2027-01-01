# roda o programa que está em cada descrição, com respostas de exemplo, e mostra a saída
import re,subprocess as sp,sys
P='/tmp/claude-0/s/656662862081/scratchpad/prof/entrega/'
E={1:['',],2:['',],3:['Juninho\n2\n'],4:['9\n','10\n'],5:['']}
for n in range(1,6):
    t=open(P+f'aula-{n}-titulo-e-descricao.txt').read(); m=re.search(r'digita[^\n]*:\n(.+?)\n\n',t,re.S|re.I); c=m[1]
    for e in E[n]: r=sp.run([sys.executable,'-c',c],input=e,capture_output=True,text=True); print(n,repr(e),'->',repr(r.stdout),r.stderr[-200:])
