"""Luth luta e morre: texto aprovado, magias so das escolas que ele tem e na conta do livro, castigo em ordem, e instalar duas vezes da no mesmo"""
import re
import struct
import sys
from functools import lru_cache
from pathlib import Path

import pytest
from instalar import AQUI, weidu
from test_luth1281 import FALAS, arq

JOGO = Path.home() / "Jogos/_teste-limpo"
TPH = (AQUI / "lib/morte.tph").read_text(encoding="utf-8")
TRA = {int(n): t for n, t in re.findall(r"@(\d+) = ~([^~]*)~", (AQUI / "tra/morte.tra").read_text(encoding="utf-8"))}
CIRCULOS = {20: (5, 5, 5, 5, 5, 4, 3, 3, 2), 18: (5, 5, 5, 5, 5, 3, 3, 2, 1)}  # PHB, tabela 21


@lru_cache(None)
def texto(t, n):
    weidu(t, "--out", "univo_vidente", f"{n}.bcs")
    return next(p for p in (t / "univo_vidente").iterdir() if p.name.lower() == f"{n}.baf").read_text()


@pytest.mark.skipif(not FALAS.exists(), reason="precisa do texto aprovado")
def test_o_texto_e_o_aprovado():
    junto = lambda x: " ".join(re.sub(r"[>*/.]", " ", x).split())  # noqa: E731
    tudo = junto(FALAS.read_text(encoding="utf-8"))
    assert len(TRA) == 24 and [n for n, t in TRA.items() if junto(t) not in tudo] == []
    usados = {int(n) for n in re.findall(r"@(6\d\d)", TPH + (AQUI / "dlg/morte.d").read_text())} | {int(n) for n in re.findall(r"\d => (6\d\d)", TPH)} | {630, 631, 632}
    assert usados == set(TRA)


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_fichas(uma_vez):
    sys.path.insert(0, str(Path.home() / "Projetos/eet-saga/ferramentas"))
    from lojas_itens import Leitor
    jogo = Leitor(JOGO)
    for quem in ("fciwdelm", "uvluth1", "uvluth2"):
        c = arq(uma_vez, f"{quem}.cre")
        nivel = c[0x234]
        assert c[0x273] == 1 and c[0x244:0x248] == b"\0\0\0\x20" and struct.unpack_from("<I", c, 0x2C0)[0] == 0
        o, _n, om, nm = struct.unpack_from("<4I", c, 0x2A8)
        leva = {}
        for i in range(nm):
            nome = c[om + 12 * i:om + 12 * i + 8].split(b"\0")[0].decode().lower()
            b = jogo.ler(nome, "spl")
            assert b[0x25] not in (1, 7), (quem, nome)  # abjuracao, necromancia
            k = struct.unpack_from("<I", b, 0x34)[0]
            leva[k] = leva.get(k, 0) + 1
            assert f'SpellRES("{nome}"' in texto(uma_vez, quem)
        assert leva and all(q <= CIRCULOS[nivel][k - 1] + 1 for k, q in leva.items()), (quem, leva)


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_a_luta_e_o_castigo(uma_vez, duas_vezes):
    v = texto(uma_vez, "fciwdelm")
    assert "DRYAD_TELEPORT" not in v and 'SetGlobal("FC_GLOBAL_IWD_VARIABLE","GLOBAL",-1)' not in v
    passos = [(int(a), int(b)) for a, b in re.findall(r'Global\("UVLUTHX","GLOBAL",(\d)\)(?:(?!END).)*?SetGlobal\("UVLUTHX","GLOBAL",(\d)\)', v, re.S)]
    assert {(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6)} <= set(passos)
    # preso nao e quem parou: o prazo da tregua recomeca com o tempo parado, com alguem imobilizado ou no Labirinto (28/12)
    # o WeiDU escreve o prazo pelo nome da GTIMES.IDS (15 = THREE_MINUTES): volta a numero
    nomes = {n: int(k, 0) for k, n in re.findall(r"^\s*(\w+)\s+(\w+)", arq(uma_vez, "gtimes.ids").decode("latin1"), re.M) if k[0].isdigit()}
    em_numero = re.sub(r'(SetGlobalTimer\("\w+","\w+",)(\w+)\)', lambda m: f"{m[1]}{nomes.get(m[2], m[2])})", v)
    blocos = [b.split() for b in re.split(r"\bEND\b", em_numero)]
    renova = [" ".join(b) for b in blocos if 'SetGlobalTimer("UVLUTHQ","GLOBAL",15)' in b]
    assert sum('GlobalTimerNotExpired("UVLUTHP","GLOBAL")' in b for b in renova) == 1
    for k in range(1, 7):
        assert sum(f"StateCheck(Player{k},STATE_DISABLED)" in b and f"CheckStatGT(Player{k},0,HELD)" in b for b in renova) == 1
        assert sum(f"!IsActive(Player{k})" in b and f"!StateCheck(Player{k},STATE_REALLY_DEAD)" in b and 'GlobalTimerNotExpired("UVLUTHZ","GLOBAL")' in b for b in renova) == 1
    tregua = v.index('!GlobalTimerNotExpired("UVLUTHQ","GLOBAL")')
    assert max(v.index(f"!IsActive(Player{k})") for k in range(1, 7)) < tregua
    # a pagina 'Baixei a arma' nao entra depois da morte: a area zera a UVLUTHX, e ele ainda da uma volta no roteiro (29/12)
    pagina = [" ".join(b) for b in blocos if 'SetGlobal("UVLUTHJ","GLOBAL",2)' in b]
    assert len(pagina) == 1 and 'Global("UVLUTHM","GLOBAL",0)' in pagina[0].split("THEN")[0]
    lances = [" ".join(b) for b in blocos if any(x.startswith("SpellRES(") for x in b)]
    assert len(lances) == 12 and all('GlobalTimerNotExpired("UVLUTHG","GLOBAL")' in b for b in lances)
    for magia, marca in (("spwi909", 'SetGlobalTimer("UVLUTHP","GLOBAL",45)'), ("spwi813", 'SetGlobalTimer("UVLUTHZ","GLOBAL",130)')):
        assert [magia in b.lower() for b in lances if marca in b] == [True]
    assert "UVLUTHP" not in texto(uma_vez, "uvluth1")
    n = texto(uma_vez, "uvnarm")
    assert n.count("ChangeAlignment(") == 3 and n.count("ReputationSet(1)") == 1 and "%" not in re.sub(r"//.*", "", n)
    assert re.search(r"Class\(Player1,FIGHTER\)\s+Level\(Player1,8\)\s+XPGT\(Player1,125000\).*?AddXPObject\(Player1,-125000\)", n, re.S)  # 125 mil no 8o, 250 mil no 9o
    assert not re.search(r"Level\(Player1,1\)", n)
    # o que se apaga: tres voltas de itens, as paginas uma vez, e so depois a carta e o fim
    assert n.count("PartyHasItem(") > 1500 and n.count('GlobalLT("UVNI","LOCALS",3)') == n.count("PartyHasItem(") + 1 and 'PartyHasItem("uv' not in n
    paginas = [n[m.start():n.index("END", m.start())].count("EraseJournalEntry(") for m in re.finditer(r'SetGlobal\("UVNP[12]","LOCALS",1\)', n)]
    assert len(paginas) == 2 and min(paginas) > 200, paginas
    assert n.index("EraseJournalEntry(") < n.index("uvcarta3") and n.count('SetGlobal("UVXPPEDE","GLOBAL",3)') == 1
    for area, ida, volta in (("id1006", 1, 2), ("iw1000", 11, 12)):
        assert all(texto(uma_vez, area).count(f'SetGlobal("UVXPPEDE","GLOBAL",{q})') == 1 for q in (ida, volta))
    for area, quem in (("id1006", "uvluth1"), ("iw1000", "uvluth2")):
        assert re.search(rf'Dead\("{quem}"\).*?GameOver\(', texto(uma_vez, area), re.S)
    for area in ("bg1001", "ar0406"):
        a = texto(uma_vez, area)
        assert a.count('CreateCreatureObject("uvnarm"') == 1 and re.search(r'FCIWDELM_SPAWN","MYAREA",0\)\s+Global\("UVLUTHM","GLOBAL",0\)', a)
    for f in ("fciwdelm.bcs", "uvluth1.bcs", "id1006.bcs", "iw1000.bcs", "bg1001.bcs", "ar0406.bcs", "uvnarm.bcs", "fciwdelm.cre"):
        assert arq(uma_vez, f) == arq(duas_vezes, f), f
