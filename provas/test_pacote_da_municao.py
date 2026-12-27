"""pacote_da_municao.py: a corda fica por cima da flecha colorida, e a pasta traz tudo o que o municao.tph chama"""
import re

import corda_do_arco as c
import flecha_na_cor as f
import pacote_da_municao as p
import pytest
from test_corda_do_arco import JOGO, precisa


@precisa
def test_pasta_inteira_e_ordem_certa(tmp_path):
    bams = p.gerar(JOGO, tmp_path)
    texto = (tmp_path / "municao.tph").read_text()
    for alvo in re.findall(r"%UV_MUN%/([\w.]+)~", texto):
        assert (tmp_path / alvo).exists(), alvo
    j = f.cb.Jogo(JOGO, f.EET)
    so_flecha = f.arcos(j) | f.bestas(j)
    assert set(so_flecha) <= set(bams) and {x.name for x in (tmp_path / "bam").iterdir()} == set(bams)
    for n in ("WQLBWSA.BAM", "WPLBWSAE.BAM", "WQLCBSX.BAM", "WPLCBSX.BAM"):
        novo, flecha = f.gc.le_quadros(bams[n]), f.gc.le_quadros(so_flecha[n])
        conta = lambda q, v: sum((x[0] == v).sum() for x in q[0])  # noqa: E731
        assert conta(novo, 20) == conta(flecha, 20) > 0, n
        assert conta(novo, c.CORDA) > conta(flecha, c.CORDA), n


if __name__ == "__main__":
    pytest.main([__file__])
