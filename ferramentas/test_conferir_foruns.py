import conferir_foruns as f

VAZIO = '0 0 0 0 0 0 0 0 0 0 0 0 ""OB\n'


def acao(n, alvo=0, fim='0 0 0 0 0"" "" '):
    return f'AC\n{n}OB\n{VAZIO}OB\n0 0 0 0 0 0 0 {alvo} 0 0 0 0 ""OB\nOB\n{VAZIO}{fim}AC\n'


def roteiro(*acoes):
    return ("SC\nCR\nCO\nCO\nRS\nRE\n100" + "".join(acoes) + "RE\nRS\nCR\nSC\n").encode()


def presa(*acoes):
    return any(f.cena_presa(ids, x) for ids, x in f.blocos(roteiro(*acoes)))


def test_cena_que_mata_e_nao_termina():
    assert presa(acao(121), acao(131, 21))
    assert not presa(acao(121), acao(131, 21), acao(122))
    assert not presa(acao(131, 21))          # morte fora de cena
    assert not presa(acao(121), acao(131, 22))  # so o 2o da equipe


def test_licenca():
    fecha = acao(30, fim='2 0 0 0 0"GLOBALBribedCowled" "" ')
    assert f.fecha_licenca(fecha) and not f.fecha_licenca(fecha.replace("2 0 0 0 0\"", "0 0 0 0 0\""))


def test_ordem_e_repetidos():
    assert f.fora_de_ordem('EscapeArea()\nSetGlobal("UBGorjeCC","GLOBAL",1)', "UBGorjeCC")
    assert not f.fora_de_ordem('SetGlobal("UBGorjeCC","GLOBAL",1)\nEscapeArea()', "UBGorjeCC")
    assert f.repetidos("IDS\n5 Fogo\n5 Gelo") and not f.repetidos("IDS\n5 Soul eater\n5 Soul_Eater")


def test_cena_que_recomeca():  # 26/12: 56 vezes seguidas em 2 minutos, e a tela de fim nunca abriu
    def volta(t):
        return any(f.recomeca(ids, x) for ids, x in f.blocos(t))
    cena = roteiro(acao(121), acao(131, 21), acao(122))
    assert volta(cena) and not volta(cena.replace(b"CO\nCO", b"CO\nTR\n16439 2 0 1 0 \nCO"))
    assert not volta(roteiro(acao(121), acao(116), acao(131, 21), acao(122)))
