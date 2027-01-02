"""alavanca_histachii.tph com o WeiDU de verdade: o sinal do alquimista comeca a obra, e nada mais muda no roteiro"""
import difflib
import subprocess

import pytest
from mini_weidu import COPIA, instalar

TPH, BCS = "alavanca_histachii.tph", "61pwrlev.bcs"
pytestmark = pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")


def le(pasta):
    s = subprocess.run(["weidu", "--game", ".", "--use-lang", "pt_BR", "--noautoupdate", "--no-exit-pause", "--out", ".", f"override/{BCS}"], cwd=pasta, capture_output=True, text=True, errors="replace")
    baf = next((p for p in pasta.iterdir() if p.name.lower() == "61pwrlev.baf"), None)
    assert baf, s.stdout[-800:]
    texto = baf.read_text(errors="replace")
    baf.unlink()
    return [x.split("//")[0].strip() for x in texto.splitlines()]


def original():
    from lojas_itens import Leitor
    return Leitor(COPIA).ler("61pwrlev", "bcs")


def monta(t, bcs):
    instalar(t, TPH, tipos=("ids",), prontos={BCS: bcs})
    return (t / "override" / BCS).read_bytes()


def test_so_entram_duas_linhas_e_repetir_da_no_mesmo(tmp_path):
    antes = original()
    novo = monta(tmp_path / "a", antes)
    depois = le(tmp_path / "a")
    de_novo = monta(tmp_path / "b", novo)
    assert de_novo == novo
    (tmp_path / "a/override" / BCS).write_bytes(antes)
    mudou = [x for x in difflib.ndiff(le(tmp_path / "a"), depois) if x[0] in "+-"]
    if novo != antes:  # a copia pode ja ter vindo com o conserto
        assert mudou == ["+ OR(2)", "+ Trigger(0)"]
    i = next(n for n, x in enumerate(depois) if x.startswith('SetGlobalTimer("BrewTimer"'))
    bloco = depois[max(n for n in range(i) if depois[n] == "IF"):i]
    assert bloco[1:7] == ["OR(2)", "Clicked([ANYONE])", "Trigger(0)", "OR(2)", "Trigger(0)", 'OpenState("AR6102_Lever2",FALSE)']


def test_roteiro_que_mudou_para_a_instalacao(tmp_path):
    with pytest.raises(AssertionError):
        monta(tmp_path / "c", original().replace(b"AR6102_Lever2", b"AR6102_Lever9"))
