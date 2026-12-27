import copy

from PIL import Image

import provar_vitoria_hjollder as h


def boa(caso):
    x = lambda a, **g: {"area": a, "equipe": 5, "cinco": dict.fromkeys("abcde", a), "globais": g, "hjollder": "ID2109"}  # noqa: E731
    return {"casa": x("ID2109"), "norte": x(h.CASOS[caso][1] or "ID2109"), "taverna": x("ID1006", murder_alarm=0)}


def test_julgar():
    fim = "UVREF fim"
    for caso in h.CASOS:
        assert h.julgar(caso, boa(caso), fim) == []
    b = boa("novo")
    assert h.julgar("novo", {}, fim)[0].startswith("SEM PROVA") and "interface" in h.julgar("novo", b, "")[0]
    for muda, diz in ((lambda x: x["casa"].update(area="ID9100"), "esperava ID2109"), (lambda x: x["norte"]["cinco"].update(a="ID2109"), "para tras"), (lambda x: x["casa"].update(hjollder=None), "Hjollder"),
                      (lambda x: x["taverna"]["globais"].update(murder_alarm=1), "hostil"), (lambda x: x["norte"]["cinco"].pop("a"), "4 convidados")):
        y = copy.deepcopy(b)
        muda(y)
        assert any(diz in z for z in h.julgar("novo", y, fim)), diz


def test_a_situacao_entra_no_roteiro_da_partida():
    x = h.lua("conhecido")
    assert 'SetGlobal("SPRITE_IS_DEADEVERARD","GLOBAL",1)' in x and "ID1105" in x and 'StartDialogNoSet(Player1)' in x


def test_a_foto_acusa_a_barra_que_sumiu(tmp_path):
    for n, cor in (("carregou", 90), ("casa", 90), ("norte", 0)):
        Image.new("RGB", (1280, 720), (cor,) * 3).save(tmp_path / f"{n}.png")
    assert h.sem_barra(tmp_path) == ["norte"] and "presa" in h.julgar("novo", boa("novo"), "UVREF fim", ["norte"])[0]


def test_com_o_mod_a_conversa_leva_a_taverna_e_de_volta():
    x = {n: {"area": a, "equipe": 6, "cinco": dict.fromkeys("abcde", a), "globais": {}, "hjollder": "ID2109"} for n, a in zip(h.PARADAS, ("ID2109", "ID1006", "ID2109"))}
    log = "UVREF responde taverna de Luth UVREF OUVIU ^0xfffcdd85Hjollder^- ^0xffbed7d7Eu espero aqui. UVREF disse ainda nao 2 UVREF OUVIU A este ano não se volta. UVREF responde De volta a Kuldahar. UVREF fim"
    assert h.julgar("fim", x, log, mod=True) == [] == h.julgar("novo", x, log + " " + h.FALTA, mod=True)
    assert any("apareceu para quem" in w for w in h.julgar("fim", x, log + " " + h.FALTA, mod=True)) and any("nao apareceu" in w for w in h.julgar("novo", x, log, mod=True))
    assert any("resposta nova" in w for w in h.julgar("fim", x, "UVREF fim", mod=True))
    assert "taverna de Luth" in h.lua("fim", True) and "OUVIU" in h.lua("fim", True) and "taverna de Luth" not in h.lua("novo") and "foto:narra" in h.passos(True) and "foto:narra" not in h.passos()
