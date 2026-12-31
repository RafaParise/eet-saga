import struct

import bam_foto
import gerar_aparencias as g
import iwd2_ui
from PIL import Image


def test_magia_tira_a_tinta_velha_antes_da_nova():
    b = g.magia(4, 0x7B)
    o, n = struct.unpack_from("<I", b, 0x6A)[0], struct.unpack_from("<H", b, 0x72 + 0x1E)[0]
    assert (o, n, len(b)) == (0x9A, 2, 0x9A + 2 * 0x30)
    efeitos = [struct.unpack_from("<HBBIIB", b, o + 0x30 * i) for i in range(n)]
    assert efeitos == [(337, 1, 0, 4, 7, 9), (7, 1, 0, 0x7B, 4, 9)]


def test_troca_so_a_chave_inteira():
    ini = "resref=CHMW\nresref_paperdoll=CHMW\n"
    assert g.troca(ini, resref="VA4W") == "resref=VA4W\nresref_paperdoll=CHMW\n"
    assert g.valor(ini, "resref_paperdoll") == "CHMW" and g.valor(ini, "falta") == ""


def test_bam_vai_e_volta_apertado():
    im = Image.new("RGBA", (9, 5), (200, 10, 10, 255))
    b = iwd2_ui.gravar_bam([[im]])
    for x in (b, g.aperta(b)):
        assert bam_foto.cru(x, 0)[0] == (9, 5) and bam_foto.ciclos(x) == [[0]]
    assert g.aperta(g.aperta(b)) == g.aperta(b)


def test_cada_boneco_do_bg1_tem_numero_so_dele():
    assert len(g.BG1) == len(set(g.BG1.values())) == 46


def test_mascaras_repartem_cada_ponto_numa_parte_so():
    im = Image.new("RGBA", (3, 1), (0, 0, 0, 0))
    b = bytearray(iwd2_ui.gravar_bam([[im]]))
    d = struct.unpack_from("<I", b, struct.unpack_from("<I", b, 12)[0] + 8)[0] & 0x7FFFFFFF
    b[d:d + 3] = bytes((4, 0x04 + 12 * 6 + 11, 1))  # metal no 1o tom, cabelo no ultimo, sombra
    m = g.mascaras(bytes(b))
    assert [x[0] for x in m] == [1, 0, 0, 0, 0, 0, 0] and m[6][1] == 12 and m[0][2] == 13


def test_bam_da_cor_abre_igual_ao_que_entrou():
    a, b = bytes(g.TELA[0] * g.TELA[1]), bytes([0, 5, 12, 0] * (g.TELA[0] * g.TELA[1] // 4))
    x = g.bam_da_cor([g.rle(a), g.rle(b)], [(i, 2 * i, 3 * i) for i in range(12)])
    assert bam_foto.cru(x, 0)[1] == a and bam_foto.cru(x, 1)[1] == b
    assert bam_foto.cru(x, 1)[2][5] == (4, 8, 12)


def test_numero_de_cada_corpo_e_so_dele():
    corpos = [g.numero(r, s, c) for r in range(len(g.RACAS)) for s in (0, 1) for c in range(len(g.CLASSES))]
    mantos = [0x6220 + 0x10 * r + 4 * s + n for r in range(6) for s in (0, 1) for n in range(3)] + [b + 4 * s + n for _, b in g.MANTO_NOVO.values() for s in (0, 1) for n in range(3)]
    todos = corpos + mantos + list(g.BG1.values())
    assert len(set(todos)) == len(todos)


def test_numeros_do_gerador_de_corpos_sao_os_da_lista():
    import gerar_corpos as c
    for r, (ele, ela) in enumerate(g.RACAS[6:], 6):
        assert [c.NOVAS[ele], c.NOVAS[ela]] == [g.numero(r, s, 0) & 0xFF for s in (0, 1)]
        assert set(c.SO[ele]) == set(c.SO[ela]) and ("W" not in c.SO[ele] or r in g.MANTO_NOVO)


def test_flecha_do_corpo_que_a_propria_montagem_poe(monkeypatch):
    """25/12: numa copia limpa o WHM24 ainda nao existe no jogo; a flecha tem de usar o corpo desta montagem"""
    import flecha_na_corda as fl
    import gerar_aparencias as g
    import gerar_corpos as gc

    class F:
        def pega(self, n):
            if n == "WHM24SA":
                raise KeyError(n)
            return n

        def tem(self, n, t):
            return n != "WHM24SA"

    F.k, F.jogo = None, None
    monkeypatch.setattr(fl, "elmos_de_fabrica", lambda k, jogo: None)
    monkeypatch.setattr(fl, "CORPO", {})
    monkeypatch.setattr(gc, "RACAS", {})
    monkeypatch.setattr(gc, "le_quadros", lambda b: b)
    monkeypatch.setattr(gc, "grava_bam", lambda *a: a)
    monkeypatch.setattr(g, "le", lambda f, o: ("lido", o))
    vistos = []
    monkeypatch.setattr(fl, "antigos", lambda pega, tem: vistos.extend(pega(n) for n in ("WPLBWSA", "WHM24SA")) or [])
    g.flechas(F(), {"WHM24SA": ("b", "CHMS5SA")})
    assert vistos == ["WPLBWSA", ("lido", ("b", "CHMS5SA"))]
