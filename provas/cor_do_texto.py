#!/usr/bin/env python3
"""cor_do_texto.py - P121 da EET: o ícone e o boneco têm a cor que o texto original do item diz? (só lê o jogo)

  cor_do_texto.py JOGO [--fichas fichas.json] [--fatos aparencia-no-texto.json] [--json SAIDA] [--md RESUMO.md] [--folha PASTA]
Fatos: cada item do JSON tem [parte, cor, peso], lidos do texto por gente, não por palavra solta. Peso: todo | parte | detalhe.
Ícone: fração dos pontos com aquela cor. Boneco: tintas do próprio item (efeito 7) nas partes do objeto dele; "sem tinta" = usa a cor de quem veste ou a padrão.
Sem letras de boneco e sem tinta (capa, pedra ioun, capuz), a peça não aparece no corpo: só o ícone é cobrado.
"visto" no JSON = [arte, ok | diverge, nota]: o que eu vi na --folha. Vale só enquanto o desenho for o mesmo; ícone redesenhado volta para a conta.
Detalhe (gema, runa, rebite) só é cobrado do ícone: no boneco são um ou dois pontos.
Sai 1 se houver divergência sem motivo escrito em "motivos" no JSON dos fatos; 2 se um item dos fatos sumiu do jogo ou das fichas.
"""
import argparse
import colorsys
import hashlib
import json
import struct
import sys
from pathlib import Path

PROJETO = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)"
AQUI = Path(__file__).resolve().parent
PISO = {"todo": 0.30, "parte": 0.12, "detalhe": 0.012}
ARMADURA = {"armadura", "capa"}


def classes(r, g, b):
    """as cores (nomes) que um ponto pode ser; um ponto pode caber em mais de uma, porque o texto também é frouxo"""
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    h *= 360
    out = set()
    if v < 0.30 or (v < 0.40 and s < 0.35):
        out.add("preto")
    if v < 0.16:
        return out
    if s < 0.28:
        out |= {"cinza"} if v < 0.75 else {"branco", "prata"}
        if v > 0.45:
            out.add("prata")
        if v > 0.62:
            out |= {"branco", "osso"}
    if s < 0.55 and v > 0.5 and 15 <= h <= 65:
        out.add("osso")
    if s >= 0.14 and 170 <= h <= 260:
        out |= {"gelo"} if v > 0.45 else set()
        if s >= 0.22:
            out.add("azul")
    if s < 0.2 and v > 0.7:
        out.add("gelo")
    if s >= 0.28:
        if h >= 340 or h <= 16:
            out.add("vermelho")
        if 8 <= h <= 48:
            out |= {"bronze", "marrom"} if v < 0.8 else {"bronze"}
        if 28 <= h <= 66 and v > 0.4:
            out.add("dourado")
        if 66 < h < 172:
            out.add("verde")
        if 255 <= h < 340:
            out.add("roxo")
    return out


def fracoes(pontos):
    """{cor: fração} de uma lista de (r, g, b)"""
    n, soma = len(pontos), {}
    for p in pontos:
        for c in classes(*p):
            soma[c] = soma.get(c, 0) + 1
    return {c: q / n for c, q in soma.items()} if n else {}


def mostra(frac, cor, peso):
    return any(frac.get(c, 0) >= PISO[peso] for c in cor.split("|"))


def tinta_mostra(faixas, tintas, cor):
    """alguma tinta do item é daquela cor? Só os degraus do meio: a ponta escura de toda faixa parece preto"""
    return any(set(cor.split("|")) & classes(*faixas[t][g]) for t in tintas for g in (6, 7) if t < len(faixas))


