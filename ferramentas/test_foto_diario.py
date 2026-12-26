import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_diario as f

SAVE = {10: (1, 0, None), 11: (2, 1, None), 900: (4, 1, "minha nota\nde duas linhas")}
CERTO = ["escrito 900 minha nota|de duas linhas", "refs 10,11,900", "contei 3", "capitulo 1", "fim"]


def test_tela_igual_ao_save():
    assert f.julgar(CERTO, SAVE) == (False, [])


def test_acusa_o_que_some_sobra_ou_repete():
    for refs, palavra in (("10,900", "nao aparecem"), ("10,11,12,900", "nao estao no save"), ("10,10,11,900", "repetidas")):
        sem, ruim = f.julgar([CERTO[0], "refs " + refs, "contei 3", "capitulo 1"], SAVE)
        assert not sem and len(ruim) == 1 and palavra in ruim[0]


def test_acusa_texto_do_jogador_trocado():
    assert "trocado" in f.julgar(["escrito 900 Invalid", *CERTO[1:]], SAVE)[1][0]


def test_sem_abrir_a_tela_nao_e_prova():
    assert f.julgar(["abra"], SAVE)[0] and f.julgar(CERTO, {})[0]


def test_da_parada_vale_o_ultimo_save(tmp_path):
    for n in ("000000001-(A)-Gravação-Rápida-2", "000000007-Prova"):
        (tmp_path / n).mkdir()
        (tmp_path / n / "BALDUR.gam").write_bytes(bytes(16))
    assert f.qual(tmp_path).name.startswith("000000001") and f.qual(tmp_path / "000000007-Prova").name == "000000007-Prova"


def test_a_seta_volta_ao_capitulo_das_anotacoes_antigas():
    diario = {1: (1, 0, None), 2: (2, 0, None), 3: (4, 20, None)}
    assert f.capitulo(diario) == 0
    assert "uvVolta(0)" in " ".join(x for _, x in f.fases(0))
    certo = ["refs 1,2,3", "contei 3", "capitulo 0"]
    assert f.julgar(certo, diario) == (False, [])
    assert "seta" in f.julgar(["refs 1,2,3", "contei 3", "capitulo 7"], diario)[1][0]
    assert f.julgar(["refs 1,2,3", "contei 3"], diario)[0]
