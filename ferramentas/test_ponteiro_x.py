import ponteiro_x as P


def test_a_cor_volta_do_multiplicado_e_o_vazio_fica_vazio():
    im = P.imagem(2, 1, [0x80400000, 0])
    assert im.getpixel((0, 0)) == (127, 0, 0, 128) and im.getpixel((1, 0))[3] == 0


def test_sem_foto_e_uso_errado():
    assert P.main([]) == 2 and P.main(["/nao/existe.png"]) == 2
