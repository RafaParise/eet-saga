import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_cena_chegada as c  # noqa: E402

JOGO = Path.home() / "Jogos/_prova-p169"
S = f"INFO: x={c.SABE}\n"
VIVO = "UVREF vivo 1\nUVREF vivo 2\n"


def test_sumiu_so_quando_a_conversa_acabou_e_a_vez_nao_foi_anotada():
    boa = S + VIVO + "UVREF volta 1\n"
    assert c.julgar(boa + S + VIVO + "UVREF volta 2\n", 2) == (False, 2, 0)
    assert c.julgar(boa + S, 2) == (False, 1, 0)        # sabia do Hrothgar e a barra nao voltou
    assert c.julgar(boa, 2) == (True, 1, 0)             # a segunda conversa nem terminou
    assert c.julgar("", 2)[0]


def test_conta_as_vezes_que_so_o_conserto_salvou():
    rep = "UVCHEGA1,m_nValue=2\n"
    assert c.julgar(S + rep + VIVO + "UVREF volta 1\n", 1) == (False, 1, 1)
    assert c.julgar(S + VIVO + rep + VIVO + "UVREF volta 1\n", 1) == (False, 1, 0)
    assert c.julgar(S + rep, 1) == (False, 0, 0)


def test_cada_vez_recarrega_e_so_escape_aperta_tecla():
    fs = c.fases(3, "000000001-x")
    assert sum("LoadGame('000000001-x')" in x for _, x in fs) == 2
    assert "Escape" in c.passos(2, True) and "Escape" not in c.passos(2, False)


def test_cena_perdida_ou_prova_que_nao_rearmou():
    """29/12: a "trava de 1 em 49" era a prova sem zerar CDOpeningCut; o guia vivo depois da marca separa as duas"""
    marca, guia = "UVREF armou\nx=CHAPTER_BREAK_0,m_nValue=0\nx=CHAPTER_BREAK_0,m_nValue=1\n", "x=UVLUGAR,m_nValue=129\n"
    assert c.cena_perdida(marca + guia * 204) == 1 and c.nao_rearmou(marca + guia * 204, 1)
    assert c.cena_perdida(marca + guia) == 1 and not c.nao_rearmou(marca + guia, 1)
    com, sem = ("".join(x for _, x in c.fases(2, "s", z)) for z in (True, False))
    assert com.count("CDOpeningCut") == 2 and "CDOpeningCut" not in sem and sem.count("CHAPTER_BREAK_0") == 2


def test_a_varredura_aperta_um_escape_por_vez_cada_vez_mais_tarde():
    x = c.passos(3, False, 0.25)
    assert x.count("tecla:Escape") == 3 and [z for z in x.split() if z.startswith("espera")] == ["espera:0.01", "espera:0.26", "espera:0.51"]


def test_o_relogio_da_fala_e_o_do_motor_de_verdade():
    """26/12: o motor da prova_rapida chama de uvD a funcao que despeja tabela e de uvDito o relogio; o meu falso dizia outra coisa, e a partida parou na conversa"""
    motor = c.p.lua({"x": []})
    assert "uvDito = t" in motor and "function uvD(" in motor
    assert "uvDito" in c.LUA and not re.search(r"\buvD\b", c.LUA)


def test_a_vez_so_conta_com_a_conversa_desta_vez(tmp_path):
    """logo depois do LoadGame a variavel ainda vale 1, da vez passada"""
    roda = tmp_path / "x.lua"
    corpo = "".join(f"function() {x} end," for _, x in c.fases(2, "s"))
    roda.write_text(f"""
uvN, uvQ, sabe, saiu, armou = 1, 0, 0, {{}}, {{}}
function uvA(x) armou[#armou + 1] = x end
function Infinity_GetClockTicks() return 0 end
function uvLe() return sabe end
function uvLog(x) saiu[#saiu + 1] = x end
function uvFala() end function uvTick() end
uvDito = 0
loadScreen = {{LoadGame = function() end}}
{c.LUA}
local fs = {{{corpo}}}
local function anda(n) for _ = 1, n do local f = fs[uvN] uvN = uvN + 1 if f then f() end end end
anda(4) assert(table.concat(saiu, ',') == 'comeca,armou') sabe = 1 uvFala() anda(2) assert(table.concat(saiu, ',', 3) == 'fala 1,volta 1')
assert(armou[1]:find('CHAPTER_BREAK_0') and armou[2]:find('CDOpeningCut","ID1006",0'))
anda(5) assert(#saiu == 4 and #armou == 3)  -- o save ainda nao entrou: nao arma
sabe = 0 anda(1) assert(#armou == 6) sabe = 1 anda(4) assert(#saiu == 5)
uvFala() anda(3) assert(table.concat(saiu, ',', 6) == 'fala 2,volta 2,fim')
local agora, foi = 0, nil
function Infinity_GetClockTicks() return agora end
worldScreen, e = 'mundo', {{GetActiveEngine = function() return foi or 'opcoes' end, SelectEngine = function(_, m) foi = m end}}
for _, t in ipairs({{5000, 6000, 8000}}) do agora = t uvTick() end assert(foi == 'mundo')
worldPlayerDialogChoices = {{{{text = 'Saudacoes'}}, {{text = 'Ate logo.'}}}}
uvFala() assert(saiu[#saiu]:find('^adeus')) agora = 9000 uvTick()
assert(table.concat(saiu, ','):find('barra 2 1000 ms'))
""")
    q = subprocess.run(["luajit", str(roda)], capture_output=True, text=True)
    assert q.returncode == 0, q.stderr