def tintas_do_objeto(ficha):
    """as tintas que pintam o PRÓPRIO item (arma 16-31, escudo 32-47, elmo 48-63; roupa e capa pintam o corpo, 0-6)"""
    t = {int(k): c for k, c in ficha["tinta propria"].items()}
    if ficha["tipo"] in ARMADURA or "armadura" in ficha["tipo"]:
        faixa = range(0, 7)
    elif "escudo" in ficha["tipo"] or ficha["tipo"] == "broquel":
        faixa = range(32, 48)
    elif ficha["tipo"] == "elmo":
        faixa = range(48, 64)
    else:
        faixa = range(16, 32)
    return [c for k, c in sorted(t.items()) if k in faixa]


def julga(fatos, frac, tintas, faixas, visto="", aparece=True):
    """[(onde, parte, cor, peso)] do que o texto diz e a imagem não mostra. `visto` (ok | diverge) é o olho de gente sobre ESTE desenho e vale mais que a conta"""
    out = []
    if visto == "diverge" and all(mostra(frac, c, w) for _, c, w in fatos):
        out.append(("icone", *fatos[0]))
    for parte, cor, peso in fatos:
        if visto != "ok" and not mostra(frac, cor, peso):
            out.append(("icone", parte, cor, peso))
        if peso != "detalhe" and (tintas or aparece):
            if not tintas:
                out.append(("boneco sem tinta", parte, cor, peso))
            elif not tinta_mostra(faixas, tintas, cor):
                out.append(("boneco", parte, cor, peso))
    return out


def principais(frac, n=3):
    return ", ".join(f"{c} {round(100 * q)}%" for c, q in sorted(frac.items(), key=lambda x: -x[1])[:n])


def maior_quadro(bam_foto, b):
    """o maior desenho do ícone: (tamanho, pontos opacos sem a sombra, imagem)"""
    ns = sorted({q for c in bam_foto.ciclos(b) for q in c if q != 0xFFFF})
    melhor = None
    for n in ns:
        (w, h), px, pal = bam_foto.cru(b, n)
        if melhor is None or w * h > melhor[0]:
            melhor = w * h, n, [pal[i] for i in px if i and not (i == 1 and pal[1] == (0, 0, 0))]
    fig = bam_foto.quadro(b, melhor[1])
    return melhor[2], fig, hashlib.sha1(repr(fig.size).encode() + fig.tobytes()).hexdigest()[:8]


