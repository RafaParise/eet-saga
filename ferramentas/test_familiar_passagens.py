"""1700 e 1710 num jogo de rascunho: o familiar guarda QUAL e, a passagem usa isso, e instalar duas vezes o familiar_qual da no mesmo"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(Path.home() / "Projetos/univo-core/entregas-eet")]
import conferir_passagens as c  # noqa: E402

LIB = AQUI.parent / "mods/univo_eet/lib"
JOGO = Path.home() / "Jogos/_prova-iwd2ui"
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


@precisa
def test_qual_familiar():
    import roteiro_consertado as r
    uma, duas = (r.consertar(JOGO, LIB / "familiar_qual.tph", ["k#famsum"], v)["k#famsum"] for v in (1, 2))
    assert uma == duas
    pares = re.findall(r'"UVFAMK","LOCALS",(\d)\)\)\s+CreateCreatureObject\("uvf(\d\d)(\d)"', uma[1], re.I)
    assert len(pares) == 192
    assert all(int(k) == (int(f) - 1) % 8 + 1 for k, f, _v in pares)
    assert {(f, v) for _k, f, v in pares} == {(f"{f:02}", str(v)) for f in range(1, 25) for v in range(1, 9)}


def test_faltas():
    campanhas = "2DA V1.0\n*\nWORLDSCRIPT ICON\nBG1 BALDUR 1\nIWD outro 2\n"
    assert c.mundos(campanhas) == {"baldur", "outro", "baldur25", "bdbaldur"}
    baus = b" ".join(f"{b}*PlayerChest00".encode() for b in c.BAUS)
    fora = b" ".join(f"GLOBALUVFORA{v}".encode() for v in range(1, 9))
    bom = {"k#famsum": b"LOCALSUVFAMK " * 192, "k#famrem": b"LOCALSUVFAMK", "ar0700": baus, "baldur": fora, "outro": fora}
    assert c.faltas(lambda n: bom.get(n, b""), bom.__contains__, campanhas) == []
    apaga = b"AC\n280OB\nOB\n0 0 0\"\"\"\" OB\nAC\nAC\n263OB\n"
    for n, d in (("id0000", apaga), ("iw0000", apaga), ("id1105", apaga), ("iw6300", apaga)):
        assert len(c.faltas(lambda x, n=n, d=d: d if x == n else bom.get(x, b""), bom.__contains__, campanhas)) == 1, n
    for n in bom:
        assert len(c.faltas(lambda x, n=n: b"" if x == n else bom.get(x, b""), bom.__contains__, campanhas)) == (4 if n == "ar0700" else 1), n


def test_pastas_geradas_sem_dono_repetido():
    """cada pasta gerada na montagem e de um componente so: a do 1660 veio com o nome da do 1540 (26/12)"""
    sh = (AQUI / "instalar_na_prova.sh").read_text()
    donos = {}
    for num, linha in re.findall(r"^ {4}(\d+)\) (.*)$", sh, re.M):
        for pasta in re.findall(r'rm -rf -- "\$C/univo_eet/(\w+)"', linha):
            donos.setdefault(pasta, set()).add(num)
    assert donos and all(len(x) == 1 for x in donos.values()), donos


def test_ordem_tem_todo_componente():
    ordem = re.search(r'^ORDEM="([\d ]+)"', (AQUI / "instalar_na_prova.sh").read_text(), re.M)[1].split()
    assert len(ordem) == len(set(ordem))
    tp2 = re.findall(r"^BEGIN @\d+ DESIGNATED (\d+)", (AQUI.parent / "mods/univo_eet/univo_eet.tp2").read_text(), re.M)
    assert {n for n in tp2 if int(n) >= 975} == set(ordem)
    assert ordem.index("1360") < ordem.index("1650") < ordem.index("1640") < ordem.index("1660") < ordem.index("1720") < ordem.index("1610") < ordem.index("1700") < ordem.index("1710") < ordem.index("1760") < ordem.index("1690") == len(ordem) - 1
