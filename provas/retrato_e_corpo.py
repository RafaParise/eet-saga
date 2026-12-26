#!/usr/bin/env python3
"""retrato_e_corpo.py - P213 e P214 (versao 2), so a lista: o que o retrato de cada recrutavel mostra contra o que o corpo dele veste (pc-linux, 25/12/2026). So le o jogo.

O corpo sai dos arquivos: a primeira ficha de cada um (a de menos XP que tenha corpo de personagem), a animacao, as 7 cores e o que esta vestido (o codigo de aparencia do proprio item).
O retrato, quem ve e gente: a leitura fica em retratos-vistos.json, com a impressao da imagem. Retrato trocado = leitura vencida, e a pessoa volta para a lista dos que faltam olhar.
Uso: python3 retrato_e_corpo.py JOGO [--folha PASTA] [--md ARQ] [--faltam]
  --folha   folhas com o retrato e a figura do inventario lado a lado, 8 pessoas em cada, para olhar     --faltam  so quem ainda nao foi olhado
Saida 0 = todo mundo olhado (diferenca nao reprova: e a lista de trabalho da versao 2); 2 = falta olhar alguem.
"""
import argparse
import collections
import colorsys
import hashlib
import io
import json
import re
import struct
import sys
from pathlib import Path

E = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
import figuras as fg  # noqa: E402
import gerar_aparencias as ga  # noqa: E402
import provar_recrutaveis_nivel as pn  # noqa: E402

VISTOS = E / "retratos-vistos.json"
BMP = 1
VESTE = {0: "pano", 1: "pano", 2: "couro", 3: "malha", 4: "placa"}  # o 1o caractere da aparencia da armadura e o corpo que o jogo desenha
CAMPOS = ("roupa", "cabeca", "cabelo", "barba", "arma", "escudo", "cores", "nota")  # "a|b" = o retrato nao deixa separar os dois; vazio = nao aparece
ARMAS = {"AX": "machado", "BW": "arco", "BS": "arco", "CB": "besta", "CL": "clava", "DD": "adaga", "FL": "mangual", "F0": "mangual", "F1": "mangual", "F2": "espada curta", "FS": "espada", "HB": "alabarda",
         "MC": "maca", "MS": "maca", "QS": "cajado", "Q2": "cajado", "Q3": "cajado", "S0": "espada", "S1": "espada", "S2": "espada de duas maos", "S3": "espada", "SL": "funda", "SP": "lanca", "SS": "espada curta",
         "WH": "martelo", "SC": "espada"}
ACENTO = {"maca": "maça", "lanca": "lança", "espada de duas maos": "espada de duas mãos", "cabeca": "cabeça", "chapeu": "chapéu", "oculos": "óculos"}


def curto(b):
    return b.split(b"\0")[0].decode("latin1").strip()


def vestidos(l, f):
    """{lugar: (arquivo, nome, aparencia)}: 0 elmo, 1 armadura, 2 escudo, 9 a 12 armas"""
    o, n, s = struct.unpack_from("<I", f, 0x2BC)[0], struct.unpack_from("<I", f, 0x2C0)[0], struct.unpack_from("<I", f, 0x2B8)[0]
    out = {}
    for lugar in (0, 1, 2, 9, 10, 11, 12):
        i, = struct.unpack_from("<H", f, s + 2 * lugar)
        if i < n:
            arq = curto(f[o + 20 * i:o + 20 * i + 8]).lower()
            d = l.ler(arq, "itm")
            if d[:4] == b"ITM ":
                geral, ident = struct.unpack_from("<ii", d, 8)
                out[lugar] = arq, l.txt(ident) or l.txt(geral), d[0x22:0x24].decode("latin1").strip("\0 ").upper()
    return out


def pessoa(l, q):
    f = l.ler(q.arq, "cre")
    v = vestidos(l, f)
    retrato = curto(f[0x3C:0x44]).upper() or curto(f[0x34:0x3C]).upper()
    ap = v.get(1, ("", "", ""))[2]
    nivel = int(ap[0]) if ap[:1].isdigit() else 1
    armas = [v[i] for i in (9, 10, 11, 12, 2) if i in v and not re.fullmatch(r"[CD]\d", v[i][2])]  # a mao esquerda tambem leva arma
    return {"quem": q.nome, "arq": q.arq, "nome": l.txt(struct.unpack_from("<i", f, 8)[0]), "retrato": retrato, "anim": struct.unpack_from("<I", f, 0x28)[0], "cores": tuple(f[0x2C:0x33]),
            "nivel": max(1, min(4, nivel)), "armadura": v.get(1), "elmo": v.get(0), "escudo": v[2] if 2 in v and re.fullmatch(r"[CD]\d", v[2][2]) else None, "armas": armas}


