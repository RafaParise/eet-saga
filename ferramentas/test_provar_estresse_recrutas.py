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


def test_o_par_sai_junto_e_so_ele():
    s = partida()
    s[1]["equipe"].remove("p6")
    assert pe.conferir(s, PLANO, GENTE, {0: ["p1s"]}, levado={"p6": {"p1"}}) == []  # tiraram o p1, e a despedida dele leva o p6
    assert any("p6 foi chamado" in x for x in pe.conferir(s, PLANO, GENTE, {0: ["p1s"]}))
    assert any("p6 foi chamado" in x for x in pe.conferir(s, PLANO, GENTE, {}, levado={"p6": {"p1"}}))  # ninguem tirou o par


def test_le_o_par_do_dialogo():
    class L:
        def nomes(self, _): return ["jaheip", "jaheirj", "minscp"]
        def ler(self, n, _): return b'ActionOverride("Khalid",LeaveParty())' if n == "jaheip" else b'ActionOverride("Minsc",LeaveParty())' if n == "jaheirj" else b'ActionOverride("Khalid",JoinParty())'
    assert pe.pares(L(), ["jaheira", "khalid", "minsc"]) == {"khalid": {"jaheira"}}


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


def test_quem_voltou_pela_conversa_nao_e_defeito_e_quem_nao_saiu_e():
    linhas = ["ordem sai P7", "saiu P7", "bloco0", "ordem entra P1", "ordem sai P7", "nao saiu P7", "bloco1"]
    ordens, sairam = pe.ler_ordens(linhas, 2)
    assert ordens == [[("sai", ["P7"], 0)], [("entra", ["P1"], 0), ("sai", ["P7"], 0)]] and sairam == {0: {"p7"}, 1: set()}
    s = [save([]), save(["p7"]), save(["p1", "p7"])]
    assert pe.conferir(s, ordens, GENTE, {}, {}, sairam) == ["bloco1: p7 foi dispensado e continua na equipe"]


def test_so_o_item_que_o_script_da_pessoa_tira_pode_faltar():
    cre, bcs = bytearray(0x2D4), b'RE\n100AC\n169OB\n0 0 0 ""OB\nOB\n0 0 0 ""OB\nOB\n0 0 0 ""OB\n0 0 0 0 0"monhp1" "" AC\nAC\n30OB\n0 ""OB\n0 0 0 0 0"GLOBALoutro" "" AC\n'
    cre[0x248:0x250] = b"sharteel"
    l = type("L", (), {"ler": lambda self, n, tipo: bytes(cre) if tipo == "cre" else bcs})()
    assert pe.tira_sozinho(l, "sharte") == {"monhp1"}
    s = partida()
    s[0]["todos"]["p2"] = [("BG2700", {**pessoa("p2"), "itens": ["monhp1", "sw1h01"]})]
    assert pe.conferir(s, PLANO, GENTE, {}, proprios={"p2": {"monhp1"}}) == []
    assert any("p2 itens: faltam ['monhp1']" in x for x in pe.conferir(s, PLANO, GENTE, {}))
    s[1]["todos"]["p2"] = [("BG2700", {**pessoa("p2"), "itens": []})]
    assert any("p2 itens: faltam ['sw1h01']" in x for x in pe.conferir(s, PLANO, GENTE, {}, proprios={"p2": {"monhp1"}}))