@pytest.mark.skipif(not (JOGO / "override").is_dir(), reason="sem a copia")
def test_o_conserto_entra_uma_vez_so_e_guarda_o_resto():
    rc = pytest.importorskip("roteiro_consertado")
    uma, duas = (rc.consertar(JOGO, c.TPH, ["id1006"], vezes=n)["id1006"] for n in (1, 2))
    assert uma[0] == duas[0]
    t = uma[1]
    assert t.count("UnhideGUI()") == 1 and t.count("HideGUI()") == 1
    assert t.index("UVCHEGAT") < t.index("CHAPTER_BREAK_0") and 'StartCutSceneEx("EHHROTHT"' in t


def test_varre_a_partir_de_um_instante():
    t = c.passos(3, False, 0.04, 2.6)
    assert re.findall(r"espera:([\d.]+) tecla:Escape", t) == ["2.61", "2.65", "2.69"]


def test_devolvida_conta_o_buraco_e_nao_o_menu_que_fechou():
    rep = "UVCHEGA1,m_nValue=2\n"
    assert c.devolvida("UVREF vivo 252153\nUVREF fecha o menu\n" + rep + "UVREF vivo 261745\n")
    assert not c.devolvida("UVREF vivo 252153\nUVREF fecha o menu\nUVREF vivo 254100\n" + rep + "UVREF vivo 255100\n")
    assert not c.devolvida("UVREF vivo 252153\n" + rep)


def test_olha_a_barra_por_mais_de_15_segundos():
    assert [ms for ms, f in c.fases(2, "x") if "KNOW_HROTHGAR') ~= 1" in f] == [20000, 20000]


def test_a_conta_da_interface_que_valia_em_cada_chegada():
    assert c.dividas("UVREF divida 0 false\nUVREF armou\nUVREF divida 1 false\nUVREF armou\nUVREF armou\n") == ["0 false", "1 false", "1 false"]
    assert c.dividas("UVREF armou\n") == [None]


def test_base_que_nao_e_save_na_id1006_nem_abre_o_jogo(tmp_path):
    import subprocess
    import sys
    from pathlib import Path
    (tmp_path / "copia/override").mkdir(parents=True)
    outra = tmp_path / "outra"
    outra.mkdir()
    (outra / "BALDUR.gam").write_bytes(b"GAMEV2.0".ljust(0x40, b"\0") + b"BG2600\0\0")
    for base in (tmp_path, outra):
        r = subprocess.run([sys.executable, str(Path(__file__).with_name("provar_cena_chegada.py")), str(tmp_path / "copia"), str(tmp_path / "d"), "--base", str(base)], capture_output=True, text=True)
        assert r.returncode == 1 and "nao e um save na ID1006" in r.stderr, r.stderr


def test_recusa_o_save_de_depois_da_conversa():
    import struct

    def gam(valor):
        g = bytearray(0x40 + 84)
        struct.pack_into("<II", g, 0x38, 0x40, 1)
        g[0x40:0x40 + 13] = b"KNOW_HROTHGAR"
        struct.pack_into("<i", g, 0x40 + 40, valor)
        return bytes(g)
    assert c.ja_conversou(gam(1)) and not c.ja_conversou(gam(0))


