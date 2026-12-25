#!/usr/bin/env python3
"""tinta_inicial.py - P127 da EET (componente 1160): toda parte de arma, escudo e elmo que aparece e não tem cor própria ganha uma, tirada do ícone.

Sem cor própria a parte sai branca em jogo e nem a janela de cores a pinta (visto em 25/12/2026). Entra por ÚLTIMO, depois do 1110: quem já tem cor, ali ou no jogo comprado, não é tocado.
A cor: das tintas do jogo, a que deixa a figura inteira mais perto do ícone E existe no ícone (o cabo do arco sai da cor do cabo, não de uma média).
Item sem ícone legível ou com uma tinta só para tudo fica de fora, com aviso.
Uso: python3 tinta_inicial.py JOGO --fichas ACEITA.json [--saida TPH] [--folha PNG] [--itens A,B]     ACEITA.json = aceita_tinta.py JOGO --itens ACEITA.json
Saída 0 = toda parte da lista ganhou cor; 1 = sobrou alguma; 2 = uso errado. NÃO faz a janela pintar o item: ela pinta a pessoa."""
import argparse
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(Path.home() / "Projetos/univo-unificado/entregas-eet")]
import icones_certos as ic  # noqa: E402  (põe a pasta ferramentas da EET no caminho)

cf, cob = ic.cf, ic.cob
MEU = "univo_eet/backup/1160"


def ida(a, b):
    """quanto cada cor de `a` anda até a mais parecida de `b`; o claro-escuro vale metade, como na cor_e_figura.distancia"""
    s = sum(p for _, p in a)
    return sum(p * min((((l - m) / 2) ** 2 + (u - v) ** 2 + (w - x) ** 2) ** 0.5 for (m, v, x), _ in b) for (l, u, w), p in a) / s


def pinta(figura, partes, graus):
    c = Counter()
    for (q, tom), n in figura.items():
        if q in partes:
            c[tuple(graus[partes[q] % len(graus)][tom])] += n
    return cf.resume(c)


def servem(graus):
    """as tintas com luz e sombra: umas poucas da tabela são uma cor só, e a peça sairia chapada. A 255 fica fora (o motor trata 0xFF como 'tudo')"""
    return [k for k, g in enumerate(graus[:255]) if cf.lab(tuple(g[1]))[0] - cf.lab(tuple(g[10]))[0] >= 30]


def escolhe(icone, figura, tem, vazias, graus):
    """{parte: tinta}: a maior parte primeiro; a tinta que se repete na tabela fica com o número menor"""
    alvo, novas, boas = cf.resume(icone), dict(tem), servem(graus)
    peso = Counter()
    for (q, _tom), n in figura.items():
        peso[q] += n
    if not alvo:
        return {}
    for q in sorted(vazias, key=lambda q: (-peso[q], q)):
        def custo(t):
            so = pinta(figura, {q: t}, graus)
            tudo = pinta(figura, {**novas, q: t}, graus)
            return ida(so, alvo) + cf.distancia(alvo, tudo) if so and tudo else 999
        novas[q] = min(boas, key=lambda t: (custo(t), t))
    return {q: novas[q] for q in vazias}


def _um(trabalho):
    n, *resto = trabalho
    return n, escolhe(*resto)


def que_aparecem(ficha):
    """as partes que a aceita_tinta.py viu no desenho. Com o 1160 já instalado ela diz que todas têm cor; quem decide se falta é o item de antes dele"""
    return sorted(cf.PARTES.index(p) for p in ficha["partes"])


def gerar(pasta, fichas, ferramentas, so=None):
    """({item: {lugar: tinta}}, [avisos])"""
    j = cob.Jogo(pasta, ferramentas)
    meus, pega = ic.guardados(pasta / MEU), j.pega
    j.pega = lambda n, t: meus[n] if t == cob.ITM and n in meus else pega(n, t)
    graus = cf.degrades(j)
    arte, trabalhos, lugar, avisos, vistos = cf.Arte(j, graus), {}, {}, [], {}
    for n in sorted(so or fichas):
        b = j.pega(n, cob.ITM)
        p = cob.pedidos(b)
        cl = p and p[1] and cf.classe(p[0])
        if not cl:
            continue  # armadura e capa: a cor do corpo é a da pessoa, de propósito
        tem = cf.das_partes(cf.tintas(b), cl)
        vazias = [q for q in que_aparecem(fichas[n]) if q not in tem]
        if not vazias:
            continue
        nome = b[0x3A:0x42].split(b"\0")[0].decode("latin1").upper()
        figs = [x[0] for x in (arte.desenho(f"WPL{p[1]}INV", None), arte.desenho(f"WQL{p[1]}G1", cf.QUADROS)) if x]
        soma = Counter()
        for x in figs:  # a parte pode aparecer só na figura ou só no mapa: cada desenho pesa metade
            s = sum(x.values())
            for k, v in x.items():
                soma[k] += v / s
        icone = arte.icone(nome)
        if not icone or not soma or cf.tintas(b).get(0xFF) is not None:
            avisos.append(f"{n}: sem ícone legível, sem desenho ou com tinta única")
            continue
        chave = nome, p[1], tuple(sorted(tem.items())), tuple(vazias)
        vistos.setdefault(chave, []).append(n)
        trabalhos[chave] = icone, soma, tem, vazias, graus
        lugar[n] = cf.LUGAR[cl] << 4
    with ProcessPoolExecutor(4) as ex:
        feitos = dict(ex.map(_um, [(k, *v) for k, v in trabalhos.items()], chunksize=4))
    novas = {n: {lugar[n] | q: t for q, t in feitos[k].items()} for k, ns in vistos.items() for n in ns}
    avisos += [f"{n}: o ícone não tem cor que sirva" for n, x in novas.items() if not x]
    return {n: x for n, x in sorted(novas.items()) if x}, avisos


