"""provar_ida_ao_vale.py: o que a comparação cobra dos cinco, sem abrir o jogo"""
import copy
import struct
import shutil
import subprocess
from pathlib import Path

import pytest
import provar_ida_ao_vale as t

LUG = {"antes": "BG1001", "chegada": "ID1006", "volta": "BG1001"}
DONO = {"Player1": {}, "UVT0": {"UVFAM": 1, "UVFAMPV": 6}, "UVT1": {"UVFAM": 2, "UVFAMPV": 6}}


def cena(area, mochila=False):
    um = lambda itens=(): {"area": area, "ea": 3, "vida": 12, "con": 10, "itens": list(itens)}  # noqa: E731
    fora = {"MINSC": um(["SW2H01"]), "Dynaheir": um(["STAF01"]), "FAMPSD_": um(), "uvfam1": um(), "uvfam2": um([t.MARCA]), "KIVAN2": {**um(), "ea": 128}}
    if mochila:
        fora["uvfam1"]["area"] = ""
    return {"fora": fora, "equipe": {q: {"vida": 40, "con": 15, "itens": ["UVFCAT_1"] if mochila and q == "UVT0" else []} for q in DONO}}


def caso(mochila=False):
    return {k: cena(a, mochila) for k, a in LUG.items()}, {k: copy.deepcopy(DONO) for k in LUG}, {k: [] for k in LUG}


def test_tudo_igual_passa():
    for m in (False, True):
        g, q, b = caso(m)
        assert t.comparar(g, LUG, q, b, m) == []


def test_cada_falta_aparece():
    def muda(f, mochila=False):
        g, q, b = caso(mochila)
        f(g, q)
        return t.comparar(g, LUG, q, b, mochila)
    for f, trecho in ((lambda g, q: g["chegada"]["fora"]["MINSC"].update(area="BG1001"), "MINSC não está"), (lambda g, q: g["volta"]["fora"].pop("uvfam2"), "UVFAM2 não está"),
                      (lambda g, q: g["volta"]["fora"]["Dynaheir"].update(ea=128), "DYNAHEIR não está"), (lambda g, q: g["volta"]["fora"]["uvfam2"].update(itens=[]), "UVFAM2 itens"),
                      (lambda g, q: g["volta"]["fora"]["uvfam1"].update(vida=6), "UVFAM1 tinha"), (lambda g, q: g["volta"]["equipe"]["UVT0"].update(vida=34), "UVT0 vida"),
                      (lambda g, q: q["volta"]["UVT0"].pop("UVFAM"), "donos guardam")):
        r = muda(f)
        assert len(r) == 1 and trecho in r[0], (trecho, r)
    r = muda(lambda g, q: g["chegada"]["equipe"]["UVT0"].update(itens=[]), True)
    assert len(r) == 1 and "não está na mochila" in r[0]


def test_sem_prova_quando_os_cinco_nao_sairam():
    for f, mochila in ((lambda g: g["antes"]["fora"].pop("MINSC"), False), (lambda g: g["antes"]["fora"].pop("uvfam1"), False), (lambda g: g["antes"]["equipe"]["UVT0"].update(itens=[]), True)):
        g, q, b = caso(mochila)
        f(g)
        assert t.comparar(g, LUG, q, b, mochila)[0].startswith("SEM PROVA")


def test_passos_esperam_as_fases_certas():
    rota = t.vi.ROTAS[False]
    fs, ps = [x for _ms, x in t.fases(rota)], " ".join(t.passos(rota))
    onde = {n: next(i for i, x in enumerate(fs, 1) if q in x) for n, q in (("viaja", "MoveToArea('BG1001')"), ("fala", '"Chapter","GLOBAL",7'), ("sossega", "sossega"), ("cena", "IDTOEET"))}
    salva = [i for i, x in enumerate(fs, 1) if "SaveGame" in x]
    assert salva == [onde["fala"] - 1, onde["fala"] + 1, onde["cena"] + 1] and onde["cena"] == onde["sossega"] + 1
    marcos = [f"fase.{salva[0]}[", "saves:antes", f"pula:UVREF.fase.{salva[1]}[", "saves:chegada", f"pula:UVREF.fase.{onde['sossega']}[", f"log:UVREF.fase.{onde['cena']}[", f"log:UVREF.fase.{salva[2]}[", "saves:volta"]
    assert [ps.index(x) for x in marcos] == sorted(ps.index(x) for x in marcos)
    assert "pula:" not in ps[ps.index(marcos[5]):]  # nenhum Escape da cena de volta em diante