def test_a_ordem_vai_para_quem_ela_serve(tmp_path):
    luajit = shutil.which("luajit")
    if not luajit:
        pytest.skip("sem luajit")
    (tmp_path / "t.lua").write_text("""
equipe, log, mandou, uvN, uvQ, uvDito = {'Yoshimo'}, {}, {}, 10, 0, 0
game = {GetCharacterOverflowCount = function() return 0 end}
agora, lido = 1000, {}
function Infinity_GetClockTicks() return agora end
function uvLe(n) return lido[n] or 0 end
function Infinity_IsMenuOnStack() return false end
function uvLog(t) log[#log + 1] = t end
function uvA(t) mandou[#mandou + 1] = t end
function Infinity_GetNumCharacters() return 1 + #equipe end
function Infinity_GetPortraitTooltip(i) return i == 0 and 'Abdel' or equipe[i] end
""" + pe.AJUDA + """
local function g(n, x) return {nome = n, nomes = {x}, vem = function() uvLog('veio ' .. n) end} end
uvGente = {g('yoshimo', 'Yoshimo'), g('neera', 'Neera'), g('coran', 'Coran')}
uvChama('dois', {'yoshimo', 'neera'})  -- o Yoshimo ja entrou pela conversa: vai a Neera, e a segunda ordem nao a repete
assert(table.concat(log, '|') == 'ordem dois neera|veio neera|ordem dois coran|veio coran')
assert(#mandou == 2 and mandou[1]:find('neera",SetGlobal%("UVLneera","GLOBAL",1') and mandou[2]:find('coran",SetGlobal%("UVLcoran","GLOBAL",2'))
lido = {UVLneera = 1}  -- a Coran ainda anda para casa: nada de entrar (Haer'Dalis e Anomen, 25/12)
assert(uvAnda(true) and uvN == 9) uvN = 10
lido.UVLcoran = 2
assert(not uvAnda(true) and uvN == 10 and #mandou == 4)  -- responderam: traz de novo e pergunta outra vez
assert(uvAnda(false)) uvN = 10
lido = {UVLneera = 3, UVLcoran = 4} assert(not uvAnda(false))
uvPede(uvGente[2]) lido = {UVLcoran = 4} agora = 30000 assert(not uvAnda(false) and log[#log] == 'nao parou neera')
log = {1, 2, 3, 4} agora, uvN, mandou = 1000, 10, {}
equipe = {'Yoshimo', 'Neera'} uvJunta(false)  -- a Neera entrou sozinha entre uma fase e outra
assert(log[5] == 'dispensada entra neera' and #mandou == 1 and mandou[1]:find('coran",JoinParty'))
uvManda('coran') assert(log[6] == 'ordem sai yoshimo' and mandou[2]:find('yoshimo",LeaveParty'))
uvEsperaSair() assert(uvN == 9 and #log == 6)
equipe = {'Neera'} uvN = 10 uvEsperaSair() assert(uvN == 10 and log[7] == 'saiu yoshimo')
uvEsperaSair() assert(#log == 7)
equipe = {} uvManda('coran') assert(log[8] == 'dispensada sai coran') uvEsperaSair() assert(#log == 8)
-- saiu, e a conversa o trouxe de volta antes de a fase seguinte rodar: visto fora DURANTE a conversa vale; conversa com ele ainda dentro nao
worldNPCDialogText, worldPlayerDialogChoices, worldScreen = 'Rasaad: de volta?', {}, {StepDialog = function() end}
equipe = {'Yoshimo'} uvManda('yoshimo') agora = 5000 uvFala() uvEsperaSair() assert(uvN == 9 and log[#log] ~= 'saiu yoshimo') uvN = 10
equipe = {} agora = 6000 uvFala() equipe = {'Yoshimo'} uvEsperaSair() assert(uvN == 10 and log[#log] == 'saiu yoshimo')
uvManda('yoshimo') uvEsperaSair() assert(uvN == 9)  -- o visto de uma ordem nao serve para a seguinte
""")
    subprocess.run([luajit, tmp_path / "t.lua"], check=True)


def test_item_critico_pode_ir_para_o_protagonista_mas_nao_sumir():
    """a bag02_ da Neera, no BG2 de 25/12: o motor entrega ao protagonista o item critico de quem sai da equipe"""
    s = partida()
    for x in s:
        x["todos"]["none"] = [("equipe", pessoa("none"))]
    s[0]["todos"]["p2"][0][1]["itens"].append("bag02_")
    assert any("faltam ['bag02_']" in x for x in pe.conferir(s, PLANO, GENTE, {}, criticos={"bag02_"}))
    s[1]["todos"]["none"][0][1]["itens"].append("bag02_")
    assert pe.conferir(s, PLANO, GENTE, {}, criticos={"bag02_"}) == []
    assert any("faltam ['bag02_']" in x for x in pe.conferir(s, PLANO, GENTE, {}))


def test_o_que_a_hexxat_larga_ao_virar_nevoa_so_vale_se_estiver_no_chao():
    """SoD de 25/12: sem a capa, de dia, ela queima, vira nevoa e o hexxat.bcs do jogo original manda largar tudo"""
    s = partida()
    s[1]["todos"]["p2"][0][1]["itens"][:] = []
    s[1]["chao"] = pe.collections.Counter(["sw1h01"])
    falta = "p2 itens: faltam ['sw1h01']"
    assert any(falta in x for x in pe.conferir(s, PLANO, GENTE, {}))  # no chao, mas ela nao virou nevoa
    for x in s:
        x["todos"]["p2"][0][1]["itens"].append("ohhexam4")
    assert pe.conferir(s, PLANO, GENTE, {}) == []
    s[0]["chao"] = pe.collections.Counter(["sw1h01"])  # ja estava no chao: nao e o dela
    assert any(falta in x for x in pe.conferir(s, PLANO, GENTE, {}))


