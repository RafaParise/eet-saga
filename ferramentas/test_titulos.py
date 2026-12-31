"""o conferente dos títulos acusa cada tipo de erro (sem abrir o jogo)"""
import collections
import copy
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import titulos as t  # noqa: E402

BASE = {"titulo": "Gatuno de Tethir", "veredito": "título e toque", "jogo": [[1, "Floresta de Tethir"]], "toque": "+10 em X e -1 em Y", "toque_de": "o livro", "ja_tem": ["spin1"],
        "livro": ["CBE", "04792", "Huntsman"], "obs": ""}
JOGO = {"coran": {"nome": "Coran", "classes": collections.Counter({"ladrão": 1}), "poderes": {"spin1"}, "fichas": 1}}


def rodar(tmp_path, seis=(), **muda):
    x = {**copy.deepcopy(BASE), **muda}
    return t.conferir({"recrutaveis": {"coran": x}, "seis": list(seis)}, JOGO, lambda n: "veio da  Floresta\nde Tethir", livro=lambda _: "<title>HUNTSMAN</title>", bios=tmp_path)


def test_certo(tmp_path):
    assert rodar(tmp_path) == []


@pytest.mark.parametrize("muda,parte", [
    ({"jogo": [[1, "Cormyr"]]}, "não diz"), ({"jogo": []}, "sem fonte no jogo"), ({"toque": "+10 em X"}, "só com ganho"), ({"toque_de": ""}, "sem fonte"),
    ({"ja_tem": ["spin9"]}, "não está em todas"), ({"livro": ["CBE", "1", "Archer"]}, "não foi lida"), ({"titulo": "x" * 27}, "não cabe"), ({"veredito": "fica"}, "não combina"), ({"veredito": "título"}, "não combinam")])
def test_acusa(tmp_path, muda, parte):
    assert any(parte in r for r in rodar(tmp_path, **muda))


def test_acusa_quem_falta_sobra_e_repete(tmp_path):
    rec = {"xan": copy.deepcopy(BASE), "bob": {**copy.deepcopy(BASE), "ja_tem": []}}
    r = t.conferir({"recrutaveis": rec, "seis": []}, JOGO, lambda n: "Floresta de Tethir", livro=lambda _: "huntsman", bios=tmp_path)
    assert {"coran: recrutável sem linha na lista", "xan: na lista, e não é recrutável", "título repetido: Gatuno de Tethir"} <= set(r)


def test_biografia_dos_seis(tmp_path):
    (tmp_path / "A.txt").write_text("a rocha a tratou\ncomo filha", encoding="utf-8")
    s = {"ficha": "A", "quem": "V", "titulo": "Filha da Rocha", "outra": "Sombra", "trechos": ["tratou como filha"], "porque": ""}
    assert rodar(tmp_path, [s]) == []
    assert any("a biografia não diz" in r for r in rodar(tmp_path, [{**s, "trechos": ["nada disso"]}]))


def test_documento_em_dia():
    """todo título dos dados está no documento gerado"""
    d, doc = json.loads(t.DADOS.read_text(encoding="utf-8")), t.DOC.read_text(encoding="utf-8")
    assert [x["titulo"] for x in [*d["recrutaveis"].values(), *d["seis"]] if x["titulo"] and f"**{x['titulo']}**" not in doc] == []
