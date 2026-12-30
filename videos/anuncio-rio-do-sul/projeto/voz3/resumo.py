import sys,json
for l in sys.stdin:
    if not l.startswith('{'): continue
    d=json.loads(l); print('%-10s mos %.2f PQ %.2f CE %.2f conf %.2f | %4.1fs f0 %3d mel %.1f amp %4.1f sil/s %.1f %s | %s'%(d['n'],d['mos'],d['PQ'],d['CE'],d['conf'],d['dur'],d['f0'],d['mel'],d['amp'],d['sil_s'],d['pausas'],d['tx']))