def test_quem_morreu_larga_os_itens_no_chao_e_so_no_chao():
    """SoD de 25/12: o Valygar recusado vira inimigo (conversa original) e matou o Rasaad e o Xzar"""
    s = partida()
    morto = s[1]["todos"]["p2"][0][1]
    morto["itens"][:], morto["estado"] = [], 0x800
    assert any("p2 itens: faltam ['sw1h01']" in x for x in pe.conferir(s, PLANO, GENTE, {}))  # morto, mas o item sumiu de vez
    s[1]["chao"] = pe.collections.Counter(["sw1h01"])
    assert pe.conferir(s, PLANO, GENTE, {}) == []
    morto["estado"] = 0x80  # pedra nao larga nada
    assert any("p2 itens" in x for x in pe.conferir(s, PLANO, GENTE, {}))


def test_a_passagem_troca_o_roteiro_antes_da_viagem():
    class L:
        def ler(self, nome, _):
            return b"SC" if nome in ("mazz25", "hexxa25") else b""
    rot = {q: pe.roteiro_novo(L(), q) for q in ("mazzy", "corwin")}
    assert pe.roteiro_novo(L(), "hexxat") == {"OVERRIDE": "hexxa25"}
    assert rot["mazzy"] == {"OVERRIDE": "mazz25"} and set(rot["corwin"].values()) == {""} and len(rot["corwin"]) == 5
    gente = {"mazzy": "mazzy8", "corwin": "corwin7"}
    antes = pe.passagem(gente, {"mazzy"}, [(1, 2), (3, 4)], rot)
    fs = [x for _, x in pe.fases("AR5500", [(0, 0), (1, 1), (2, 2)], gente, [], {"mazzy"}, set(), {q: [q] for q in gente}, antes=antes)]
    acha = lambda z: next(i for i, x in enumerate(fs) if z in x.split("uvGente = ")[0] + x.split("} uvC:")[-1])  # noqa: E731
    assert acha("MakeGlobal()") < acha('ChangeAIScript("",CLASS)') < acha("uvLog('passagem')") < acha("MoveToArea('AR5500')") < acha('MoveGlobal("AR5500","corwin"')
    assert sum("CreateCreature" in x for x in fs) == 1  # quem nasceu na passagem nao nasce de novo na chegada
    sem = [x for _, x in pe.fases("AR5500", [(0, 0), (1, 1), (2, 2)], gente, [], {"mazzy"}, set(), {q: [q] for q in gente})]
    assert not any("ChangeAIScript" in x for x in sem) and any("CreateCreature('corwin7')" in x for x in sem)


def test_cala_ao_chegar_e_nunca_depois():
    """Queda da Neera (26/12): a ordem de calar ia tarde, a quem ja tinha recusado e estava saindo, e o save logo depois derrubava o jogo"""
    gente, postos = {"neera": "neera7", "nalia": "nalia8"}, [(0, 0), (1, 1), (2, 2)]
    fs = [x for _, x in pe.fases("AR1000", postos, gente, [], {"nalia"}, set(), {q: [q] for q in gente})]
    for q, chega in (("neera", "CreateCreature('neera7')"), ("nalia", 'MoveGlobal("AR1000","nalia"')):
        com = [i for i, x in enumerate(fs) if f'ActionOverride("{q}",SetNumTimesTalkedTo(1))' in x]
        assert len(com) == 1 and chega in fs[com[0]].split("uvGente = ")[0]
        assert fs[com[0]].index(chega) < fs[com[0]].index("SetNumTimesTalkedTo")
    antes = pe.passagem(gente, {"nalia"}, postos[1:], {q: {} for q in gente})
    fs = [x for _, x in pe.fases("AR1000", postos, gente, [], {"nalia"}, set(), {q: [q] for q in gente}, antes=antes)]
    vai = next(i for i, x in enumerate(fs) if "uvC:MoveToArea('AR1000')" in x)
    assert not any("SetNumTimesTalkedTo" in x for x in fs[vai:])


