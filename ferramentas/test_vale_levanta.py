import vale_levanta as v

OB = '0 0 0 0 0 0 0 %d 0 0 0 0 ""OB\n'


def tr(t, a=0, nao=0, valor=0, s="", quem=0):
    return f'TR\n{t} {a} {nao} {valor} 0 "{s}" "" OB\n' + OB % quem + "TR\n"


def escreve(quem, valor, por=0):
    return "AC\n157OB\n" + OB % por + "OB\n" + OB % (1 if por else quem) + "OB\n" + OB % 0 + f'{valor} 0 0 0 0"" "" AC\n'


def bcs(*blocos):
    return ("SC\n" + "".join("CR\nCO\n" + "".join(c) + "CO\nRS\nRE\n100" + "".join(a) + "RE\nRS\nCR\n" for c, a in blocos) + "SC\n").encode()


PE = tr(16439, 0xFC0, 1, quem=22)
POUPA = tr(16413, 236, 1, quem=22)


def test_o_bloco_do_jogo_reprova_pelos_dois_motivos():
    assert v.ruins(bcs(([tr(16413, 0, 1, quem=22)], [escreve(22, 0)]))) == [(1, 2, "corre com ele morto"), (1, 2, "apaga o 236 da Bodil")]


def test_o_certo_passa_e_a_guarda_de_outra_pessoa_nao_serve():
    assert v.ruins(bcs(([PE, POUPA], [escreve(22, 0)]))) == []
    assert v.ruins(bcs(([PE, POUPA], [escreve(23, 0)]))) != []


def test_devolver_o_236_pede_so_estar_de_pe_e_a_entrega_unica_passa():
    assert v.ruins(bcs(([PE], [escreve(22, 236, por=22)]))) == []
    assert v.ruins(bcs(([], [escreve(22, 236, por=22)]))) == [(1, 2, "corre com ele morto")]
    assert v.ruins(bcs(([tr(16399, 0, 0, 0, "LOCALSUVPODER", 0)], [escreve(22, 236, por=22)]))) == []


def test_o_bloco_desligado_nao_conta():
    assert v.ruins(bcs(([tr(16399, -1, 0, 0, "GLOBALUV_VALE_LEVANTA")], [escreve(22, 0)]))) == []
