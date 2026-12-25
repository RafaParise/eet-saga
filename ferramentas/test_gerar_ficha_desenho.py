import struct

import auditar_itens_texto as ait
import gerar_ficha_desenho as g


def test_medida_do_item_nao_confunde_com_alcance():
    assert g.medidas("Uma lança de 2,5 metros.\nAlcance: 30 metros\nO raio de luz vai a 9 m") == ["2,5 metros"]


def test_material_e_cor_so_por_palavra_inteira():
    assert g.cita("lâmina de aço e osso, em ouropel", g.MATERIAL) == ["aço", "osso"] and g.cita("Azulejo verde", g.COR) == ["verde"]


def test_tinta_propria_so_dos_efeitos_de_equipar():
    b = bytearray(0x72 + 96)
    struct.pack_into("<IHH", b, 0x6A, 0x72, 1, 1)
    for i, (cor, parte) in enumerate(((9, 4), (47, 2))):
        struct.pack_into("<HBBII", b, 0x72 + 48 * i, 7, 1, 0, cor, parte)
    assert g.cores_do_item(bytes(b)) == {2: 47}


def test_texto_do_item_le_cada_campo_na_linha_dele():
    t = "PACA0: bônus +3\nDano: 1D8 +3 (corte)\nPeso: 12\nFator de Velocidade: 4\nRequer:\n 18 Força\nO dano: 2d6 da história"
    assert ait.texto(t) == {"Acerto": 3, "Dano": (1, 8, 3), "Peso": 12, "Velocidade": 4, "Força": 18}