def imagem(fonte, l, nome):
    """(bytes, nome) do maior retrato que existe"""
    for n in (nome, nome[:-1] + "L", nome[:-1] + "M", nome[:-1] + "S"):
        for p in (l.jogo_pasta / "portraits" / f"{n}.bmp", l.jogo_pasta / "portraits" / f"{n}.BMP"):
            if p.exists():
                return p.read_bytes(), n
        if fonte.tem(n, BMP):
            return fonte.k.pega(n, BMP), n
    return None, nome


def figura(fonte, anim, nivel):
    """nome da figura do inventario desse corpo, ou None"""
    ini = fonte.ini(anim)
    fig = ini and (ga.valor(ini, "resref_paperdoll") or ga.valor(ini, "resref"))
    return next((f"{fig}{n}INV" for n in range(nivel, 0, -1) if fig and fonte.tem(f"{fig}{n}INV", ga.BAM)), None)


def boneco(fonte, graus, p):
    """a figura do inventario, nas cores da ficha, sem arma nem elmo; None se o corpo nao tem figura"""
    from PIL import Image
    nome = figura(fonte, p["anim"], p["nivel"])
    if not nome:
        return None
    antes, ga.CORES = ga.CORES, p["cores"]
    try:
        pal = fg.np.array([c[:3] for c in ga.tinge([(0, 0, 0)] * 256, graus)], fg.np.uint8)
    finally:
        ga.CORES = antes
    pal[0] = (70, 80, 70)
    return Image.fromarray(pal[fg.tela(fonte.pega(nome))[0]])


def tom(ramo):
    """nome da cor de um degrade de 12 tons, pelo meio dele"""
    r, g, b = (sum(c[i] for c in ramo[4:10]) / 6 / 255 for i in range(3))
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    h *= 360
    if s < .22:
        return "branco" if v > .55 else "cinza" if v > .3 else "preto"
    if v < .28:
        return "preto"
    if h >= 335 or 250 <= h:
        return "roxo"
    if h < 24:
        return "ruivo" if s > .7 or v > .55 else "castanho"
    if h < 52:
        return "loiro" if v > .55 else "castanho"
    return "verde" if h < 170 else "azul"


def careca(p, graus):
    """o motor nao tem careca: o cabelo da cor da pele e o mais perto que chega"""
    pele, cabelo = graus[p["cores"][3]], graus[p["cores"][6]]
    return max(abs(a - b) for x, y in zip(pele[4:10], cabelo[4:10]) for a, b in zip(x, y)) < 40


def diferencas(p, z, graus):
    """[texto] do que o retrato mostra e o corpo nao; so julga o que o retrato deixa ver"""
    out = []
    ou = lambda s: " ou ".join(ACENTO.get(y, y) for y in s.split("|"))  # noqa: E731
    corpo = VESTE[p["nivel"]] if p["armadura"] and p["armadura"][2][-1:] != "W" else "pano"
    if z["roupa"] and corpo not in z["roupa"].split("|"):
        out.append(f"roupa: retrato {ou(z['roupa'])}, corpo {corpo}")
    # JB e o diadema; sem codigo (pedra ioun, oculos) nada se desenha
    tem = "nada" if not p["elmo"] or not p["elmo"][2] else "diadema" if p["elmo"][2] == "JB" else "elmo"
    if z["cabeca"] and tem not in z["cabeca"].split("|"):
        out.append(f"cabeça: retrato {ou(z['cabeca'])}, corpo {tem}")
    if z["cabelo"]:
        dele = "careca" if z["cabelo"] == "careca" and careca(p, graus) else tom(graus[p["cores"][6]])
        if dele not in z["cabelo"].split("|"):
            out.append(f"cabelo: retrato {ou(z['cabelo'])}, corpo {dele}")
    if z["arma"]:
        dele = list(dict.fromkeys(ARMAS.get(a[2], a[2] or "sem desenho") for a in p["armas"]))
        if not set(dele) & set(z["arma"].split("|")):
            out.append(f"arma: retrato {ou(z['arma'])}, corpo {' e '.join(ACENTO.get(y, y) for y in dele) or 'nenhuma'}")
    if z["escudo"] and not p["escudo"]:
        out.append("escudo: retrato com, corpo sem")
    if not p["figura"]:
        out.append("sem figura de inventário")
    return out


