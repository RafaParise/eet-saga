import json
import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import texto_efeito as t
import textos_certos as tc

FOTO = Path.home() / "Jogos/_leitura-24dez"
CASOS = json.loads(t.MOTIVOS.read_text(encoding="utf-8"))


def test_o_tph_do_git_e_o_que_a_lista_gera():
    assert tc.TPH.read_text(encoding="utf-8") == tc.gerar(CASOS)


def test_todo_feitico_por_corrigir_esta_no_remendo_e_uma_vez_so():
    nomes = [n for _s, _c, ns in tc.por_feitico(CASOS) for n in ns]
    assert len(nomes) == len(set(nomes))
    assert set(nomes) == {n for c in CASOS if c["destino"] == "texto" for n in c["feiticos"]}
    for c in CASOS:
        if c["destino"] == "arquivo":
            assert any(n in tc.ARQUIVOS for n in (*c["feiticos"], {"redemoinho": "whirlw", "salamandra": "plysala"}.get(c["conserto"], "?"))), c


def test_texto_proprio_sai_antes_de_o_comum_mudar():
    ordem = [so for so, _c, _n in tc.por_feitico(CASOS)]
    assert ordem == sorted(ordem, reverse=True) and any(ordem)


def test_troca_so_a_linha_com_o_valor_esperado():
    linha, = tc.edicoes({"campo": "alcance", "texto": "4,5 metros (x)", "novo": "3 metros"})
    er = re.search(r"de = ~(.*?)~", linha)[1].replace(r"\(", "\0").replace(r"\)", "\1").replace("(", r"\(").replace(")", r"\)").replace("\0", "(").replace("\1", ")")
    assert re.search(er, "Nível: 3\nAlcance: 4,5 metros (x) \nDuração: 1", re.M)
    assert not re.search(er, "Alcance: 14,5 metros (x)", re.M) and not re.search(er, "Alcance: 5 metros", re.M)


@pytest.mark.parametrize("ruim", ["50% de chance", "til ~"])
def test_porcento_e_til_nao_entram_calados(ruim):
    with pytest.raises(ValueError):
        tc.edicoes({"campo": "teste", "texto": "x", "junta": ruim})


@pytest.mark.skipif(not (FOTO / "weidu").is_file(), reason="sem o jogo neste aparelho")
def test_weidu_instala_repete_e_desinstala(tmp_path):
    assert tc.provar(FOTO, tmp_path / "mini", CASOS) == 0


@pytest.mark.skipif(not (FOTO / "weidu").is_file(), reason="sem o jogo neste aparelho")
def test_texto_que_mudou_fica_como_esta_e_o_weidu_avisa(tmp_path, capfd):
    errado = [{**c, "texto": "999 metros"} if c["feiticos"] == ["spwi207"] else c for c in CASOS]
    assert tc.provar(FOTO, tmp_path / "mini", errado) == 1
    assert "spwi207.spl sem a linha esperada" in capfd.readouterr().err.lower()
