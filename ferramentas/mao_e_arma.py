#!/usr/bin/env python3
"""mao_e_arma.py - P117 da EET, só a medida: em cada quadro, quantos pontos separam o cabo da arma da mão do corpo? (só lê)

O cabo sai da IMAGEM, é estimativa: o meio da pele (cores 40 a 51 da paleta) que a arma toca no corpo de REFERÊNCIA do conjunto (WQL no humano,
WQN na humana, WQM no elfo, WQS no anão). Duas contas, por quadro, em volta do ponto do pé:
  ARMA  o quadro da arma saiu do lugar: canto dele contra o canto do quadro de origem na escala da raça (só raça nova, tabela RACAS do gerar_corpos.py)
        O malho (2080) nao e copia na escala: cada corpo tem o seu, redesenhado da alabarda (HB) dele, com cabeca nova e cabo curto; o canto muda de proposito. Nele se mede
        a haste: cada ponto dela contra a alabarda do mesmo corpo, no mesmo quadro (29/12: 57 acusados pelo canto, 0 pontos de desvio na haste, em 19 conjuntos)
  MÃO   do cabo, na escala da raça, ao ponto mais perto do corpo medido: acusa arma solta no ar
Uso: python3 mao_e_arma.py JOGO [--ferramentas PASTA] [--so ZOM,CDF] [--limite 3] [--parte 10] [--originais PASTA...] [--motivos JSON] [--json SAIDA] [--md SAIDA] [--processos 2]
  --limite   pontos, na escala do humano (o meio-ogro ganha mais, o kobold menos); --parte  % dos quadros medidos acima do limite que reprova o movimento
  --originais  os jogos comprados: corpo e arma iguais byte a byte em todos eles ganham o motivo "de fábrica"; se um deles tem outro desenho do corpo,
               a linha continua acusada e diz em qual jogo está o outro
  --motivos  {"MÃO CDFB1 A1 S1": "por quê"}; a chave aceita *
Saída 0 = nada sem motivo; 1 = há desalinhado; 2 = não deu para ler. Só códigos e números na saída: nenhuma imagem do jogo.
"Sem par" é quadro do corpo que a arma não tem; é CURTO no cobertura_bonecos.py, aqui só aparece no JSON.
NÃO prova: arma por cima do tronco quando a mão está em outro ponto do corpo, o que o motor desenha por cima do quê, flecha na corda (P105), nem os corpos do BG1 (família WP*, sem corpo de referência). Isso é foto.
"""
import argparse
import collections
import fnmatch
import hashlib
import json
import math
import struct
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from cobertura_bonecos import TOCA

# a guerreira humana de nível 1 usa luva: só 9 dos 126 quadros do A1 mostram a pele no cabo; a de nível 2 mostra 113
REFERENCIA = {"WQL": "CHMB1", "WQN": "CHFB2", "WQM": "CEMB1", "WQS": "CDMB1"}
# movimento: (boneco de arma, letra a mais do arquivo) que o representa; a pose da mão é do movimento, não da arma
GOLPES = {**dict.fromkeys(("A1", "A3", "A5"), (("S1", ""),)), **dict.fromkeys(("A2", "A4", "A6"), (("S2", ""),)),
          **dict.fromkeys(("A7", "A8", "A9"), (("S1", ""), ("S1", "O"))), "SA": (("BW", ""),), "SX": (("CB", ""),), "SS": (("SL", ""),),
          **dict.fromkeys(("G1", *(f"G1{i}" for i in range(1, 10))), (("S1", ""), ("S2", "")))}
TOQUE, LONGE = 1.5, 99.0
MALHO, FONTE, HASTE = "UVMAL0", "HB", (52, 64)  # o item do malho, a arma de que ele foi desenhado e as cores do cabo (faixa 4)


def pontos(q, de, ate=256):
    """os pontos de cor de..ate-1 do quadro (matriz, cx, cy), em volta do pé"""
    m, cx, cy = q
    y, x = np.nonzero((m >= de) & (m < ate))
    return np.stack([x - cx, y - cy], 1).astype(float)