def folhas(gente, fonte, graus, pasta, por=8):
    from PIL import Image, ImageDraw, ImageFont
    pasta.mkdir(parents=True, exist_ok=True)
    letra = ImageFont.load_default(15)
    w, h = 430, 350
    for i in range(0, len(gente), por):
        im = Image.new("RGB", (w * 4, h * 2), (40, 44, 40))
        d = ImageDraw.Draw(im)
        for j, p in enumerate(gente[i:i + por]):
            x, y = j % 4 * w, j // 4 * h
            if p["bmp"]:
                r = Image.open(io.BytesIO(p["bmp"])).convert("RGB")
                r.thumbnail((210, 326))
                im.paste(r, (x + 4, y + 22))
            b = boneco(fonte, graus, p)
            if b:
                b = b.resize((b.width * 2, b.height * 2), 0)
                im.paste(b, (x + 220 + (205 - b.width) // 2, y + h - 6 - b.height))
            d.text((x + 6, y + 2), p["quem"], font=letra, fill="yellow")
        im.save(pasta / f"f{i // por + 1:02}.png")
    print(f"{(len(gente) + por - 1) // por} folhas em {pasta}")


def escolhidos(l, x, fonte):
    """a ficha de menos XP de cada um, de preferencia com corpo que tenha figura no inventario: a Aerie entra disfarcada de ogra, com outra foto"""
    por = collections.defaultdict(list)
    for nome, arq, _, _ in pn.m.fichas(l):
        if arq in pn.FORA or any(re.fullmatch(r, arq) for r, _ in pn.m.EXCECOES):
            continue
        f = l.ler(arq, "cre")
        if q := pn.caso_da(x, nome, arq, f):
            por[nome].append((not figura(fonte, struct.unpack_from("<I", f, 0x28)[0], 1), struct.unpack_from("<I", f, 0x18)[0], arq, q))
    return [min(v, key=lambda z: z[:3])[3] for _, v in sorted(por.items())]


def levantar(jogo):
    l = pn.Leitor(jogo)
    l.jogo_pasta = jogo
    x = pn.a.Auditoria(jogo)
    fonte = ga.Fonte(str(jogo), corpos=False)
    gente = [pessoa(l, q) for q in escolhidos(l, x, fonte)]
    for p in gente:
        p["figura"] = figura(fonte, p["anim"], p["nivel"])
        p["bmp"], p["retrato"] = imagem(fonte, l, p["retrato"])
        p["marca"] = hashlib.sha256(p["bmp"] or b"").hexdigest()[:12]
    return gente, fonte


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--folha", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--faltam", action="store_true")
    o = ap.parse_args(argv)
    gente, fonte = levantar(o.jogo.resolve())
    vistos = json.loads(VISTOS.read_text(encoding="utf-8")) if VISTOS.exists() else {}
    falta = [p for p in gente if vistos.get(p["quem"], [""])[0] != p["marca"]]
    graus = ga.degrades(fonte)
    if o.folha:
        folhas(falta if o.faltam else gente, fonte, graus, o.folha)
    linhas = ["| Quem | Ficha | Retrato mostra | Corpo veste | Diferença |", "|---|---|---|---|---|"]
    conta, tipos = 0, collections.Counter()
    for p in gente:
        if p in falta:
            print(f"FALTA OLHAR {p['quem']} ({p['retrato']}, {p['marca']})")
            continue
        z = dict(zip(CAMPOS, vistos[p["quem"]][1:]))
        dif = diferencas(p, z, graus)
        conta += bool(dif)
        tipos.update(x.split(":")[0] for x in dif)
        nome = lambda k: p[k][1] if p[k] else "nada"  # noqa: E731
        mostra = "; ".join(f"{ACENTO.get(k, k)} {' ou '.join(ACENTO.get(y, y) for y in z[k].split('|'))}" if k != "nota" else z[k] for k in CAMPOS if z[k])
        linhas.append(f"| {p['quem']} | `{p['arq']}`, {p['retrato']} | {mostra} | corpo {p['anim']:04X}; {nome('armadura')}; cabeça: {nome('elmo')}; "
                      f"armas: {', '.join(a[1] for a in p['armas']) or 'nenhuma'}; escudo: {nome('escudo')} | {'; '.join(dif) or 'nenhuma'} |")
    if o.md:
        o.md.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(", ".join(f"{k} {n}" for k, n in tipos.most_common()))
    print(f"{len(gente)} recrutaveis, {len(gente) - len(falta)} olhados, {conta} com diferenca, {len(falta)} por olhar")
    return 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
