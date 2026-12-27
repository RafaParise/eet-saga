"""tempo_do_livro.py: magias de mentira; o jogo de verdade e conferido por --provar."""
import struct

import tempo_do_livro as m


def spl(tipo, tempos, nome=1, texto=2):
    b = bytearray(0x72 + 0x28 * len(tempos))
    b[:8] = b"SPL V1  "
    struct.pack_into("<i", b, 8, nome)
    struct.pack_into("<H", b, 0x1C, tipo)
    struct.pack_into("<i", b, 0x50, texto)
    struct.pack_into("<IH", b, 0x64, 0x72, len(tempos))
    for k, t in enumerate(tempos):
        struct.pack_into("<H", b, 0x72 + 0x28 * k + 0x12, t)
    return bytes(b)


def test_tempos_de_todas_as_habilidades():
    assert m.tempos(spl(1, [1, 1, 3])) == [1, 1, 3]


def test_copia_do_inimigo_segue_a_magia_da_mesma_classe():
    # "Símbolo" de mago e de sacerdote: so o do sacerdote muda; a copia de mago fica como a de mago
    nomes = {"sppr706": ("símbolo", 2), "spwi811": ("símbolo", 1), "spwi899": ("símbolo", 1), "spwm123": ("símbolo", 2), "spwi212": ("imagem", 1), "uvw212": ("imagem", 2), "spin148": ("imagem", 4)}
    tempo = {"sppr706": 9, "spwi811": 9, "spwi899": 9, "spwm123": 9, "spwi212": 1, "uvw212": 1, "spin148": 1}
    muda = {"sppr706": (9, 3), "spwi212": (1, 2)}
    r = m.copias(nomes, tempo, muda, {"sppr706", "spwi811", "spwi212"})
    assert r == {"spwm123": (9, 3), "uvw212": (1, 2)}  # sem copia de mago a mudar, a do sacerdote segue a unica que ha; o poder inato (tipo 4) fica


def test_copia_que_ja_tem_outro_tempo_fica():
    nomes = {"spwi326": ("dissipar", 1), "effdm1": ("dissipar", 1), "effdm9": ("dissipar", 1)}
    assert m.copias(nomes, {"spwi326": 5, "effdm1": 5, "effdm9": 0}, {"spwi326": (5, 3)}, {"spwi326"}) == {"effdm1": (5, 3)}


def test_linha_do_texto():
    assert m.linha_certa("Nome\nTempo de Lançamento: 1\nÁrea: 1", 1, 4) == ["Tempo de Lançamento: 1", "Tempo de Lançamento: 4"]
    assert m.linha_certa("Tempo de Lançamento: 1 rodada", 1, 4) is None
    assert m.linha_certa("sem a linha", 1, 4) is None


def test_tph_troca_so_o_numero_esperado_e_leva_o_pergaminho():
    t = m.gerar([dict(arq="spwi212", velho=1, novo=2, linha=["Tempo de Lançamento: 1", "Tempo de Lançamento: 2"], itens=["scrl96"])])
    assert "COPY_EXISTING ~spwi212.spl~" in t and "COPY_EXISTING ~scrl96.itm~" in t
    assert "PATCH_IF uv_t = 1 BEGIN WRITE_SHORT" in t and "PATCH_IF uv_r = uv_velho BEGIN WRITE_LONG 0x54 uv_novo END" in t
