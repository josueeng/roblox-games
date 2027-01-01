# Onde está o rosto em cada foto (pixels da imagem 768x1360): corte = quadrado que fala (x, y, lado); rosto = (centro x, centro y, meia altura); topo = até onde a parede de cima é limpa
PLACAS = {
 'sp_hook': dict(corte=(55, 165, 680), rosto=(395, 590, 205), topo=160, segura=[(30, 905), (30, 700), (110, 656), (190, 636), (240, 632), (286, 644), (312, 688), (328, 752), (344, 806), (440, 832), (440, 905)]),   # segura: a mão apontada perto da lente fica a da foto
 'sp_base': dict(corte=(142, 212, 478), rosto=(388, 490, 145), topo=160),
}
PLACAS['sp_lado'] = dict(corte=(149, 208, 482), rosto=(386, 495, 145), topo=165)
PLACAS['sp_dedo'] = dict(corte=(88, 272, 556), rosto=(398, 545, 148), topo=165)
PLACAS['sp_riso'] = dict(corte=(138, 198, 490), rosto=(383, 488, 150), topo=160)
PLACAS['sp_testa'] = dict(corte=(160, 232, 505), rosto=(412, 545, 145), topo=165)
PLACAS['jn1'] = dict(corte=(222, 352, 376), rosto=(411, 545, 108), topo=0, zoom=1.2)
PLACAS['jn_susto'] = dict(corte=(204, 335, 414), rosto=(411, 548, 118), topo=0, zoom=1.2, segura=[(150, 690), (212, 670), (285, 662), (302, 700), (334, 742), (378, 740), (396, 775), (396, 960), (150, 960)])
PLACAS['jn_triste'] = dict(corte=(210, 350, 390), rosto=(406, 547, 113), topo=0, zoom=1.2)
PLACAS['jumento'] = dict(corte=(200, 560, 400), rosto=(400, 750, 170), topo=150)
PLACAS['sp_lata'] = dict(corte=(28, 238, 604), rosto=(416, 530, 143), topo=165)   # a lata e a mão entram inteiras no corte: mexem junto com ele
PLACAS['sp_cad'] = dict(corte=(158, 208, 480), rosto=(399, 490, 142), topo=165)
PLACAS['sp_lata']['cheio'] = [(129, 472), (150, 468.5), (180, 467), (212, 467.5), (245, 470), (275, 476), (297, 484), (298, 490), (294, 560), (291, 630), (288, 694), (286, 699), (262, 701), (225, 701), (190, 699), (150, 696), (125, 691), (123, 686), (126, 620), (128, 540)]
PLACAS['sp_lata']['justo'] = True
PLACAS['lata'] = dict(corte=(100, 500, 500), rosto=(388, 716, 200), rotulo=(388, 788, 330, 200, 34), boca=(388, 611.5, 174, 10))   # lata de perto: onde se escreve o nome e onde fica a boca
for _p in ('sp_cad', 'sp_dedo', 'sp_riso'): PLACAS[_p]['justo'] = True   # capa: recorte sem preencher os vãos entre braço e corpo