def tph(novas):
    return "// Gerado por tinta_inicial.py; não editar à mão. Cor de partida, tirada do ícone, para a parte sem cor própria (P127). Entra por último.\n" + ic.faces(novas).split("\n", 1)[1]


def folha(pasta, novas, ferramentas, saida):
    """ícone, figura de hoje (branco = sem cor) e figura nova, para olho de gente. É arte do jogo: não sai do PC"""
    from PIL import Image, ImageDraw
    j = cob.Jogo(pasta, ferramentas)
    meus, pega = ic.guardados(pasta / MEU), j.pega
    j.pega = lambda n, t: meus[n] if t == cob.ITM and n in meus else pega(n, t)
    graus, branco = cf.degrades(j), [(255 - 18 * t,) * 3 for t in range(12)]
    unicos = {}
    for n in novas:
        b = j.pega(n, cob.ITM)
        unicos.setdefault((b[0x3A:0x42], b[0x22:0x24], tuple(sorted(cf.tintas(b).items()))), n)
    ns, col = sorted(unicos.values(), key=lambda n: (bytes(j.pega(n, cob.ITM)[0x22:0x24]), n)), 8
    im = Image.new("RGB", (col * 246, -(-len(ns) // col) * 88), (90, 90, 90))
    d = ImageDraw.Draw(im)
    for k, n in enumerate(ns):
        b = j.pega(n, cob.ITM)
        t, letras = cob.pedidos(b)[:2]
        cl, x0, y0 = cf.classe(t), k % col * 246, k // col * 88
        tem = cf.das_partes(cf.tintas(b), cl)
        d.text((x0 + 2, y0), f"{n} {letras}", fill=(255, 255, 0))
        for c, (nome, partes) in enumerate(((b[0x3A:0x42].split(b"\0")[0].decode("latin1").upper(), None), (f"WPL{letras}INV", tem), (f"WPL{letras}INV", {**tem, **{q & 15: v for q, v in novas[n].items()}}))):
            qs, pal = cf.quadros(cf.abre(j.pega(nome, cob.BAM)))
            w, h, px = max(qs, key=lambda q: sum(1 for x in q[2] if x > 1))
            q = Image.new("RGB", (w, h), (90, 90, 90))
            q.putdata([(90, 90, 90) if i < 2 else pal[i] if partes is None or not (p := cf.parte(i)) else tuple(graus[partes[p[0]] % len(graus)][p[1]]) if p[0] in partes else branco[p[1]] for i in px])
            e = min(2, 78 / w, 74 / h)
            im.paste(q.resize((max(1, int(w * e)), max(1, int(h * e))), Image.NEAREST), (x0 + 2 + 80 * c, y0 + 12))
    im.save(saida)
    print(f"folha: {len(ns)} desenhos diferentes em {saida}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--fichas", type=Path, required=True)
    ap.add_argument("--saida", type=Path, default=AQUI / "tinta_inicial.tph")
    ap.add_argument("--ferramentas", type=Path, default=Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas")
    ap.add_argument("--folha", type=Path)
    ap.add_argument("--itens")
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        ap.error(f"{a.jogo} não tem chitin.key")
    novas, avisos = gerar(a.jogo, json.loads(a.fichas.read_text(encoding="utf-8")), a.ferramentas, a.itens and a.itens.split(","))
    a.saida.write_text(tph(novas), encoding="utf-8")
    if a.folha:
        folha(a.jogo, novas, a.ferramentas, a.folha)
    print(f"{len(novas)} itens, {sum(map(len, novas.values()))} partes com cor nova, {len(avisos)} de fora", *avisos, sep="\n")
    return int(bool(avisos))


if __name__ == "__main__":
    sys.exit(main())
