"""provar_loja_convidado: a comparacao, sem abrir o jogo"""
import copy
import struct

import provar_loja_convidado as m

LOG = "UVREF coisas minsc 1 [Boo]\nUVREF curas 10=0 100=1 150=1 custo 150\n"


def boa():
    def foto(ouro, vida, morta):
        return {"ouro": ouro, "equipe": {k: {"vida": 10 if k == 0 else vida, "morto": False, "itens": 9, "mochila": 2} for k in range(6)},
                "convidados": {"MINSC": [{"vida": 10, "morto": False, "itens": 14, "mochila": 1}], "DYNAHEIR": [{"vida": 1, "morto": morta, "itens": 0, "mochila": 0}]}}
    return copy.deepcopy({"antes": foto(20090, 80, True), "templo": foto(19940, 80, False), "ferido": foto(19940, 2, False), "dormiu": foto(19939, 3, False)})


def test_tudo_certo():
    assert m.comparar(boa(), LOG) == []


def test_cada_falha_aparece():
    for texto, muda in (("nao ressuscitou", lambda s: s["templo"]["convidados"]["DYNAHEIR"][0].update(morto=True)),
                        ("cobrar", lambda s: s["templo"].update(ouro=20090)),
                        ("por igual", lambda s: s["dormiu"]["equipe"][5].update(vida=2)),
                        ("nao foi alugado", lambda s: s["dormiu"].update(ouro=19940))):
        s = boa()
        muda(s)
        assert any(texto in x for x in m.comparar(s, LOG)), texto
    assert any("mochila do Minsc" in x for x in m.comparar(boa(), LOG.replace("minsc 1", "minsc 5")))


def test_uma_parada_para_cada_save():
    p = " ".join(m.passos())
    assert all(f"saves:{n},{i} " in p + " " for i, n in enumerate(m.PARADAS, 1))


def test_a_magia_que_fere_tira_a_cura_que_o_descanso_lancaria():
    b = m.fere()
    assert len(b) == 0x9A + 48 * 2 and struct.unpack_from("<H", b, 0x72 + 0x1E)[0] == 2
    assert struct.unpack_from("<Hxxi", b, 0x9A) == (12, m.VIDA)
    tira = b[0x9A + 48:]
    assert struct.unpack_from("<HB", tira) == (172, 1) and tira[12] == 1 and tira[18] == 100 and tira[20:28] == b"UVBK01\0\0"
