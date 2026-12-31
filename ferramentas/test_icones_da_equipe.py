"""Testes do icones_da_equipe.py (P382): a tinta troca so o que diz, o desenho novo tem transparencia, e cor de fora da ficha reprova."""
from PIL import Image

import icones_da_equipe as i
from bam_foto import cru
from iwd2_ui import gravar_bam

GRAUS = {c: [(255 - 20 * k, 10, 10) if c == 195 else (10, 10, 255 - 20 * k) for k in range(12)] for c in range(256)}


def test_a_tinta_so_troca_o_grupo_pedido():
    im = Image.new("RGBA", (3, 1))
    im.putdata([(150, 90, 20, 255), (120, 120, 120, 255), (0, 0, 0, 0)])
    b = i.tingir(gravar_bam([[im]]), {"quente": 195}, GRAUS)
    _, p, pal = cru(b, 0)
    assert pal[p[0]][0] > 200 and pal[p[0]][1] == 10
    assert max(pal[p[1]]) - min(pal[p[1]]) < 12 and p[2] == 0


def test_os_desenhos_tem_fundo_transparente_e_o_tamanho_do_jogo():
    for f in i.DESENHOS.values():
        im = f(GRAUS)
        assert im.size == (64, 64) and im.getpixel((0, 0))[3] == 0 and 400 < sum(v > 0 for v in im.getchannel("A").getdata()) < 3000


def test_cor_de_fora_icone_repetido_e_icone_que_falta_reprovam():
    dono, ficha = "OGBERSER", {"OGBERSER": (136, 195)}
    f = lambda x, b: " | ".join(i.faltas({"a": {"dono": dono, **x}, "b": {"dono": dono}}, ficha, b))  # noqa: E731
    assert f({"tinta": {"quente": 195}}, {"a": b"1", "b": b"2"}) == ""
    assert "a cor 27" in f({"tinta": {"quente": 27}}, {"a": b"1", "b": b"2"})
    assert f({"cores": {"metal": 27}, "cor_da_historia": {"27": "prata"}}, {"a": b"1", "b": b"2"}) == ""
    assert "igual ao de a" in f({}, {"a": b"1", "b": b"1"}) and "b: sem icone" in f({}, {"a": b"1"})