def test_locais_le_o_efeito_da_ficha():
    b = bytearray(0x2D4 + 264)
    struct.pack_into("<II", b, 0x2C4, 0x2D4, 1)
    struct.pack_into("<I", b, 0x2D4 + 8, 187)
    struct.pack_into("<i", b, 0x2D4 + 0x14, 6)
    b[0x2D4 + 0xA0:0x2D4 + 0xA7] = b"UVFAMPV"
    assert t.locais(bytes(b)) == {"UVFAMPV": 6}


def test_capitulo_so_muda_depois_de_virarem_convidados():
    fs = [x for _ms, x in t.fases(t.vi.ROTAS[True])]
    vira = next(i for i, x in enumerate(fs) if "AddFamiliar" in x)
    assert [i for i, x in enumerate(fs) if '"Chapter"' in x][0] == vira + 1


def test_deixados_nao_podem_estar_com_a_equipe():
    g, q, b = caso()
    assert t.comparar(g, LUG, q, b, deixados=True)[0].startswith("SEM PROVA")
    for k in LUG:
        for n in ("MINSC", "Dynaheir"):
            g[k]["fora"][n]["area"] = "BG2600"
    assert t.comparar(g, LUG, q, b, deixados=True) == []


def test_o_mago_so_surge_depois_de_salvar():
    for rota in t.vi.ROTAS.values():
        fs = [x for _ms, x in t.fases(rota)]
        cap = [(i, int(x.split('"GLOBAL",')[1].split(")")[0])) for i, x in enumerate(fs) if '"Chapter"' in x]
        salva = next(i for i, x in enumerate(fs) if "SaveGame" in x)
        assert [n for _i, n in cap] == [rota["capitulo"] - 1, rota["capitulo"]] and cap[0][0] < salva < cap[1][0] and "StartDialog" not in " ".join(fs)


def test_escape_so_onde_foi_pedido():
    rota = t.vi.ROTAS[False]
    normal, ida, volta = (" ".join(t.passos(rota, escape=x)) for x in ("", "ida", "volta"))
    abre, e = t.v.ABRE.count("tecla:Escape"), "tecla:Escape"  # o menu de abertura já usa Escape
    assert normal.count(e) == abre and ida.count(e) == abre + 20 and volta.count(e) == abre + 25
    assert ida.index("saves:antes") < ida.rindex(e) < ida.index("foto:chegada") and "saves:chegada" in volta[:volta.rindex(e)]


def test_pulsos_diz_se_a_interface_sumiu_e_voltou():
    v, a, b = "UVREF vivo\n", "sGlobalName=UVVOLTOU1,m_nValue=1\n", "sGlobalName=UVVOLTAS1,m_nValue=1\n"
    assert [t.pulsos(x, 1) for x in (v, a + v + b, a + b + v, a + b, a)] == [None, "ficou", "sumiu e voltou", "sumiu", "sumiu"]


def test_desarmados_os_itens_vao_para_o_bau_e_o_parado_nao_perde_nada():
    def g(convidado, parado=("BOW03",)):
        return {"fora": {n: {"area": "BG1001", "ea": t.FAMILIAR, "vida": 9, "itens": list(convidado)} for n in t.dois.DOIS} | {"Khalid": {"area": "BG1001", "ea": 128, "vida": 9, "itens": list(parado)}}}

    cheio = {("BG1001.ARE", "IWD_Container"): ["SW2H11", "SW2H11", "PLAT01"]}
    gente = {"antes": g(["SW2H11"]), "chegada": g([]), "volta": g([])}
    baus = {"antes": {}, "chegada": cheio, "volta": cheio}
    assert t.no_bau(gente, baus, "BG1001") == []
    assert t.no_bau({**gente, "antes": g(["SW2H11", "MISC84"])}, baus, "BG1001") == []  # o Bubu fica com o Minsc
    assert "faltam no baú" in t.no_bau(gente, {**baus, "volta": {}}, "BG1001")[0]
    assert "não é convidado" in t.no_bau({**gente, "chegada": g([], [])}, baus, "BG1001")[0]
    assert t.no_bau({**gente, "antes": g([])}, baus, "BG1001")[0].startswith("SEM PROVA")