def pele(corpo, elmo):
    """a pele do boneco fora do lugar do elmo: é onde a mão de fora da luva aparece"""
    p = pontos(corpo, 40, 52)
    if elmo is not None and len(h := pontos(elmo, 2)) > 5:
        meio, raio = (h.min(0) + h.max(0)) / 2, np.ptp(h, axis=0).max() / 2
        p = p[np.hypot(*(p - meio).T) > raio + 2]
    return p


def cabo(arma, corpo, elmo):
    """o meio da pele que a arma toca, ou None (mão atrás do corpo, de luva, arma escondida)"""
    a, p = pontos(arma, 2), pele(corpo, elmo)
    if len(a) < 3 or not len(p):
        return None
    perto = p[np.sqrt(((p[:, None] - a[None]) ** 2).sum(2).min(1)) <= TOQUE]
    return perto.mean(0) if len(perto) else None


def ate_o_corpo(onde, corpo):
    """do cabo ao ponto mais perto do corpo (a sombra, cores 0 a 3, não conta)"""
    p = pontos(corpo, 4)
    return float(np.hypot(*(p - onde).T).min()) if len(p) else LONGE


def moldura(q):
    """(x0, y0, x1, y1) do retângulo do quadro em volta do pé"""
    (h, w), cx, cy = q[0].shape, q[1], q[2]
    return -cx, -cy, w - cx, h - cy


def molduras(b):
    """([retângulo de cada quadro], ciclos) só do cabeçalho de um BAM V1: não abre desenho nenhum"""
    if b[:4] == b"BAMC":
        b = zlib.decompress(b[12:])
    if b[:8] != b"BAM V1  ":
        raise ValueError("não é BAM V1")
    nf, nc = struct.unpack_from("<HB", b, 8)
    of, _, ol = struct.unpack_from("<3I", b, 12)
    qs = [(-cx, -cy, w - cx, h - cy) for w, h, cx, cy in (struct.unpack_from("<HHhh", b, of + 12 * i) for i in range(nf))]
    cic = [struct.unpack_from("<HH", b, of + 12 * nf + 4 * i) for i in range(nc)]
    return qs, [list(struct.unpack_from(f"<{n}H", b, ol + 2 * p)) for n, p in cic]


def saiu(nova, origem, sx, sy):
    """quanto o canto da arma nova está longe do canto da arma de origem na escala; None = a origem não tem desenho ali"""
    if (origem[2] - origem[0]) * (origem[3] - origem[1]) <= 1:
        return None
    return float(max(abs(n - o * s) for n, o, s in zip(nova, origem, (sx, sy, sx, sy))))


def haste_fora(nova, fonte):
    """quanto a haste da arma redesenhada sai de cima da arma de que ela foi feita; None = o quadro nao mostra a haste ou a fonte"""
    a, b = pontos(nova, *HASTE), pontos(fonte, 2)
    if len(a) < 4 or len(b) < 4:
        return None
    return float(np.sqrt(((a[:, None] - b[None]) ** 2).sum(2).min(1)).max())


def pares(*bams):
    """(ciclo, posição, quadro de cada um) dos quadros que todos têm; e quantos do primeiro ficaram sem par"""
    out, sem = [], 0
    cic = [b[1] for b in bams]
    for i, c in enumerate(cic[0]):
        n = min((len(x[i]) if i < len(x) else 0) for x in cic)
        sem += len(c) - n
        out += [(i, k, *(b[0][x[i][k]] for b, x in zip(bams, cic))) for k in range(n)]
    return out, sem


def resumo(ds, limite, sem):
    v = np.array(ds, float)
    return {"quadros": len(v), "acima": int((v > limite).sum()), "metade": round(float(np.median(v)), 1), "pior": round(float(v.max()), 1), "sem par": sem} if len(v) else None


