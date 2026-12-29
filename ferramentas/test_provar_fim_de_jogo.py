import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import provar_fim_de_jogo as f  # noqa: E402
import roteiro_consertado as rc  # noqa: E402

JOGO = Path.home() / "Jogos/_prova-final-p"


def test_julga_pelo_relogio_da_partida():
    m = "UVREF morreu\n"
    assert f.julgar(m + "UVREF segue 1 X\n") == "acabou"
    assert f.julgar(m + "UVREF segue 1 X\nUVREF fim\n") == "seguiu"
    assert f.julgar(m) == f.julgar("") == "sem prova"


def test_julga_a_gravacao():
    r, vaga, fim = "UVREF relogio\n", "INFO: sAchieveID=NONE,m_sGlobalName=A7-INTERVALSAVESLOT,m_nValue=1\n", "UVREF fim\n"
    assert [f.julgar(x) for x in (r + vaga, vaga + r + fim, r)] == ["gravou", "nao gravou", "sem prova"]
    assert "Kill" not in str(f.fases(None, 100, grava=True))


def test_so_quem_sai_troca_de_area():
    assert "MoveToArea" not in str(f.fases(None, 100)) and "MoveToArea('BG2600')" in str(f.fases("BG2600", 100))
    assert f.SEGUNDOS > 6 + 6  # o relogio do Death Cam e folga


def test_todos_mata_os_seis_e_o_resto_so_o_heroi():
    assert str(f.fases(None, 100, True)).count("Kill(Player") == 6 and str(f.fases(None, 100)).count("Kill(Player") == 1


@pytest.mark.skipif(not JOGO.exists(), reason="sem a copia do jogo")
@pytest.mark.parametrize("nome", f.ROTEIROS)
def test_a_cancela_desce_e_nada_mais_muda(nome, tmp_path):
    (tmp_path / "nada.tph").write_text("// nada\n")
    antes = rc.consertar(JOGO, tmp_path / "nada.tph", [nome])[nome][1]
    um, dois = (rc.consertar(JOGO, f.TPH, [nome], vezes=v)[nome] for v in (1, 2))
    a, d = ([re.sub(r"\s+", " ", b).strip() for b in re.split(r"\n(?=IF\n)", x)] for x in (antes, um[1]))
    cancela = 'IF !Global("PARTY_IN_ICEWIND_DALE","GLOBAL",0) THEN RESPONSE #100 NoAction() END'
    assert a.count(cancela) == d.count(cancela) == 1 and um[0] == dois[0]
    assert a != d and [x for x in a if x != cancela] == [x for x in d if x != cancela]
    assert 'SetGlobalTimer("CD_game_is_over","GLOBAL",' in d[d.index(cancela) - 1]
    entre = a[a.index(cancela) + 1:d.index(cancela) + 1]
    assert all(re.search("CD_game_is_over|IntervalSave|FIN_TIME_STOP|DMWW", x) for x in entre), entre  # nada de enredo passa a rodar no Vale


def test_saida_diz_o_que_aconteceu(tmp_path):
    def roda(**log):
        for c, t in log.items():
            (tmp_path / c.replace("_", "-")).mkdir(exist_ok=True)
            (tmp_path / c.replace("_", "-") / "jogo.log").write_text(t)
        return f.main(["x", str(tmp_path), "--casos", "vale-fica,vale-sai", "--so-comparar"])
    fim = "UVREF morreu\nUVREF segue 1 X\n"
    assert roda(vale_fica=fim, vale_sai=fim) == 0
    assert roda(vale_sai=fim + "UVREF fim\n") == 1
    assert roda(vale_sai="") == 2