def test_recruta_a_despedida_e_o_retorno():
    assert t.recrutou([True, False, True]) == [] and t.recrutou([False, True]) == []
    assert "não entra mais" in t.recrutou([True, False])[0]
    assert t.recrutou([True, True])[0].startswith("SEM PROVA") and t.recrutou([])[0].startswith("SEM PROVA")
    rota = t.vi.ROTAS[False]
    a, b = t.fases(rota), t.fases(rota, recruta="volta")
    assert len(b) == len(a) + 5 and b[-1] == a[-1] and f"log:UVREF.fase.{len(b)}[.]" in t.passos(rota, recruta="volta") and f"log:UVREF.fase.{len(a)}[.]" == t.passos(rota)[-1]
    c = t.fases(rota, recruta="antes")
    assert len(c) == 7 and rota["cena"] not in str(c) and c[2:6] == t.RECRUTA and "log:UVREF.fase.7[.]" == t.passos(rota, recruta="antes")[-1]


def test_sumiu_depois_da_volta():
    def log(vivos, ate):
        return "UVVOLTOU1,m_nValue=1\n" + "".join(f"Name=UVQGIRO,m_nValue={1015 + 15 * s}\n" + ("UVREF vivo\n" if s < vivos else "") for s in range(ate))
    assert t.sumiu_depois(log(40, 40), 1) == 0 and t.sumiu_depois(log(36, 40), 1) == 0
    assert t.sumiu_depois(log(7, 60), 1) == 53 and t.sumiu_depois("nada", 1) == 0
    assert t.sumiu_depois(log(0, 40), 1) == 39 and t.pulsos(log(0, 40), 1) == "sumiu" and t.sumiu_depois("UVVOLTOU1,m_nValue=1", 1) == 1  # nunca mais foi vista


def test_pausa_depois_da_volta():
    rota = t.vi.ROTAS[False]
    f, p = t.fases(rota, recruta="pausa"), t.passos(rota, recruta="pausa")
    assert "KIVAN\",LeaveParty" not in str(f) and sum("TogglePauseGame" in x for _, x in f) == 4 and p[-1] == f"log:UVREF.fase.{len(f)}[.]"


@pytest.mark.skipif(not (Path.home() / "Jogos/_prova-pccand/chitin.key").exists(), reason="precisa do jogo")
def test_so_cobra_a_frase_que_ainda_existe():
    assert t.cobradas(Path.home() / "Jogos/_prova-pccand", ["Só completei", "frase que nunca existiu"]) == ["Só completei"]


def test_aceite_novo_do_luth():
    """29/12: o mod do Luth trocou a conversa inteira; as frases velhas sumiram e duas viagens certas saiam SEM PROVA"""
    sim = "INFO: LUA: UVREF responde ^0xff3345d91^-: ^0xff212effSe já aconteceu, então eu já fui.^-"
    nao = "INFO: LUA: UVREF responde ^0xff3345d91^-: ^0xff212effDesta vez não, Luth.^-"
    dito_por_outro = "INFO: Conte comigo."
    novas = list(t.ACEITA)
    assert t.aceitou(sim, novas)
    assert not t.aceitou(nao + "\n" + dito_por_outro, novas)
    assert not t.aceitou(sim, []), "frase que nao existe na copia nao vale"


def test_so_salva_a_volta_depois_que_o_jogo_a_acaba():
    """30/12, leva 16: o save caiu antes de o BG1001 tirar o IDIMBLTZ e a prova reprovou cinco pessoas. Roda o Lua de verdade, com relogio de mentira"""
    lua = shutil.which("lua") or shutil.which("luajit") or pytest.skip("sem Lua no PC")
    for n, cheia in ((1, False), (2, True)):
        salva = [x for _, x in t.fases(t.vi.ROTAS[cheia]) if "uvLimpa" in x]
        assert len(salva) == 1 and f"UVVOLTOU{n}'" in salva[0] and salva[0].index("uvLimpa") < salva[0].index("SaveGame")
    for quando, espera in ((5000, "9000"), (10**9, "60000 avisou")):
        prog = f"""hora, uvN, avisou = 0, 2, ''
function Infinity_GetClockTicks() return hora end
function Infinity_GetScriptVarInt(v) assert(v == 'UVVOLTOU1') return hora >= {quando} and 1 or 0 end
function uvLog(x) avisou = ' avisou' end
function fase() {t.VOLTOU % 1} salvou = true end
while not salvou do uvN = 3 fase() if not salvou then assert(uvN == 2) hora = hora + 1000 end end
io.write(hora, avisou)"""
        assert subprocess.run([lua, "-e", prog], capture_output=True, text=True).stdout.replace(".0", "") == espera
