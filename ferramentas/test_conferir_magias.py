"""magia fora das listas: o poder de criatura que o 2230 nomeou so passa se estiver escondido da escolha do mago"""
import json

import conferir_magias as c


class Jogo:
    def __init__(self, tabela):
        self.tabela = tabela

    def ler(self, n, tipo):
        return self.tabela.encode() if (n, tipo) == ("hidespl", "2da") else b""


CABECA = "2DA V1.0\n0\n IS_HIDDEN IS_FINAL IS_REMOVED\n"


def test_nomeado_so_passa_escondido(tmp_path):
    l = Jogo(CABECA + "SPWI944 1 0 0\nSPWI945 0 0 0\nSPWI950 1 0 0\n")
    assert c.nomeados(l, tmp_path) == set()  # sem o 2230
    (tmp_path / "univo_eet/poderes").mkdir(parents=True)
    (tmp_path / "univo_eet/poderes/textos.json").write_text(json.dumps({"spwi944": {"muda": ["nome"]}, "spwi945": {"muda": ["nome"]}, "spwi946": {"muda": ["nome"]}, "spwi950": {"muda": ["texto"]}}))
    assert c.nomeados(l, tmp_path) == {"spwi944"}
    m = {n: (1, 1, n, 0) for n in ("spwi944", "spwi945", "spwi946", "spwi950")}
    assert [n for n, _, mot in c.levantar(m, set(), c.nomeados(l, tmp_path))[1] if mot is None] == ["spwi945", "spwi946", "spwi950"]