class Medidor:
    """le(nome) -> (quadros, ciclos) ou None; cantos(nome) -> (retângulos, ciclos) ou None; racas = {conjunto novo: (conjunto de origem, sx, sy)}"""

    def __init__(self, le, racas, limite=3.0, cantos=None, malho=None):
        self.malho = malho
        self.le, self.racas, self.limite, self.memo = le, racas, limite, {}
        self.cantos = cantos or (lambda n: (b := le(n)) and ([moldura(q) for q in b[0]], b[1]))

    def origem(self, alt):
        return self.racas.get(alt, (alt, 1.0, 1.0))

    def cabos(self, de, letras, extra, mov):
        """{(ciclo, posição): cabo} no corpo de referência"""
        k = de, letras, extra, mov
        if k not in self.memo:
            ref, elmo_mov = REFERENCIA.get(de), "G1" if mov.startswith("G1") else mov
            bs = [self.le(n) for n in (f"{ref}{mov}", f"{de}{letras}{extra}{elmo_mov}", f"{de}H0{elmo_mov}")] if ref else [None]
            out = {}
            if all(bs):
                for i, q, corpo, arma, elmo in pares(*bs)[0]:
                    c = cabo(arma, corpo, elmo)
                    if c is not None:
                        out[i, q] = c
            self.memo[k] = out
        return self.memo[k]

    def corpo(self, prefixo, alt):
        """[(MÃO, prefixo, movimento, arma, números)]"""
        de, sx, sy = self.origem(alt)
        limite, out = self.limite * math.sqrt(sx * sy), []
        for mov, armas in GOLPES.items():
            b = self.le(prefixo + mov)
            if not b:
                continue
            for letras, extra in armas:
                a = self.cantos(f"{alt}{letras}{extra}{'G1' if mov.startswith('G1') else mov}")
                onde = self.cabos(de, letras, extra, mov)
                if not a or not onde:
                    continue
                sem = sum(max(0, len(c) - (len(a[1][i]) if i < len(a[1]) else 0)) for i, c in enumerate(b[1]))
                ds = [ate_o_corpo(p * (sx, sy), b[0][b[1][i][k]]) for (i, k), p in onde.items() if (mov not in TOCA or i in TOCA[mov]) and i < len(b[1]) and k < len(b[1][i])]
                if r := resumo(ds, limite, sem):
                    out.append(("MÃO", prefixo, mov, letras + extra, {**r, "conjunto": alt}))
        return out

    def arma(self, alt, letras):
        """[(ARMA, conjunto, movimento, arma, números)] de um conjunto de raça nova"""
        de, sx, sy = self.origem(alt)
        out = []
        for mov in sorted({m for m in GOLPES if m == "G1" or not m.startswith("G1")} | {"OA7", "OA8", "OA9"}):
            a, b = self.cantos(f"{alt}{letras}{mov}"), self.cantos(f"{de}{letras}{mov}")
            if letras == self.malho and a:  # sem arquivo, segue a regra das outras: e falta
                a, b = self.le(f"{alt}{letras}{mov}"), self.le(f"{alt}{FONTE}{mov}")
                if b:
                    ps, sem = pares(b, a)
                    if r := resumo([d for _, _, q, n in ps if (d := haste_fora(n, q)) is not None], 2.0, sem):
                        out.append(("ARMA", alt, mov, letras, r))
                    continue
            if not b:
                continue
            if not a:
                out.append(("ARMA", alt, mov, letras, {"quadros": 0, "acima": 0, "metade": LONGE, "pior": LONGE, "sem par": -1}))
                continue
            ps, sem = pares(b, a)
            r = resumo([d for _, _, q, n in ps if (d := saiu(n, q, sx, sy)) is not None], 2.0, sem)
            if r:
                out.append(("ARMA", alt, mov, letras, r))
        return out