def folha(linhas, pasta, por=40, col=5):
    from PIL import Image, ImageDraw
    pasta.mkdir(parents=True, exist_ok=True)
    nomes = []
    for p in range(0, len(linhas), por):
        im = Image.new("RGB", (col * 300, (por // col) * 96), (92, 92, 92))
        d = ImageDraw.Draw(im)
        for i, (ident, texto, figura, tintas) in enumerate(linhas[p:p + por]):
            x, y = (i % col) * 300, (i // col) * 96
            f = figura.copy()
            f.thumbnail((90, 90))
            im.paste(f, (x + 4, y + 4), f)
            for k, cor in enumerate(tintas[:7]):
                d.rectangle([x + 100 + 18 * k, y + 74, x + 115 + 18 * k, y + 90], fill=cor)
            d.text((x + 100, y + 4), ident, fill=(255, 255, 120))
            for k, t in enumerate(texto[:4]):
                d.text((x + 100, y + 18 + 13 * k), t[:32], fill=(255, 255, 255))
        nomes.append(pasta / f"cor-{p // por + 1:02d}.png")
        im.save(nomes[-1])
    return nomes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--fichas", type=Path, default=Path.home() / "Jogos/_fichas-desenho/fichas.json")
    ap.add_argument("--fatos", type=Path, default=AQUI / "aparencia-no-texto.json")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--folha", type=Path)
    o = ap.parse_args(argv)
    sys.dont_write_bytecode = True  # a pasta de ferramentas é da EET
    sys.path.insert(0, str(PROJETO / "ferramentas"))
    import io

    import auditar_progressao as a
    import bam_foto
    from PIL import Image
    dados = json.loads(o.fatos.read_text(encoding="utf-8"))
    motivos = dados.get("motivos", {})
    fichas = {f["item"]: f for f in json.loads(o.fichas.read_text(encoding="utf-8"))}
    k = a.Auditoria(o.jogo).k
    im = Image.open(io.BytesIO(k.pega("RANGES12", 1))).convert("RGB")
    faixas = [[im.getpixel((g, y)) for g in range(im.width)] for y in range(im.height)]
    sumiram, vencidos, res, quadros = [], [], [], []
    vistos = dados.get("visto", {})
    for grupo, fatos in dados["fatos"].items():
        for n in grupo.split(","):
            f = fichas.get(n)
            try:
                b = k.pega(n, a.ITM)
                icone = b[0x3A:0x42].split(b"\0")[0].decode("latin1").upper()
                pontos, fig, arte = maior_quadro(bam_foto, k.pega(icone, a.BAM))
            except (KeyError, StopIteration, TypeError, struct.error, IndexError):
                f = None
            if f is None:
                sumiram.append(n)
                continue
            frac, tintas = fracoes(pontos), tintas_do_objeto(f)
            v = vistos.get(n, ["", "", ""])
            if v[0] and v[0] != arte:
                vencidos.append(n)
                v = ["", "", ""]
            falhas = julga(fatos, frac, tintas, faixas, v[1], bool(f["boneco"].strip()))
            res.append({"item": n, "nome": f["nome"], "tipo": f["tipo"], "icone": icone, "arte": arte, "nota": v[2], "boneco": f["boneco"], "texto diz": fatos, "icone tem": principais(frac),
                        "tintas": tintas, "falta": falhas, "motivo": motivos.get(n, "")})
            quadros.append((n + " " + icone, [f"{'!' if any(x[0] == 'icone' and x[1:] == (p, c, w) for x in falhas) else ' '}{p}: {c} ({w})" for p, c, w in fatos], fig,
                            [faixas[t][7] for t in tintas if t < len(faixas)]))
    if o.folha:
        print("folhas:", *folha(quadros, o.folha))
    if o.json:
        o.json.parent.mkdir(parents=True, exist_ok=True)
        o.json.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    onde = lambda r: {x[0] for x in r["falta"]}  # noqa: E731
    abertos = [r for r in res if r["falta"] and not r["motivo"]]
    resumo = (f"{len(res)} itens cujo texto diz a cor: {sum(not r['falta'] for r in res)} batem; ícone de outra cor {sum('icone' in onde(r) for r in res)}; "
              f"boneco de outra cor {sum('boneco' in onde(r) for r in res)}; boneco sem tinta própria {sum('boneco sem tinta' in onde(r) for r in res)}; "
              f"{sum(bool(r['falta'] and r['motivo']) for r in res)} com motivo escrito")
    print(resumo)
    if o.md:
        linhas = ["| Item | Nome | O texto diz | O ícone tem | Falta em | Visto por gente |", "|---|---|---|---|---|---|"]
        linhas += [f"| {r['item']} | {r['nome']} | {'; '.join(f'{p}: {c}' for p, c, _ in r['texto diz'])} | {r['icone tem']} | {'; '.join(f'{x[0]} ({x[1]} {x[2]})' for x in r['falta'])} | {r['nota']} |"
                   for r in sorted(abertos, key=lambda r: ("icone" not in onde(r), r["tipo"], r["item"]))]
        o.md.write_text(f"# P121: cor que o texto diz x ícone x boneco\n\nGerado por `cor_do_texto.py` (só leitura). {resumo}.\n\n" + "\n".join(linhas) + "\n", encoding="utf-8")
    if vencidos:
        print("desenho novo, o visto de gente venceu (olhar de novo):", ", ".join(vencidos))
    if sumiram:
        print("sumiram do jogo ou das fichas:", ", ".join(sumiram))
    return 2 if sumiram else int(bool(abertos))


if __name__ == "__main__":
    sys.exit(main())
