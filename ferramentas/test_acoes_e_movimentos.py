"""P352: toda acao que o executavel manda um personagem fazer tem movimento, ou o motivo de nao ter"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acoes_e_movimentos as a  # noqa: E402

JOGO = Path.home() / "Jogos" / "_prova-congelada"


@pytest.mark.skipif(not (JOGO / "BaldursGateII").exists(), reason="sem o jogo")
def test_toda_acao_do_executavel_tem_classe():
    assert a.conferir(JOGO) == []


def test_documento_em_dia():
    assert (Path(a.__file__).resolve().parents[1] / "docs/ACOES-E-MOVIMENTOS.md").read_text(encoding="utf-8") == a.documento()
    assert not set(a.ACOES) & set(a.NAO_E_DO_CORPO)
