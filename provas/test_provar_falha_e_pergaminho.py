import sys

import pytest

import provar_falha_e_pergaminho as p

sys.path.insert(0, str(p.EET))
pg = pytest.importorskip("provar_gestos")


def test_leitura_troca_item_e_magia_e_fica_com_duas_direcoes():
    out, passos, ls = p.leitura(pg, "scrl56", "sppr401")
    t = "\n".join(x for _, x in out)
    assert t.count('UseItem("scrl56"') == 2 and "scrl67" not in t and "WIZARD_ARMOR" not in t and 'ForceSpellRES("sppr401"' in t
    assert [l[0][:-1] for l in ls] == ["perg0", "perg1", "mem"]
    assert "perg2" not in t + passos and "perg3" not in t + passos and "foto:perg17" in passos and "foto:mem7" in passos and passos.endswith("log:UVREF.fim")
    assert t.count("uvLog('perg") == 2 and "'mem 0.'" in t and "'fim'" in t and 'GiveItemCreate("scrl56"' in t


def test_julgar_leitura():
    do, some, mem = "9 1 conjura do pergaminho, acao 113", "20 1 some o pergaminho, acao 0", "40 1 conjura, acao 113"
    assert p.julgar_leitura([do, some, do, some, mem])[0] == 0
    assert p.julgar_leitura([do, some, do, mem])[0] == 1
    assert p.julgar_leitura([do, some, do, some])[0] == 1
    assert p.julgar_leitura(["entrou"])[0] == 2


def test_julgar_falha():
    certo = ["5 1 oficio furta", "9 1 oficio furta animal"]
    assert p.julgar_falha(certo, [])[0] == 0
    assert p.julgar_falha(certo[:1], [])[0] == 1
    assert p.julgar_falha(certo, ["carteira -1"])[0] == 2


def test_preparar_falha_zera_a_punga_e_endurece_a_vitima(monkeypatch):
    for n in ("gente", "pericias", "oficio"):
        monkeypatch.setattr(pg, n, getattr(pg, n))
    monkeypatch.setattr(pg, "OFICIOS", dict(pg.OFICIOS))
    monkeypatch.setattr(pg, "gente", lambda l: {"a.cre": bytes(0x80)})
    p.preparar_falha(pg)
    assert pg.gente(None)["a.cre"][0x6A] == 200 and pg.pericias(bytes(0x80), "falha")[0x6A] == 0
    assert [x[0] for x in pg.OFICIOS["falha"][1]] == ["pes", "bic"]
    assert "PickPockets" in "".join(x for _, x in pg.oficio("falha")[0])


def test_brilhos_uma_leitura_por_brilho_e_juiz():
    itens = {9: ("aa", "ma"), 14: ("bb", "mb")}
    out, passos, ls = p.brilhos(pg, itens)
    t = "\n".join(x for _, x in out)
    assert t.count("UseItem(") == 2 and 'UseItem("aa"' in t and 'GiveItemCreate("bb"' in t
    assert [l[0] for l in ls] == ["br9x0", "br14x0"] and "log:UVREF.br14x.0[.]" in passos and passos.endswith("log:UVREF.fim")
    do = "9 1 conjura do pergaminho, acao 113"
    assert [p.julgar_brilhos([do] * n, 2)[0] for n in (2, 1, 0)] == [0, 1, 2]


def test_parte_desconhecida_nao_abre_jogo():
    assert p.main(["copia", "destino", "falha,outra"]) == 2


def test_pergaminho_sem_habilidade_nao_derruba_a_busca():
    vazio = bytearray(0x72)
    vazio[:4], vazio[0x1C] = b"ITM ", 11
    leitor = type("L", (), {"nomes": lambda s, e: ["vazio"], "ler": lambda s, n, e: bytes(vazio)})()
    assert p.de_cada_brilho(leitor) == {}
