"""o que Yoshimo deixou no templo chega tambem a quem e mau: conferido na conversa compilada, sem jogar"""
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import portas_do_mau as m  # noqa: E402
import roteiro_consertado as rc  # noqa: E402
from texto_do_jogo import linhas_dlg  # noqa: E402

JOGO = Path.home() / "Jogos/_prova-final-p"
TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/yoshimo_ao_mau.tph"


@pytest.mark.skipif(not JOGO.exists(), reason="sem a copia do jogo")
def test_o_mau_recebe_uma_vez_e_o_resto_da_conversa_fica(tmp_path):
    def grafo(b):
        return m.ler(linhas_dlg("slilmat", b, lambda n: str(n)))
    antes = next(x for x in (JOGO / "override").iterdir() if x.name.lower() == "slilmat.dlg").read_bytes()
    um, dois = (rc.consertar(JOGO, TPH, [], vezes=v, dialogos=["slilmat"], juntos=["u!swakiz.itm"])["slilmat"][0] for v in (1, 2))
    a, d = grafo(antes), grafo(um)
    muda = [k for k in d if a[k] != d[k]]
    assert um == dois and len(muda) == 2 and a.keys() == d.keys()
    for k in muda:
        assert a[k][:2] == d[k][:2] and [re.findall(r"SBOOK\d", r[2]) for r in d[k][2]] == [["SBOOK1"], ["SBOOK2"], ["SBOOK3"]]
        assert all("SWAKIZ" in r[2] and r[3] == a[k][2][0][3] for r in d[k][2]) and all(r[0] for r in d[k][2])
    mau = {x[1] for x in m.alcanca(d, m.PERFIS["mau1"], {})[0]}
    assert any("U!SWAKIZ" in x for x in mau) and not any("U!SWAKIZ" in x for _, x in m.alcanca(a, m.PERFIS["mau1"], {})[0])