def test_a_cena_perdida_e_a_que_a_area_marcou_e_nem_comecou():
    arma, area, cena = "UVREF armou\n", "m_sGlobalName=CHAPTER_BREAK_0,m_nValue=0\nm_sGlobalName=CHAPTER_BREAK_0,m_nValue=1\n", "m_sGlobalName=6005_LICH_SPAWN,m_nValue=1\n"
    assert c.cena_perdida(arma + area + cena + arma + area) == 2
    assert c.cena_perdida(arma + area + cena) == 0
    assert c.cena_perdida(arma) == 0  # o texto do capitulo nem passou: outra coisa
    assert c.cena_perdida("") == 0


def test_o_registro_guardado_da_trava_e_uma_cena_perdida():
    log = Path.home() / ".cache/eet-p50/chegada-cand/sem-1a-travou-na-3a/jogo.log"
    if not log.is_file():
        pytest.skip("sem o registro de 26/12")
    assert c.cena_perdida(log.read_text(errors="replace")) == 3


@pytest.mark.skipif(not (JOGO / "override").is_dir() or "A cena que nao comeca" not in c.TPH.read_text(encoding="utf-8"), reason="sem a copia, ou a proposta (UVCHEGA_TPH) fora da fonte")
def test_quem_marca_a_chegada_e_a_cena_e_instalar_de_novo_da_no_mesmo():
    rc = pytest.importorskip("roteiro_consertado")
    uma, duas = (rc.consertar(JOGO, c.TPH, list(c.ROTEIROS), vezes=n) for n in (1, 2))
    marca = 'SetGlobal("CDOpeningCut","ID1006",1)'
    for r in (uma, duas):
        assert marca not in r["id1006"][1] and r["ehhrotht"][1].count(marca) == 1
        x = r["ehhrotht"][1]
        assert x.rindex("MultiPlayerSync()") < x.index(marca) < x.index("6005_LICH_SPAWN") < x.index("MoveToPoint")
    assert uma["id1006"][0] == duas["id1006"][0] and uma["ehhrotht"][0] == duas["ehhrotht"][0]


@pytest.mark.skipif(not (JOGO / "override").is_dir(), reason="sem a copia")
def test_a_janela_e_o_guia_calado_sao_so_da_prova(tmp_path):
    rc = pytest.importorskip("roteiro_consertado")
    (tmp_path / "x.tph").write_text(c.remendo(False, 20, True))
    t = rc.consertar(JOGO, tmp_path / "x.tph", list(c.ROTEIROS))["id1006"][1]
    assert t.index("SmallWait(20)") < t.index(c.CENA) and "False()" in t
    (tmp_path / "g.tph").write_text(c.remendo(False, 0, False, True))
    g = rc.consertar(JOGO, tmp_path / "g.tph", list(c.ROTEIROS))
    assert all(g[x][1].count("InMyArea(Player1)") == 1 for x in ("id1006", "id0000")) and "SmallWait(20)" not in g["id1006"][1]
    assert c.remendo(False, 0, False) == "" and "SmallWait" not in c.remendo(True, 0, False)


@pytest.mark.skipif(not (JOGO / "override").is_dir(), reason="sem a copia")
def test_perder_a_cena_marca_a_chegada_so_sem_o_conserto(tmp_path):
    rc = pytest.importorskip("roteiro_consertado")
    for conserto in (False, True):
        (tmp_path / "p.tph").write_text(c.remendo(conserto, 0, False, perde=True))
        t = rc.consertar(JOGO, tmp_path / "p.tph", list(c.ROTEIROS))["id1006"][1]
        bloco = t[:t.index("END")]
        assert "UVPERDE" in bloco and "StartCutSceneEx" not in bloco and ('SetGlobal("CDOpeningCut"' in bloco) != conserto


def test_conta_so_o_que_o_guia_escreveu_dentro_da_janela():
    u = "UVLUGAR,m_nValue=129\n"
    assert c.na_janela(u + "UVJANELA,m_nValue=1\n" + u * 2 + "UVJANELA,m_nValue=2\n" + u + "UVJANELA,m_nValue=1\nUVJANELA,m_nValue=2\n") == [2, 0]


def test_recarrega_pelo_nome_que_o_save_tem_dentro_da_partida():
    """02/01/2027: a base `vale` entra na partida como 000000007-Prova; pedir LoadGame('vale') nao recarrega nada, e a bateria deu "sem prova" na 2a vez"""
    nome = c.p.nome_na_partida("/x/vale")
    assert nome == "000000007-Prova" and c.p.nome_na_partida("/x/000000012-Chegada") == "000000012-Chegada"
    fonte = Path(c.__file__).read_text(encoding="utf-8")
    assert "fases(o.vezes, p.nome_na_partida(o.base)" in fonte