def test_quem_nao_parou_de_ir_embora_perde_a_ordem_de_entrar(tmp_path):
    """27/12/2026, iwd1: o Cernd ia embora, a prova desistiu de esperar e mandou entrar mesmo assim; ele ganhou a vaga ja sem mapa e o jogo caiu em CGameSprite::Select"""
    luajit = shutil.which("luajit")
    if not luajit:
        pytest.skip("sem luajit")
    (tmp_path / "t.lua").write_text("""
relogio, log, mandou, lido, uvN, uvQ, uvDito = 1000, {}, {}, {}, 10, 0, 0
game = {GetCharacterOverflowCount = function() return 0 end}
function Infinity_GetClockTicks() return relogio end
function Infinity_IsMenuOnStack() return false end
function Infinity_GetNumCharacters() return 1 end
function Infinity_GetPortraitTooltip() return 'Abdel\\n12/12' end
function uvLe(n) return lido[n] or 0 end
function uvLog(t) log[#log + 1] = t end
function uvA(t) mandou[#mandou + 1] = t end
""" + pe.AJUDA + """
function entrou(nome) for _, t in ipairs(mandou) do if t == 'ActionOverride("' .. nome .. '",JoinParty())' then return true end end return false end
local function nada() end
uvGente = {{nome = 'cernd', nomes = {'Cernd'}, vem = nada}, {nome = 'viconia', nomes = {'Viconia'}, vem = nada}}
uvChama('dois', {'cernd', 'viconia'})
lido.UVLviconia = 99                                        -- a Viconia respondeu; o Cernd nao
assert(uvAnda(true)) relogio = relogio + 20001 assert(not uvAnda(true)) uvAnda(false)
uvJunta(true)
assert(entrou('viconia') and not entrou('cernd'))
for _, t in ipairs(mandou) do assert(not t:find('cernd",LeaveParty')) end
assert(table.concat(log, '|'):find('dispensada entra cernd', 1, true) and not uvDaVez().cernd and uvDaVez().viconia)
mandou, lido.UVLcernd = {}, 99                              -- na ordem seguinte ele ja parou: volta a valer
uvChama('entra', {'cernd'}) assert(not uvAnda(true)) uvJunta(false) assert(entrou('cernd') and uvDaVez().cernd)
""")
    subprocess.run([luajit, tmp_path / "t.lua"], check=True)
    assert "cernd" in pe.ler_puladas(["bloco0", "dispensada entra cernd"])[1]


def test_quem_voltou_nao_e_tirado_de_novo_na_mesma_ordem(tmp_path):
    """ToB, semente 166 (01/01/2027): a Mazzy so tinha a resposta "fique", voltava, e a mesma vaga a tirava outra vez, 38 vezes"""
    luajit = shutil.which("luajit")
    if not luajit:
        pytest.skip("sem luajit")
    pega = pe.AJUDA[pe.AJUDA.index("function uvPega"):pe.AJUDA.index("uvPresas, uvTirou")]
    (tmp_path / "t.lua").write_text("""
uvTirei, uvN = {}, 152
local gente, sel, aberta, saiu = {'TIAX', 'SCHAEL', 'VALYGA', 'YESLIC', 'DYNAHE', 'MAZZY'}, nil, true, {}
function uvLog() end
function Infinity_GetClockTicks() return 0 end
function Infinity_IsMenuOnStack() return aberta end
worldScreen = {
  GetPickPartyPortrait = function(_, i) return gente[i + 1] or '' end,
  IsPickPartyDoneButtonClickable = function() return #gente <= 5 end,
  OnPickPartyPortraitButtonClick = function(_, i) sel = i + 1 end,
  RemoveCharacterFromParty = function() saiu[#saiu + 1] = table.remove(gente, sel) end,
  OnPickPartyDoneButtonClick = function() aberta = false end}
""" + pega + """
uvPega(5)
assert(saiu[1] == 'MAZZY' and #saiu == 1, 'a primeira vez segue a vaga do plano')
gente[#gente + 1], aberta = 'MAZZY', true   -- ela so pode ficar: volta e a janela reabre
uvPega(5)
assert(#saiu == 2 and saiu[2] ~= 'MAZZY', 'tirou a Mazzy de novo')
gente[#gente + 1], aberta, uvN = 'AERIE', true, 160
uvPega(4)
assert(saiu[3] == 'MAZZY', 'em outra ordem ela pode sair: saiu ' .. saiu[3])
for _ = 1, 8 do gente[#gente + 1], aberta = saiu[#saiu], true uvPega(4) end   -- todos voltaram: ainda tira alguem
assert(#saiu == 11)
"""
    , encoding="utf-8")
    subprocess.run([luajit, tmp_path / "t.lua"], check=True)


def test_troca_so_a_campanha_do_save():
    gam = b"GAMEV2.0" + bytes(0x84) + b"WORLDMAP" + b"SOA".ljust(8, b"\0") + b"resto"
    novo = pe.na_campanha(gam, "TOB")
    assert novo[0x94:0x9C] == b"TOB\0\0\0\0\0" and len(novo) == len(gam)
    assert novo[:0x94] == gam[:0x94] and novo[0x9C:] == gam[0x9C:]
    with pytest.raises(AssertionError):
        pe.na_campanha(gam[:0x8C] + b"OUTROMAP" + gam[0x94:], "TOB")
