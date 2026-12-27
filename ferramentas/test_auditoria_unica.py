"""Projeto e jogo de mentira: nada do EET de verdade é lido."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditoria_unica as a  # noqa: E402

SH = '''#!/bin/bash
JOGO=${JOGO:-x}
case "$1" in
leitura)
  r fichas python3 $F/ok.py "$JOGO" & r retratos python3 $F/ok.py "$JOGO" --conferir &
  r mapa-leitura python3 $F/ok.py "$JOGO" -
  r wiki python3 $F/ok.py "$JOGO" & wait
  cat x | grep -qv '^0$' && ruim=1 ;;
jogo)
  TODAS="lote passagem" ;;
vale) shift; for n in "$@"; do if [ -f "$JOGO/vale-$n" ]; then echo "$n: vale"; else echo "$n: NAO vale (falhou)"; fi; done ;;
esac
'''


@pytest.fixture
def eet(tmp_path, monkeypatch):
    f = tmp_path / "eet/ferramentas"
    f.mkdir(parents=True)
    (f / "provar_final.sh").write_text(SH)
    (f / "ok.py").write_text("print('0 defeitos')\n")
    (f / "ruim.py").write_text("print('29 achados sem motivo')\nraise SystemExit(1)\n")
    (f / "quebra.py").write_text("raise KeyError('x')\n")
    jogo = tmp_path / "jogo"
    jogo.mkdir()
    (jogo / "chitin.key").write_text("")
    monkeypatch.setattr(a, "RAIZ", tmp_path / "eet")
    monkeypatch.setattr(a, "SAIDA", tmp_path / "saida")
    monkeypatch.setattr(a, "NOVAS", {"feiticos": "ok.py {jogo}"})
    monkeypatch.setattr(a, "COMPARACOES", {})
    monkeypatch.setattr(a, "PROVAS_NOVAS", ["surtos"])
    monkeypatch.setattr(a, "PEDIDOS", {"P1": ("feitiços", ["feiticos", "surtos"], [], ["som: só o ouvido dele"])})
    for n in ("lote", "passagem", "surtos"):
        (jogo / f"vale-{n}").write_text("")
    return jogo


def roda(jogo, *mais):
    return a.main(["--jogo", str(jogo), *mais])


def test_le_as_listas_do_provar_final(eet):
    assert a.leituras() == {"fichas": "ok.py {jogo}", "retratos": "ok.py {jogo} --conferir", "mapa-leitura": "ok.py {jogo} -", "wiki": "ok.py {jogo}"}
    assert a.provas() == ["lote", "passagem", "surtos"]


def test_caminho_com_home_chega_aberto(eet, monkeypatch, tmp_path):
    (a.RAIZ / "ferramentas/le.py").write_text("import sys\nprint(open(sys.argv[1]).read())\n")
    (tmp_path / "x.txt").write_text("0 defeitos")
    monkeypatch.setenv("HOME", str(tmp_path))
    assert a.conferir("le", 'le.py "$HOME/x.txt"', eet, tmp_path)[1] == "passou"


def test_tudo_certo_sai_0_e_o_que_nao_da_aparece(eet, tmp_path):
    assert roda(eet, "--md", str(tmp_path / "r.md")) == 0
    assert "P1: som: só o ouvido dele" in (tmp_path / "r.md").read_text()


def test_leitura_que_falha(eet, monkeypatch, capsys):
    monkeypatch.setattr(a, "NOVAS", {"feiticos": "ruim.py {jogo}"})
    assert roda(eet) == 1
    s = capsys.readouterr().out
    assert "FALHOU: feiticos (29 achados sem motivo)" in s and "P1 feitiços: feiticos: FALHOU" in s


@pytest.mark.parametrize("script", ["quebra.py", "sumiu.py"])
def test_script_quebrado_ou_ausente_nao_e_defeito_do_jogo_nem_passa(eet, monkeypatch, capsys, script):
    monkeypatch.setattr(a, "NOVAS", {"feiticos": script + " {jogo}"})
    assert roda(eet) == 1
    assert "NÃO RODOU: feiticos" in capsys.readouterr().out


def test_prova_de_outra_copia_nao_vale(eet, capsys):
    (eet / "vale-surtos").unlink()
    assert roda(eet) == 1
    assert "FALTA PROVAR: surtos" in capsys.readouterr().out


def test_parte_sem_programa_segura_a_saida(eet, monkeypatch, capsys):
    monkeypatch.setattr(a, "PEDIDOS", {"P1": ("itens", ["feiticos"], ["cruzar item e corpo"], [])})
    assert roda(eet) == 1
    assert "sem teste: cruzar item e corpo" in capsys.readouterr().out


def test_lista_que_sumiu_do_provar_final_nao_vira_passou(eet, capsys):
    (a.RAIZ / "ferramentas/provar_final.sh").write_text(SH.replace("leitura)", "ler)"))
    assert roda(eet) == 1
    assert "a auditoria não vale" in capsys.readouterr().out


def test_so_uma_e_nome_errado(eet):
    assert roda(eet, "--so", "feiticos") == 0
    assert roda(eet, "--so", "nada") == 2


def test_pasta_que_nao_e_jogo(tmp_path):
    assert a.main(["--jogo", str(tmp_path)]) == 2


def test_todo_pedido_cita_conferencia_que_existe():
    final = a.RAIZ / "ferramentas/provar_final.sh"
    if not final.is_file():
        pytest.skip("sem o EET nesta máquina")
    ha = {*a.leituras(), *a.NOVAS, *a.COMPARACOES, *a.provas()}
    assert not [(p, n) for p, x in a.PEDIDOS.items() for n in x[1] if n not in ha]
    assert len(a.leituras()) >= 19 and len(a.provas()) >= 42


def test_o_detalhe_e_a_linha_do_resumo_e_nao_a_ultima(eet, monkeypatch, capsys):
    (a.RAIZ / "ferramentas/ruim.py").write_text("print('5527 feiticos; 29 achados sem motivo')\nprint('- SPWI010: efeito 215')\nraise SystemExit(1)\n")
    monkeypatch.setattr(a, "NOVAS", {"feiticos": "ruim.py {jogo}"})
    roda(eet)
    assert "29 achados sem motivo" in capsys.readouterr().out


def test_provar_final_tem_as_provas_novas():
    p = Path(a.__file__).with_name("provar_final.sh").read_text(encoding="utf-8")
    assert all(f"    {n}) rj {n} " in p for n in a.PROVAS_NOVAS)


def test_falha_nao_se_explica_com_zero(eet, monkeypatch, capsys):
    (a.RAIZ / "ferramentas/ruim.py").write_text("print('humano = meio-orc: 34')\nprint('figura: 0 caso(s)')\nraise SystemExit(1)\n")
    monkeypatch.setattr(a, "NOVAS", {"feiticos": "ruim.py {jogo}"})
    roda(eet)
    assert "FALHOU: feiticos (humano = meio-orc: 34)" in capsys.readouterr().out
