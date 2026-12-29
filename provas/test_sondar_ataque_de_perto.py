"""sondar_ataque_de_perto.py: a conta e os arquivos, sem abrir o jogo"""
import struct
from pathlib import Path

import pytest
import sondar_ataque_de_perto as p

COPIA = Path.home() / "Jogos/_prova-luth1"


def tudo(muda=lambda i, k, v: v):
    a, b = [c[7] for c in p.CASOS] + [1], [c[8] or c[7] for c in p.CASOS] + [2]
    por = {k: a for k in (0, 1)} | {p.VAI + k: b for k in range(p.LEITURAS)} | {p.VEM + k: a for k in range(p.LEITURAS)}
    return {k: [muda(i, k, x) for i, x in enumerate(v)] for k, v in por.items()}


ROLOU = [c[7] * 10 for c in p.CASOS]
SEG = 10 * p.m.RODADA


def test_certo():
    assert p.julgar(tudo(), ROLOU, SEG)[1:] == (0, 0)


def test_sem_o_bloco_reprova():
    assert p.julgar(tudo(lambda i, k, v: 2 if i == 1 else v), ROLOU, SEG)[2] == 1
    assert p.julgar(tudo(lambda i, k, v: 2 if i == p.N else v), ROLOU, SEG)[2] == 1
    assert p.julgar(tudo(), [40 if i == 7 else x for i, x in enumerate(ROLOU)], SEG)[2] == 1


def test_sem_leitura_e_falta():
    assert p.julgar({}, ROLOU, SEG)[1] == p.N + 1
    assert p.julgar(tudo(), ROLOU, 0)[1] == p.N


def test_demora_e_o_que_se_viu_no_caminho():
    assert p.virou(tudo(lambda i, k, v: 1 if k in (p.VAI, p.VAI + 1) else v), 1, p.VAI, 2) == (.75, [1, 2])


def test_junta_poe_antes():
    assert p.junta(b"SC\nCR\nA\nCR\nSC\n", b"SC\nCR\nB\nCR\nSC\n") == b"SC\nCR\nA\nCR\nCR\nB\nCR\nSC\n"


@pytest.mark.skipif(not (COPIA / "chitin.key").exists(), reason="precisa do jogo")
def test_marca_so_acrescenta_um_efeito_e_as_habilidades_seguem_com_os_delas():
    from armas_de_longe import Leitor
    l = Leitor(COPIA)
    def de(b):  # noqa: E306
        ha, hn, fo, fi, n = (*struct.unpack_from("<IH", b, 0x64), *struct.unpack_from("<IHH", b, 0x6A))
        ef = lambda i, k: [b[fo + 48 * z:fo + 48 * z + 48] for z in range(i, i + k)]  # noqa: E731
        return ef(fi, n), [ef(*struct.unpack_from("<HH", b, ha + 0x38 * h + 0x1E)[::-1]) for h in range(hn)]
    for n in p.ARMAS.values():
        b = l.ler(n.lower(), "itm")
        (v1, h1), (v2, h2) = de(b), de(p.com_marca(b))
        assert v2[:-1] == v1 and h1 == h2 and struct.unpack_from("<H", v2[-1])[0] == 328 and v2[-1][44:] == b"\1\0\0\0", n