def arquivos(linha):
    """(o desenho medido, o que ele acompanha) de uma linha MÃO; o conjunto de armas vem no fim dos números"""
    _, quem, mov, arma, r = linha[:5]
    return quem + mov, f"{r['conjunto']}{arma}{'G1' if mov.startswith('G1') else mov}"


def de_fabrica(linhas, aqui, originais):
    """({linha: motivo}, {linha: jogos com outro desenho do corpo}); aqui e originais[jogo] são nome -> impressão do arquivo, ou None"""
    motivos, outros = {}, {}
    for x in linhas:
        if x[0] != "MÃO":
            continue
        corpo, arma = arquivos(x)
        tem = {g: (f(corpo), f(arma)) for g, f in originais.items() if f(corpo)}
        muda = [g for g, (c, _) in tem.items() if c != aqui(corpo)]
        if muda:
            outros[x[:4]] = muda
        elif tem and all(a == aqui(arma) for _, a in tem.values()):
            motivos[" ".join(x[:4])] = "de fábrica: corpo e arma iguais byte a byte em " + ", ".join(tem)
    return motivos, outros


def reprova(linha, parte):
    r = linha[4]
    return r["quadros"] == 0 or r["acima"] * 100 > parte * r["quadros"]


def separa(linhas, motivos, parte):
    aberto, com = [], []
    for x in linhas:
        if reprova(x, parte):
            ch = " ".join(x[:4])
            m = next((v for p, v in motivos.items() if fnmatch.fnmatchcase(ch, p)), None)
            (com if m else aberto).append((*x, m) if m else x)
    return aberto, com


def relatorio(linhas, aberto, com, limite, parte, outros=None):
    c = collections.Counter(x[0] for x in linhas)
    quadros = sum(x[4]["quadros"] for x in linhas)
    s = [f"{c['MÃO']} movimentos de corpo e {c['ARMA']} de arma medidos, {quadros} quadros. Limite {limite:g} pontos na escala do humano, em mais de {parte:g}% dos quadros.",
         f"Desalinhados sem motivo: {len(aberto)}; com motivo: {len(com)}.", ""]
    if aberto:
        por = collections.defaultdict(list)
        for t, quem, mov, letras, r in aberto:
            por[t, quem].append((mov, letras, r, (outros or {}).get((t, quem, mov, letras))))
        s += ["| O quê | Corpo ou conjunto | Movimentos (arma: quadros acima de medidos, pior) |", "|---|---|---|"]
        for (t, quem), xs in sorted(por.items()):
            s.append(f"| {t} | {quem} | " + "; ".join(
                f"{m} {l}: " + ("falta o arquivo" if not r["quadros"] else f"{r['acima']}/{r['quadros']}, {r['pior']:g}" + (f", {r['sem par']} sem par" if r["sem par"] else "")) + (f" (outro desenho em {', '.join(o)})" if o else "") for m, l, r, o in xs) + " |")
    if com:
        s += ["", "| Com motivo | Vezes |", "|---|---|"] + [f"| {m} | {n} |" for m, n in sorted(collections.Counter(x[5] for x in com).items())]
    return "\n".join(s)


_M = None


def _abre(jogo, ferramentas, limite, cabos=None):
    global _M
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(ferramentas)]
    from cobertura_bonecos import BAM, ITM, Jogo  # guarda o índice dos BIF na memória
    from gerar_corpos import RACAS, le_quadros
    j, memo = Jogo(jogo, ferramentas), collections.OrderedDict()

    def le(n):
        if n not in memo:
            try:
                memo[n] = le_quadros(j.pega(n, BAM))[:2]
            except KeyError:
                memo[n] = None
            if len(memo) > 60:
                memo.popitem(last=False)
        return memo[n]

    def cantos(n):
        try:
            return molduras(j.pega(n, BAM))
        except KeyError:
            return None
    _M = Medidor(le, {r[4]: (r[3], r[5], r[6]) for r in RACAS.values()}, limite, cantos, j.pega(MALHO, ITM)[0x22:0x24].decode("latin1") if MALHO in j.nomes(ITM) else None)
    _M.memo.update(cabos or {})


