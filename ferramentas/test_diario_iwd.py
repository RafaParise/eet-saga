"""diario_iwd.tph instalado uma e duas vezes num jogo de rascunho: o fim de cada Icewind Dale conclui as anotacoes em vez de apagar, e nada mais muda"""
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import roteiro_consertado as r  # noqa: E402

JOGO = Path.home() / "Jogos/_prova-p169"
TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/diario_iwd.tph"
QUANTAS = {"id1105": 84, "id9603": 31, "iw6300": 174}
precisa = pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not shutil.which("weidu"), reason="precisa do jogo e do WeiDU")


@precisa
def test_conclui_em_vez_de_apagar_e_so_isso(tmp_path):
    nada = tmp_path / "nada.tph"
    nada.write_text("".join(f"COPY_EXISTING ~{n}.bcs~ ~override~\n" for n in QUANTAS))
    velho, uma, duas = (r.consertar(JOGO, t, list(QUANTAS), v) for t, v in ((nada, 1), (TPH, 1), (TPH, 2)))
    for n, q in QUANTAS.items():
        antes, depois = velho[n][1], uma[n][1]
        assert antes.count("EraseJournalEntry(") == q and "SetQuestDone(" not in antes
        assert depois == antes.replace("EraseJournalEntry(", "SetQuestDone(") and depois == duas[n][1]
        assert "QUEST_DONE)" in depois  # a anotacao do final continua entrando
