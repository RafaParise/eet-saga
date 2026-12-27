"""convidados_familiar.patch: em todas as fichas do jogo, sexo 4 ou classe de bicho separa o familiar de quem pode ser convidado (P228; univo-core, 27/12)"""
import re
import sys
from pathlib import Path

import pytest

JOGO = Path.home() / "Jogos/_prova-cand-v"
sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))


def passa(c):
    """a mesma pergunta de convidado(), na ficha: classe, sexo e retrato"""
    return c[0x273] <= 21 and c[0x275] != 4 and c[0x34:0x3C].split(b"\0")[0].upper() not in (b"", b"NONE")


@pytest.mark.skipif(not (JOGO / "chitin.key").exists(), reason="precisa do jogo")
def test_nenhum_familiar_passa_e_nenhum_recrutavel_e_barrado_pelo_sexo():
    from chave_jogo import K
    k = K(JOGO)
    k.pega("KITLIST", 0x3F4)
    nomes = {n for n, t in k.r if t == 0x3F1} | {p[:-4] for p in k.ov if p.endswith(".CRE")}
    recrutaveis = {x.split()[0].upper() for x in k.pega("PDIALOG", 0x3F4).decode("latin-1").splitlines()[3:] if x.split()}
    fam, rec, enganava = 0, 0, set()
    for n in nomes:
        try:
            c = k.pega(n, 0x3F1)
        except KeyError:
            continue
        if c[:4] != b"CRE " or len(c) < 0x2A0:
            continue
        if re.match(r"(UV)?FAM", n):
            fam += 1
            assert not passa(c), n
            if c[0x273] <= 21:
                enganava.add(n)
        elif c[0x280:0x2A0].split(b"\0")[0].decode("latin-1").upper() in recrutaveis:
            rec += 1
            assert c[0x275] in (1, 2), n
    assert fam >= 25 and rec >= 200 and {"FAMRAB", "FAMCAT", "FAMFER"} <= enganava
