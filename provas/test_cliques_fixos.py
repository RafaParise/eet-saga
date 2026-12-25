import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cliques_fixos as c

UI = """
menu
{
	name 'GRANDE'
	align center center
	label
	{
		area 0 0 1024 768
	}
	button
	{
		area 102 100 200 40
		text 'OK_BUTTON'
	}
}
menu
{
	name 'PEQUENO'
	align center center
	label
	{
		area 0 0 400 300
	}
	button
	{
		area 100 200 200 40
		text 'DONE_BUTTON'
	}
}
menu
{
	name 'RODAPE'
	align center bottom
	offset 0 -10
	label
	{
		area 0 0 1024 214
	}
	button
	{
		area 0 0 40 40
		text 'FICHA'
	}
}
"""


def test_janela_pequena_e_centrada_pelo_tamanho_dela():
    m = c.menus(UI)
    assert c.centro(m, "GRANDE", 1) == (349, 112)      # aqui x = 160 + X*0,9375 vale
    assert c.centro(m, "PEQUENO", 1) == (640, 426)     # e aqui daria (348, 206), fora do botao
    assert c.centro(m, "RODAPE", 1) == (179, 529)


def test_o_que_ha_embaixo_do_clique():
    m = c.menus(UI)
    assert [x[0] for x in c.embaixo(m, 640, 426)] == ["PEQUENO"]
    assert c.embaixo(m, 640, 426, ["GRANDE"]) == []
