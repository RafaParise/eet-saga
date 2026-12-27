"""P169: o 1930 no WeiDU de verdade, num rascunho: um bloco novo no topo de cada um dos dois roteiros, e a imunidade que faltava nos dois itens, o resto igual, e instalar de novo nao repete"""
import os
import shutil

import pytest
from chefes_presos import efeitos_itm
from lojas_itens import Leitor
from test_mina_inundada import COPIA, MOD, blocos, weidu

ROTEIROS, ITENS = ("ldpoque1", "id8013"), ("jonhp1", "z0cirng2")


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_so_acrescenta_um_bloco(tmp_path):
    for d in ("override", "lang/en_US", "lang/pt_BR", "univo_eet/lib"):
        (tmp_path / d).mkdir(parents=True)
    (tmp_path / "data").symlink_to((COPIA / "data").resolve())
    shutil.copy(COPIA / "chitin.key", tmp_path)
    for i in ("en_US", "pt_BR"):
        os.symlink((COPIA / f"lang/{i}/dialog.tlk").resolve(), tmp_path / "lang" / i / "dialog.tlk")
    for q in (COPIA / "override").iterdir():
        if q.suffix.lower() == ".ids":
            shutil.copy(q, tmp_path / "override" / q.name.lower())
    jogo = Leitor(COPIA)
    for n in (*(f"{r}.bcs" for r in ROTEIROS), "ldpoquec.bcs", *(f"{i}.itm" for i in ITENS)):
        (tmp_path / "override" / n).write_bytes(jogo.ler(*n.split(".")))
    shutil.copy(MOD / "lib/morte_subita.tph", tmp_path / "univo_eet/lib")
    (tmp_path / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~univo~\nBEGIN ~x~\nINCLUDE ~univo_eet/lib/morte_subita.tph~\nBEGIN ~y~\nINCLUDE ~univo_eet/lib/morte_subita.tph~\n", encoding="utf-8")
    (tmp_path / "WeiDU.log").touch()
    antes = {r: blocos(tmp_path, r) for r in ROTEIROS}
    for comp in ("0", "1"):  # o segundo e a mesma receita por cima
        r = weidu(tmp_path, "univo_eet/univo_eet.tp2", "--language", "0", "--skip-at-view", "--force-install", comp)
        assert "SUCCESSFULLY INSTALLED" in r and "WARN" not in r and "PARSE ERROR" not in r, r[-900:]
        for n in ROTEIROS:
            depois = blocos(tmp_path, n)
            assert depois[1:] == antes[n] and any("UVSUBITA" in x for x in depois[0]), (comp, n)
        for i in ITENS:
            velho, novo = (efeitos_itm(x) for x in (jogo.ler(i, "itm"), (tmp_path / f"override/{i}.itm").read_bytes()))
            assert sorted(novo) == sorted(velho + [(101, 0, op) for op in (211, 238) if not any(x[0] == 101 and x[2] == op for x in velho)]), (comp, i)
