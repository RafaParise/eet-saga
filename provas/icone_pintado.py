"""icone_pintado.py - P127/P129 da EET: reparte o ícone de uma peça nas partes que a tinta pinta (metal, detalhe, principal, couro, corpo), para o ícone sair da mesma cor que o boneco.

O ícone é arte de cor fixa, sem partes. Cada ponto dele vai para a parte que melhor explica a cor (os 12 tons da cor original da parte) e o lugar (onde essa parte fica na figura do inventário,
que é o mesmo objeto noutra posição). O tom de cada ponto sai da ordem de claridade, casada com a da figura: pintados, os dois ficam com a mesma mistura de tons.
De que lado fica o cabo: o voto dos ícones do mesmo desenho pesa junto com a cor do próprio.
Usado por gerar_pintura_item.py. Não roda sozinho."""
import numpy as np

LUGAR, SIGMA, VIZINHO = 0.8, 0.07, 0.6  # peso do lugar contra a cor, raio do lugar (fração do comprimento), peso dos vizinhos


def lab(c):
    c = np.asarray(c, float) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[0.4124, 0.2126, 0.0193], [0.3576, 0.7152, 0.1192], [0.1805, 0.0722, 0.9505]]) / np.array([0.9505, 1, 1.089])
    f = np.where(x > 0.008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def coordenadas(xy, comprida):
    """o lugar de cada ponto sem depender de tamanho nem, na arma, de giro: ao longo do eixo maior e atravessado; no escudo e no elmo, a caixa"""
    xy = np.asarray(xy, float)
    if comprida:
        c = xy - xy.mean(0)
        _, v = np.linalg.eigh(np.cov(c.T))
        v = v[:, ::-1]
        c = c @ (v * np.where(v[1] < 0, -1, 1))  # sempre de cima para baixo: o lado de um ícone se compara com o do outro
        larg = np.ptp(c[:, 0]) or 1
        return np.stack([(c[:, 0] - c[:, 0].min()) / larg - 0.5, (c[:, 1] - (c[:, 1].min() + c[:, 1].max()) / 2) / larg], 1)
    lo, hi = xy.min(0), xy.max(0)
    return (xy - lo) / np.maximum(hi - lo, 1) - 0.5


def custos(cor, xy, figura, graus, comprida):
    """{lado: [(custo médio, custo de cada ponto em cada parte), ...]}; na arma, lado -1 = de ponta-cabeça em relação à figura"""
    partes = sorted(figura)
    L = lab(cor)
    pc = []
    for p in partes:
        r = lab(graus[p])
        r = np.concatenate([r[:-1] + (r[1:] - r[:-1]) * t for t in (0, 1 / 3, 2 / 3)] + [r[-1:]])  # entre um tom e outro também vale
        pc.append(np.sqrt((((L[:, None] - r[None]) * (0.6, 1, 1)) ** 2).sum(-1)).min(1))  # a claridade pesa menos: a luz do ícone não é a da figura
    pc = np.stack(pc, 1) / 10
    todos = coordenadas(np.concatenate([figura[p][0] for p in partes]), comprida)
    dono = np.concatenate([np.full(len(figura[p][0]), i) for i, p in enumerate(partes)])
    passo = max(1, len(todos) // 500)
    uv, out = coordenadas(xy, comprida), {}
    for su, sv in ((1, 1), (-1, 1), (1, -1), (-1, -1)) if comprida else ((1, 1), (-1, 1)):
        k = np.exp(-(((uv * (su, sv))[:, None] - todos[None, ::passo]) ** 2).sum(-1) / (2 * SIGMA ** 2))
        f = np.stack([k[:, dono[::passo] == i].sum(1) for i in range(len(partes))], 1) + 1e-6
        custo = pc - LUGAR * np.log(f / f.sum(1, keepdims=True) + 0.03)
        out.setdefault(su if comprida else 1, []).append((custo.min(1).mean(), custo))
    return {s: min(x, key=lambda y: y[0]) for s, x in out.items()}


def reparte(cor, xy, figura, graus, comprida):
    """cor (N,3) e xy (N,2) dos pontos do ícone; figura = {parte: (pontos (M,2), tons (M,) de 0 a 11)}; graus = {parte: 12 cores}.
    Devolve (preferência, {lado: (parte, tom) de cada ponto}): preferência positiva = o ícone está do mesmo lado que a figura; quem chama soma o voto dos outros e escolhe"""
    c = custos(cor, xy, figura, graus, comprida)
    return c[-1][0] - c[1][0] if -1 in c else 0.0, {s: _pinta(x, xy, figura, lab(cor)[:, 0]) for s, (_, x) in c.items()}


def _pinta(custo, xy, figura, claro):
    partes = sorted(figura)
    ix = np.asarray(xy, int) + 1
    grade = np.full(ix.max(0) + 2, -1)
    dono = custo.argmin(1)
    for _ in range(4):
        grade[ix[:, 0], ix[:, 1]] = dono
        viz = np.stack([grade[ix[:, 0] + dx, ix[:, 1] + dy] for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy], 1)
        dono = (custo - VIZINHO * np.stack([(viz == i).sum(1) for i in range(len(partes))], 1) / 4).argmin(1)
    tom = np.zeros(len(claro), int)
    for i, p in enumerate(partes):
        meus = np.flatnonzero(dono == i)
        if len(meus):
            alvo = np.sort(figura[p][1])
            tom[meus[np.argsort(claro[meus], kind="stable")]] = alvo[((np.arange(len(meus)) + 0.5) / len(meus) * len(alvo)).astype(int)]
    return np.array(partes)[dono], tom
