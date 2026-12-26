"""P166: o conferidor acusa quem some, se repete, muda de ficha, fica na equipe depois de dispensado ou nao entra? E o sorteio repete com a semente e cobre todos? Sem jogo."""
import copy
import random
import shutil
import subprocess

import provar_estresse_recrutas as pe
import pytest

GENTE = [f"P{i}" for i in range(8)]
PLANO = [[("entra", ["P6"], 0), ("sai", ["P7"], 0), ("vaivem", ["P5"], 0)]]


def pessoa(q):
    return {"fixo": {k: b"x" for k in pe.FIXOS}, "itens": ["sw1h01"], "retratos": {f"{q}s", f"{q}l"}, "xp": 0, "estado": 0}


def save(dentro):
    nomes = [q.lower() for q in GENTE]
    return {"equipe": ["none", *dentro], "todos": {q: [("equipe" if q in dentro else "BG2700", pessoa(q))] for q in nomes}, "sujo": False, "hora": 1}


def partida():
    return [save([]), save(["p0", "p1", "p6"])]


def test_partida_certa_nao_acusa():
    assert pe.conferir(partida(), PLANO, GENTE, {}) == []


def troca(s, q, novo):
    s[1]["todos"][q] = novo


@pytest.mark.parametrize("estraga, diz", [
    (lambda s: s[1]["todos"].pop("p3"), "p3 SUMIU (estava em BG2700)"),
    (lambda s: s[1]["todos"]["p3"].append(("BG2700.ARE", pessoa("p3"))), "p3 existe 2 vezes, eram 1"),
    (lambda s: s[1]["equipe"].append("p0"), "p0 tem 2 lugares na equipe"),
    (lambda s: s[1]["equipe"].extend(["a", "b", "c"]), "7 pessoas na equipe"),
    (lambda s: s[1]["equipe"].remove("p6"), "p6 foi chamado e nao esta na equipe"),
    (lambda s: s[1]["equipe"].append("p7"), "p7 foi dispensado e continua na equipe"),
    (lambda s: s[1]["todos"]["p2"][0][1]["fixo"].update(kit=b"y"), "p2 mudou kit"),
    (lambda s: s[1]["todos"]["p2"][0][1]["itens"].clear(), "p2 itens: faltam ['sw1h01']"),
    (lambda s: s[0]["todos"].pop("p3"), "chegada: p3 nao veio"),
])
def test_acusa(estraga, diz):
    s = copy.deepcopy(partida())
    estraga(s)
    assert any(diz in x for x in pe.conferir(s, PLANO, GENTE, {})), pe.conferir(s, PLANO, GENTE, {})


def test_quem_saiu_pela_tela_nao_e_cobrado():
    s = partida()
    s[1]["equipe"].remove("p6")
    assert pe.conferir(s, PLANO, GENTE, {0: ["p6s"]}) == []


def test_quem_ja_era_dois_na_chegada_continua_dois():
    s = partida()
    for x in s:
        x["todos"]["p3"].append(("BG2600.ARE", pessoa("p3")))
    assert pe.conferir(s, PLANO, GENTE, {}) == []
    s[1]["todos"]["p3"].pop()
    assert any("p3 existe 1 vezes, eram 2" in x for x in pe.conferir(s, PLANO, GENTE, {}))


def test_marca_do_bloco_no_save():
    def gam(*pares):
        return bytes(0x38) + (0x40).to_bytes(4, "little") + len(pares).to_bytes(4, "little") + b"".join(n.encode().ljust(0x28, b"\0") + x.to_bytes(4, "little") + bytes(40) for n, x in pares)
    assert pe.bloco_do(gam(("CHAPTER", 9), ("UVBLOCO", 3))) == 3 and pe.bloco_do(gam(("CHAPTER", 9))) == 0


def test_dois_juntos_nao_se_cobram():
    assert pe.ultimas([("entra", ["a"], 0), ("dois", ["a", "b"], 0), ("sai", ["c"], 0)]) == {"a": None, "b": None, "c": "sai"}


def test_tirados_por_bloco():
    assert pe.ler_tirados(["chegada", "tirou 9.0 KIVANS", "bloco0", "tirou 30.0 XANS", "tirou 30.1 AJANTISMAJANTISL", "bloco1"]) == {0: ["kivans"], 1: ["xans", "ajantism"]}


def test_sorteio_repete_e_cobre():
    nomes = [f"n{i}" for i in range(47)]
    um, dois = (pe.repartir(random.Random(5), nomes) for _ in range(2))
    assert um == dois and set().union(*um.values()) == set(nomes) and all(len(z) == len(set(z)) == pe.POR_PARTIDA for z in um.values())
    planos = [pe.sortear(random.Random(s), um["bg1"]) for s in range(40)]
    assert all(len(b) == pe.ORDENS for x in planos for b in x)
    assert {o for x in planos for b in x for o, _, _ in b} == {"entra", "dois", "vaivem", "retratos", "sai"}


def test_ordem_que_a_prova_pulou_nao_e_cobrada_so_naquele_bloco():
    s = partida()
    s[1]["equipe"].append("p7")
    assert any("p7 foi dispensado" in x for x in pe.conferir(s, PLANO, GENTE, {}, pe.ler_puladas(["bloco0", "dispensada sai p7"])))
    assert pe.conferir(s, PLANO, GENTE, {}, pe.ler_puladas(["dispensada sai p7", "bloco0"])) == []


def test_a_proxima_ordem_espera_a_pessoa_entrar_e_quem_nao_obedece_perde_a_ordem(tmp_path):
    luajit = shutil.which("luajit")
    if not luajit:
        pytest.skip("sem luajit")
    (tmp_path / "t.lua").write_text("""
equipe, sobra, janela, log, mandou, uvN, uvQ, uvDito = {}, 0, false, {}, {}, 10, 0, 0
game = {GetCharacterOverflowCount = function() return sobra end}
function Infinity_GetClockTicks() return 1000 end
function Infinity_IsMenuOnStack() return janela end
function uvLog(t) log[#log + 1] = t end
function uvA(t) mandou[#mandou + 1] = t end
function Infinity_GetNumCharacters() return 1 + #equipe end
function Infinity_GetPortraitTooltip(i) return i == 0 and 'Abdel\\n12/12' or equipe[i] end
""" + pe.AJUDA + """
local quem = {anomen = {'Anomen'}}
uvEspera(quem) assert(uvN == 9)                                             -- nem entrou nem ha janela: a fase volta
equipe = {'^0xffd0aeb7Anomen^-\\n8/8'} uvN = 10 uvEspera(quem) assert(uvN == 10 and #log == 0)
equipe, sobra, janela = {}, 1, true uvEspera(quem) assert(uvN == 10)     -- a janela abriu por causa dele: segue
sobra, janela = 0, false for _ = 1, 40 do uvN = 10 uvEspera(quem) assert(uvN == 9) end
uvN = 10 uvEspera(quem) assert(uvN == 10 and log[1]:find('^nao atendeu anomen %(equipe: ') and mandou[1]:find('ClearActions'))
""")
    subprocess.run([luajit, tmp_path / "t.lua"], check=True)
    assert pe.ler_puladas(["bloco0", "nao atendeu Anomen (equipe: Aerie, , , , )"]) == {1: {"anomen"}}
