"""consertos_relatos.tph (1590) instalado uma e duas vezes num jogo de rascunho: so mudam as linhas do conserto"""
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import roteiro_consertado as r  # noqa: E402



def sem_o_conserto():
    """uma copia com o Stratagems e ainda sem o 1590; a de nome fixo ganhou o 1590 em 26/12 e o teste deixou de provar"""
    for log in sorted((Path.home() / "Jogos").glob("_prova-*/WeiDU.log")):
        t = log.read_text(encoding="utf-8", errors="replace").lower()
        if "stratagems/setup-stratagems.tp2" in t and "univo_eet.tp2~ #0 #1590 " not in t and (log.parent / "chitin.key").exists():
            return log.parent
    return Path("/nao-ha")


JOGO = sem_o_conserto()
TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/consertos_relatos.tph"
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


def linhas(t):
    return [x.split("//")[0].strip() for x in t.splitlines()]


@precisa
def test_so_as_linhas_do_conserto(tmp_path):
    nomes = ["ar3001", "bddefai"]
    nada = tmp_path / "nada.tph"
    nada.write_text("".join(f"COPY_EXISTING ~{n}.bcs~ ~override~\n" for n in nomes))
    velho, uma, duas = (r.consertar(JOGO, t, nomes, v) for t, v in ((nada, 1), (TPH, 1), (TPH, 2)))
    assert {n: x[1] for n, x in uma.items()} == {n: x[1] for n, x in duas.items()}
    a, b = linhas(velho["ar3001"][1]), linhas(uma["ar3001"][1])
    i = next(k for k, (x, y) in enumerate(zip(a, b)) if x != y)
    assert a[i] == "False()" and b[i].startswith('Global("cdActivateSpawns"') and a[:i] + a[i + 1:] == b
    assert "False()" in b  # a versao facil segue desligada, como o Stratagems quer
    a, b = linhas(velho["bddefai"][1]), linhas(uma["bddefai"][1])
    i = next(k for k, (x, y) in enumerate(zip(a, b)) if x != y)
    assert b[i] == 'Global("BDAI_DISABLE_SPECIAL","LOCALS",0)' and b[i + 1].startswith('Global("ENDOFBG1"') and b[:i] + b[i + 1:] == a
