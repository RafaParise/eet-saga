"""os dezenove desenhos: cada elemento da tabela tem o seu, a volta fecha em 12 quadros sem pulo, nenhum fica vazio nem igual a outro"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import brilho_elemental as b
import desenhos_elementais as d
import elemento_da_magia as m


def brilho():
    yy, xx = np.mgrid[:61, :61]
    q = np.stack([np.clip(1.4 - np.hypot(yy - 30, xx - 30) / 16, 0, 1) * c for c in (200, 40, 255)], 2)
    return [(q, 30, 30)] * 36, [list(range(12)), list(range(12, 24)), list(range(24, 36))]


def cheio(q):
    c, x, y = q
    out = np.zeros((2 * d.LADO, 2 * d.LADO, 3))
    out[d.LADO - y:d.LADO - y + c.shape[0], d.LADO - x:d.LADO - x + c.shape[1]] = c
    return out


def test_toda_referencia_tem_desenho():
    usados = {v for v, _ in m.EFEITO.values()} | set(m.DANO.values()) | set(m.REFERENCIA.values()) | set(m.REFERENCIA_SACERDOTE.values()) | set(m.DECIDIDO.values()) | {e for _, e in m.NOME}
    assert usados <= set(b.LETRAS) and set(b.LETRAS) == set(d.CORES) | {"fogo"} and len(b.NOMES) == 20


def test_volta_fecha_e_cada_um_e_um():
    vistos = {}
    for el in d.CORES:
        cima, ciclos = d.desenhar(brilho(), el)
        assert len(cima) == 36
        volta = [cheio(cima[k]) for k in ciclos[1]]
        passos = [np.abs(volta[k] - volta[(k + 1) % 12]).mean() for k in range(12)]
        assert min(passos) > 0, el  # todo elemento se mexe
        if el != "raio":  # o raio salta de proposito
            assert passos[11] < 1.8 * np.median(passos), (el, passos)  # a emenda nao pula
        vistos[el] = volta[0]
        assert volta[0].max() > 90, el
        assert cheio(cima[35]).sum() < 0.6 * cheio(cima[24]).sum(), el  # fecha sumindo
    nomes = list(vistos)
    assert all(np.abs(vistos[p] - vistos[q]).mean() > 0.3 for i, p in enumerate(nomes) for q in nomes[:i])


def test_pedra_nao_parece_brasa():
    """o motor SOMA a cor a do chao: o marrom de antes virava laranja vivo, igual ao fogo (visto em partida, 30/12)"""
    chao = np.array((120, 95, 65))
    vivo = lambda c: (lambda s: (s.max() - s.min()) / s.max())(np.minimum(chao + c, 255))  # noqa: E731
    fogo = b.ELEMENTOS["fg"][2]
    for k in (2, 3):
        assert vivo(d.CORES["pedra"][k]) < 0.42 < 0.5 < vivo(fogo[k]), k
