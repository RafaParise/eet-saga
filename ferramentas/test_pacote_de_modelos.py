"""Testes do pacote_de_modelos.py (P104), com BAMs montados aqui; nenhum jogo é lido."""
import struct
import sys
import zlib
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pacote_de_modelos as p


def bam(quadros, ciclos, centro=(3, 5), cor=7):
    """BAM V1 sem compressão: quadros = [(largura, altura, pontos)], ciclos = [[quadro, ...]]"""
    nf, nc = len(quadros), len(ciclos)
    of = 24
    op = of + 12 * nf + 4 * nc
    ol = op + 1024
    busca = [q for c in ciclos for q in c]
    dados, pos, cab = b"", ol + 2 * len(busca), b""
    for w, h, px in quadros:
        cab += struct.pack("<HHhhI", w, h, *centro, (pos + len(dados)) | 0x80000000)
        dados += bytes(px)
    n, cic = 0, b""
    for c in ciclos:
        cic += struct.pack("<HH", len(c), n)
        n += len(c)
    pal = bytes([cor, 1, 2, 0]) * 256
    return (b"BAM V1  " + struct.pack("<HBBIII", nf, nc, 0, of, op, ol) + cab + cic + pal
            + struct.pack(f"<{len(busca)}H", *busca) + dados)


UM = bam([(2, 1, [5, 6])], [[0]])


def test_igual_byte_a_byte():
    assert p.compara(UM, UM) == ("igual", 0, 0)


def test_paleta_ou_compressao_nao_e_desenho_novo():
    assert p.compara(bam([(2, 1, [5, 6])], [[0]], cor=9), UM) == ("mesmo desenho", 0, 0)
    assert p.compara(b"BAMCV1  " + struct.pack("<I", len(UM)) + zlib.compress(UM), UM) == ("mesmo desenho", 0, 0)


@pytest.mark.parametrize("outro", [
    bam([(2, 1, [5, 8])], [[0]]),                 # um ponto
    bam([(2, 1, [5, 6])], [[0]], centro=(4, 5)),  # o centro: o boneco pula de lugar
    bam([(2, 1, [5, 6])], [[0, 0]]),              # um quadro a mais
])
def test_outro_desenho(outro):
    assert p.compara(outro, UM)[0] == "outro desenho"


def test_direcao_completada_e_perdida():
    cheio = bam([(2, 1, [5, 6]), (1, 1, [0])], [[0], [0], [0]])
    furado = bam([(2, 1, [5, 6]), (1, 1, [0])], [[0], [1], [0xFFFF]])
    assert p.compara(cheio, furado) == ("outro desenho", 2, 0)
    assert p.compara(furado, cheio) == ("outro desenho", 0, 2)
    assert p.compara(UM, cheio) == ("outro desenho", 0, 2)   # movimentos a menos também se perdem
    assert p.compara(furado, None) == ("novo", 0, 0)


def test_quadro_de_um_ponto_e_direcao_sem_uso():
    """os corpos do jogo marcam assim as direções que não usam: contá-las como desenho acusou 873 perdas falsas por corpo"""
    ponto = bam([(2, 1, [5, 6]), (1, 1, [1])], [[0], [1]])
    limpo = bam([(2, 1, [5, 6]), (1, 1, [0])], [[0], [1]])
    assert p.compara(limpo, ponto)[1:] == (0, 0)


def test_quadro_que_nao_existe_e_acusado(tmp_path):
    ruim = bam([(2, 1, [5, 6])], [[0], [0, 1, 7], [0xFFFF]])
    assert p.quebrados(ruim) == [(1, 2)] and p.quebrados(UM) == []
    (tmp_path / "chfb1a1.bam").write_bytes(ruim)
    assert p.varre(tmp_path, {}.get)["CHFB1"] == {"novo": 1, "quebrado": 1}


def test_conserta_so_a_citacao_quebrada(tmp_path):
    q = [(2, 1, [5, 6]), (1, 2, [7, 8])]
    ruim, bom = bam(q, [[0], [1, 9, 0xFFFF], [9]]), bam(q, [[0], [1, 1, 0xFFFF], [0]])
    assert p.conserta(ruim) == bom and p.quebrados(bom) == [] and p.conserta(bom) == bom


def test_consertar_grava_fora_e_nunca_no_jogo_ou_no_pacote(monkeypatch, tmp_path):
    ruim = bam([(2, 1, [5, 6])], [[0, 3]])
    assert saida(monkeypatch, tmp_path, {}, {"a": ruim, "b": UM}) == 1
    a = [str(tmp_path / "pac"), str(tmp_path / "jogo"), "--consertar"]
    for dentro in ("pac/x", "jogo/override"):
        assert p.main([*a, str(tmp_path / dentro)]) == 2 and not (tmp_path / dentro).exists()
    p.main([*a, str(tmp_path / "fora")])
    assert [x.name for x in (tmp_path / "fora").iterdir()] == ["A.BAM"]
    assert (tmp_path / "pac/a.bam").read_bytes() == ruim


def test_varre_junta_por_letras_e_nao_engole_arquivo_ruim(tmp_path):
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub/chfb1a1.BAM").write_bytes(UM)
    (tmp_path / "chfb2a1.bam").write_bytes(UM)
    (tmp_path / "xxxx.bam").write_bytes(b"BAM V2  nada")
    g = p.varre(tmp_path, {"CHFB1A1": UM}.get)
    assert g["CHFB1"] == {"igual": 1} and g["CHFB2"] == {"novo": 1} and g["XXXX"] == {"ilegível": 1}
    assert p.varre(tmp_path, {"CHFB1A1": UM}.get, 4)["CHFB"] == {"igual": 1, "novo": 1}


def saida(monkeypatch, tmp_path, no_jogo, no_pacote):
    import chave_jogo

    class K:
        def __init__(self, jogo):
            pass

        def pega(self, n, t):
            return no_jogo[n]
    monkeypatch.setattr(chave_jogo, "K", K)
    (tmp_path / "jogo").mkdir()
    (tmp_path / "jogo/chitin.key").write_bytes(b"")
    (tmp_path / "pac").mkdir()
    for n, b in no_pacote.items():
        (tmp_path / "pac" / f"{n}.bam").write_bytes(b)
    return p.main([str(tmp_path / "pac"), str(tmp_path / "jogo")])


@pytest.mark.parametrize("no_jogo,no_pacote,espera", [
    ({"A": UM}, {"a": UM}, 0),
    ({}, {"a": UM}, 1),
    ({"A": UM}, {"a": bam([(1, 1, [9])], [[0]])}, 1),
    ({"A": UM}, {"a": b"lixo"}, 2),
    ({}, {}, 2),
])
def test_codigo_de_saida(monkeypatch, tmp_path, no_jogo, no_pacote, espera):
    assert saida(monkeypatch, tmp_path, no_jogo, no_pacote) == espera