def _cabo(k):
    return k, _M.cabos(*k)


def _mede(t):
    return _M.corpo(*t[1:]) if t[0] == "corpo" else _M.arma(*t[1:])


def impressao(j, tipo):
    """nome -> sha1 do arquivo naquele jogo, ou None"""
    nomes = j.nomes(tipo)
    return lambda n: hashlib.sha1(j.pega(n, tipo)).hexdigest() if n in nomes else None


def tarefas(corpos, letras, racas, so=()):
    """os corpos novos (por nível) e, das raças novas, cada boneco de arma"""
    c = sorted({(p, x[2]) for x in corpos if x[1] == "novo" for p in x[5]}, key=lambda x: (x[1], x[0]))
    a = [(alt, l) for alt in sorted(racas) for l in sorted(letras)]
    if so:
        c = [x for x in c if x[0].startswith(tuple(so))]
        a = [x for x in a if x[0] in so]
    return [("corpo", *x) for x in c] + [("arma", *x) for x in a]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--ferramentas", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--so", default="")
    ap.add_argument("--limite", type=float, default=3.0)
    ap.add_argument("--parte", type=float, default=10.0)
    ap.add_argument("--originais", type=Path, nargs="+", default=[])
    ap.add_argument("--motivos", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--processos", type=int, default=2, help="cada um pede uns 200 MB")
    o = ap.parse_args(argv)
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(o.ferramentas), str(Path(__file__).resolve().parent)]
    try:
        from cobertura_bonecos import ARMAS, BAM, ITM, Jogo, corpos, pedidos
        motivos = json.loads(o.motivos.read_text(encoding="utf-8")) if o.motivos else {}
        j = Jogo(o.jogo, o.ferramentas)
        originais = {p.name: impressao(Jogo(p, o.ferramentas), BAM) for p in o.originais}
        letras = {p[1] for n in j.nomes(ITM) if (p := pedidos(j.pega(n, ITM))) and p[0] in ARMAS and p[1]}
        _abre(o.jogo, o.ferramentas, o.limite)
        ts = tarefas(corpos(j)[0], letras, _M.racas, [x for x in o.so.split(",") if x])
    except (OSError, ImportError, ValueError) as e:
        print(f"não deu para ler: {e}", file=sys.stderr)
        return 2
    base = o.jogo, o.ferramentas, o.limite
    # a referência uma vez só, antes: cada processo refazer a dele custava mais que medir
    chaves = [(de, l, e, mov) for de in sorted({_M.origem(t[2])[0] for t in ts if t[0] == "corpo"}) for mov, armas in GOLPES.items() for l, e in armas]
    with ProcessPoolExecutor(o.processos, initializer=_abre, initargs=base) as fila:
        cabos = dict(fila.map(_cabo, chaves))
    with ProcessPoolExecutor(o.processos, initializer=_abre, initargs=(*base, cabos)) as fila:
        linhas = [x for r in fila.map(_mede, ts, chunksize=2) for x in r]
    if not linhas:
        print("nada medido: a pasta é mesmo a do jogo?", file=sys.stderr)
        return 2
    fabrica, outros = de_fabrica([x for x in linhas if reprova(x, o.parte)], impressao(j, BAM), originais)
    aberto, com = separa(linhas, {**fabrica, **motivos}, o.parte)
    txt = relatorio(linhas, aberto, com, o.limite, o.parte, outros)
    print(txt)
    if o.json:
        o.json.write_text(json.dumps(linhas, ensure_ascii=False), encoding="utf-8")
    if o.md:
        o.md.write_text("# A arma acompanha a mão? (P117, medida)\n\nGerado por `mao_e_arma.py`; não editar à mão.\n\n" + txt + "\n", encoding="utf-8")
    return int(bool(aberto))


if __name__ == "__main__":
    sys.exit(main())
