"""P86: o 2860 com o WeiDU de verdade (BG1 e Dragonspear passam a dizer a regra da saga, a biografia fica) e o conferidor contra defeitos postos"""
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regras_iguais as r  # noqa: E402

MOD = Path(__file__).resolve().parent.parent / "mods/univo_eet"
C = "CLASSID KITID LOWER DESCSTR MIXED BIOGRAPHY FALLEN BRIEFDESC FALLEN_NOTICE"
R = "ID NAME DESCSTR UPPERCASE BIOGRAPHY"
TAB = {
    "campaign": "2DA V1.0\n*\n MUSIC CLASTEXT RACETEXT XPCAP\nSOA 1 CLASTEXT RACETEXT *\nBG1 2 BGCLATXT BGRACTXT *\nSOD 3 SODCLTXT SODRACE *\nBP1 3 * * *\n",
    "clastext": f"2DA V1.0\n-1\n {C}\nBERSERKER 2 1 11 12 13 -1 0 14 -1\nPALADIN 6 2 21 22 23 -1 0 24 25\nFALLEN_CLERIC 3 9 -1 32 33 -1 1 34 -1\n",
    "bgclatxt": f"2DA V1.0\n-1\n {C}\nFALLEN_CLERIC 3 9 91 92 93 94 1 95 -1\nBerserker 2 1 111 112 113 115 0 114 -1\nPALADIN 6 2 121 122 123 126 0 124 -1\n",
    "sodcltxt": f"2DA V1.0\n-1\n {C}\nBERSERKER 2 1 111 112 113 116 0 114 -1\nPALADIN 6 2 121 122 123 127 0 124 -1\nFALLEN_CLERIC 3 9 91 92 93 94 1 95 -1\n",
    "racetext": f"2DA V1.0\n-1\n {R}\nELF 2 41 42 43 -1\n", "bgractxt": f"2DA V1.0\n-1\n {R}\nELF 2 51 52 53 54\n", "sodrace": f"2DA V1.0\n-1\n {R}\nELF 2 51 52 53 55\n",
}
BLOCO = 'CR\nCO\n"GLOBAL%s"\nCO\nCR\n'


class Jogo:
    def __init__(self, tab, mundo=None):
        self.tab, self.mundo = tab, mundo or dict.fromkeys(r.MUNDO, BLOCO % "uvregra")

    def ler(self, n, e):
        return (self.mundo if e == "bcs" else self.tab).get(n, "").encode()


def test_componente(tmp_path):
    t = tmp_path
    for d in ("override", "lang/pt_BR", "m/lib", "data"):
        (t / d).mkdir(parents=True)
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (t / "lang/pt_BR/dialog.tlk").write_bytes(b"TLK V1  " + struct.pack("<HII", 0, 1, 44) + bytes(26))
    (t / "lang/en_US").symlink_to("pt_BR")
    for n, x in TAB.items():
        (t / f"override/{n}.2da").write_text(x)
    shutil.copy(MOD / "lib/textos_iguais.tph", t / "m/lib")
    inc = "OUTER_SPRINT uv_de ~sobra~ OUTER_SPRINT uv_k ~sobra~ OUTER_SET uv_j = 7\nINCLUDE ~m/lib/textos_iguais.tph~\n"
    (t / "m/m.tp2").write_text("BACKUP ~m/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    assert len(r.conferir(Jogo(TAB), [])) == 8
    vistos = []
    for c in ("0", "1"):
        p = subprocess.run(["weidu", "m/m.tp2", "--force-install", c, "--language", "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        assert p.returncode == 0 and "ERROR" not in p.stdout and "WARNING" not in p.stdout, p.stdout[-2500:]
        vistos.append({n: (t / f"override/{n}.2da").read_text() for n in TAB})
    assert vistos[0] == vistos[1]  # de novo nao muda nada
    assert all(vistos[0][n] == TAB[n] for n in ("clastext", "racetext", "campaign"))
    linhas = {n: {x.split()[0]: x.split()[1:] for x in vistos[0][n].splitlines()[3:]} for n in TAB}
    assert linhas["bgclatxt"] == {"FALLEN_CLERIC": "3 9 91 32 33 94 1 34 -1".split(), "Berserker": "2 1 11 12 13 115 0 14 -1".split(), "PALADIN": "6 2 21 22 23 126 0 24 25".split()}
    assert linhas["sodcltxt"]["BERSERKER"] == "2 1 11 12 13 116 0 14 -1".split()
    assert linhas["bgractxt"]["ELF"] == "2 41 42 43 54".split() and linhas["sodrace"]["ELF"] == "2 41 42 43 55".split()
    assert r.conferir(Jogo(vistos[0]), []) == []


CERTO = {**TAB, "bgclatxt": TAB["clastext"], "sodcltxt": TAB["clastext"], "bgractxt": TAB["racetext"], "sodrace": TAB["racetext"]}


@pytest.mark.parametrize("tab, frase", [
    ({"bgclatxt": TAB["bgclatxt"]}, "BERSERKER"), ({"sodrace": TAB["sodrace"]}, "SODRACE ELF"), ({"campaign": ""}, "nao foi lido"), ({"clastext": ""}, "CLASTEXT.2da nao foi lido"),
    ({"campaign": TAB["campaign"].replace("BGRACTXT *", "BGRACTXT OUTRA").replace("RACETEXT *", "RACETEXT UMA")}, "XPCAP"),
    ({"sodcltxt": "\n".join(TAB["clastext"].splitlines()[:-1])}, "falta a linha FALLEN_CLERIC")])
def test_defeito_posto(tab, frase):
    assert r.conferir(Jogo(CERTO), []) == []
    assert any(frase in x for x in r.conferir(Jogo({**CERTO, **tab}), []))


def test_texto_com_sobra_do_instalador():
    falas = [("", x.encode()) for x in ("ganha 4% por nível", "100%, 50%", "20%\n30%", "uvsper2 sper04uv_t%%", "de %uv_novo% e")]
    assert [x.split()[1] for x in r.conferir(Jogo(CERTO), falas)] == ["3", "4"]


def test_regra_num_roteiro_so():
    m = {**dict.fromkeys(r.MUNDO, BLOCO % "uvregra"), "baldur": BLOCO % "uvregra" + BLOCO % "uvnova" + BLOCO % "uv_tem_clck30" + BLOCO % "ALHEIA"}
    assert r.conferir(Jogo(CERTO, m), []) == ["regra so em baldur: uvnova"]
