#!/usr/bin/env python3
"""nomes.py - P108 do EET: que nome o jogador ve e nao parece de jogo pronto? (so le o jogo)

Olha todo personagem, item, loja e magia que a partida alcanca (referencias.py) e compara com os originais comprados.
  VAZIO    sem nome, ou so com um dos dois (o da conversa e o do ponteiro)
  CODIGO   nome interno, etiqueta, "None", texto provisorio
  INGLES   palavra que os originais em ingles usam em minuscula e os originais em portugues nao usam
  FRASE    o nome e uma frase: aponta para o texto errado
  TROCADO  o nome aponta para o texto de OUTRA coisa (compara o ingles do numero usado aqui com o ingles do original)
  IGUAL    itens com o mesmo nome que fazem coisas diferentes (efeito, dano, tipo); so o texto diferente e outra traducao, e nao conta
Cada caso diz se o original em portugues ja e assim (ORIGINAL). Nunca propoe mudar nome de arquivo: script e save dependem dele.
Uso: python3 nomes.py [JOGO] [--conferir] [--md ARQ] [--json ARQ]
  --conferir: saida 1 se sobrar caso sem linha em nomes-motivos.json ({"CLASSE:arquivo.ext" ou "IGUAL:nome": "motivo"}; aceita *)
  nomes-propostas.json: o nome certo de cada caso por resolver. Continua contando ate alguem aplicar no jogo.
"""
import argparse
import collections
import fnmatch
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gemeas  # noqa: E402
import referencias as R  # noqa: E402
from lojas_itens import Leitor, base, res  # noqa: E402
from eet_ptbr import ler_tlk  # noqa: E402

AQUI = Path(__file__).resolve().parent
MOTIVOS = next((p for p in (AQUI / "nomes-motivos.json", AQUI.parent / "docs/nomes-motivos.json") if p.exists()), AQUI / "nomes-motivos.json")
PROPOSTAS = MOTIVOS.with_name("nomes-propostas.json")
ORIGINAIS = {"BG2": AQUI.parent / "Baldur's Gate II Enhanced Edition", "IWD1": AQUI.parent / "Icewind Dale Enhanced Edition", "BG1": AQUI.parent / "Baldur's Gate Enhanced Edition",
             "SoD": Path.home() / "Jogos/EET/bgee"}
PALAVRA = re.compile(r"[A-Za-zÀ-ÿ']+")
SEM_CORPO = {0xD300, 0xE284, 0xE285, 0xE286, 0xE287}  # animate.ids: BIRD (o ajudante de cena dos originais) e INVISIBLE_*
PERGAMINHO = 11
MARCAS = {"<charname>", "<gabber>", "<player1>"}  # o motor troca pelo nome do jogador
CODIGO = re.compile(r"^(none|null|nil)$|no text|_|\?\?|placeholder|provis[oó]ri[oa]|tempor[aá]ri[oa]\)|inv[aá]lid[oa]:|\bxxx|\bdummy\b|\bbutton\b|^[a-z#!]*\d\w*$|[a-zà-ú][A-ZÀ-Ú]|%\w+%", re.I)
CLASSES = ("VAZIO", "CODIGO", "INGLES", "FRASE", "TROCADO", "IGUAL")
CAMELO = re.compile(r"[a-zà-ú][A-ZÀ-Ú]")
PARTICULA = re.compile(r"\b(Mc|Mac|De|Di|Du|La|Le|Des|Van|Von|Al|El)(?=[A-Z])")
FRASE = re.compile(r"[a-zà-ú]{2,}[.?!]$|[a-zà-ú]{3,}[.!?]\s+\S")
ABREVIA = re.compile(r"\b(sr|sra|srta|dr|dra|st|sta|sto|cap)\.", re.I)


def ingles(tlks_en, tlks_pt):
    """palavras (minusculas) que so os textos em ingles usam; nome proprio nao entra, porque nunca aparece em minuscula"""
    en, pt = collections.Counter(), collections.Counter()
    for c, tlks in ((en, tlks_en), (pt, tlks_pt)):
        for tlk in tlks:
            for t in tlk:
                c.update(m for m in PALAVRA.findall(t) if m[0].islower())
    return {w for w, n in en.items() if n >= 2 and len(w) > 1 and pt[w] * 20 < n}


def nome_codigo(t):
    limpo = re.sub(r"<\w+>", lambda m: "" if m[0].lower() in MARCAS else m[0], t)
    if "<" in limpo or limpo.startswith("["):
        return True
    m = re.compile(CODIGO.pattern.replace("|[a-zà-ú][A-ZÀ-Ú]", ""), re.I).search(limpo)
    return bool(m or CAMELO.search(PARTICULA.sub("", limpo)))


def classe(t, voc):
    """o que ha de errado com UM nome que nao esta vazio"""
    if nome_codigo(t):
        return "CODIGO"
    if any(w.lower() in voc for w in PALAVRA.findall(t)):
        return "INGLES"
    limpo = ABREVIA.sub("", t)
    if len(limpo) > 60 or len(limpo.split()) > 3 and FRASE.search(limpo):
        return "FRASE"
    return ""


def nomes(ext, d):
    """(numeros dos nomes, visivel) de uma ficha; None se nao e ficha"""
    if ext == "cre" and d[:4] == b"CRE ":
        return struct.unpack_from("<ii", d, 8), struct.unpack_from("<I", d, 0x28)[0] not in SEM_CORPO
    if ext == "itm" and d[:4] == b"ITM " and len(d) >= 0x72:
        flags, = struct.unpack_from("<I", d, 0x18)
        return struct.unpack_from("<ii", d, 8), bool(flags & 4) and res(d[0x3A:0x42]) not in R.NADA
    if ext == "spl" and d[:4] == b"SPL ":
        return struct.unpack_from("<i", d, 8), False  # vazia: magia interna; com nome, ele aparece no registro
    if ext == "sto" and d[:8] == b"STORV1.0":
        return struct.unpack_from("<i", d, 12), False
    return None


# efeito que so enfeita, avisa ou diz quem pode usar: nao faz o item ser outro
MUDO = {7, 8, 9, 50, 51, 52, 61, 65, 66, 115, 139, 141, 142, 169, 174, 177, 180, 181, 183, 187, 206, 215, 240, 267, 287, 291, 296, 318, 319, 321, 324, 327, 328, 330, 337, 342}


def faz(d, eu=""):
    """o que o item faz: tipo, encantamento, golpes e efeitos (sem enfeite, preco e lista de quem usa)"""
    cat, = struct.unpack_from("<H", d, 0x1C)
    if cat == PERGAMINHO:  # leva o nome da magia, de mago ou de sacerdote, em todos os originais
        return cat, 0, (), ()
    enc, oh, nh, oe, ie, ne = struct.unpack_from("<IIHIHH", d, 0x60)
    par = {eu.lower(), gemeas.IRMA.get(eu.lower(), "")} | {k for k, v in gemeas.IRMA.items() if v == eu.lower()} if eu else set()  # a troca de empunhadura cita a propria arma e a irma

    def cita(b):
        r = res(b)
        return "" if r.lower() in par else r

    def ef(i, n):
        out = []
        for p in range(oe + 0x30 * i, min(oe + 0x30 * (i + n), len(d) - 0x2F), 0x30):
            op, _alvo, _forca, a, b = struct.unpack_from("<HBBii", d, p)
            if op not in MUDO and not (op == 146 and res(d[p + 0x14:p + 0x1C]) == eu):
                out.append((op, a, b, d[p + 0x12], cita(d[p + 0x14:p + 0x1C])))
        return tuple(sorted(out))

    golpes = []
    for p in range(oh, min(oh + 0x38 * nh, len(d) - 0x37), 0x38):
        alcance_, = struct.unpack_from("<H", d, p + 0xE)
        acerto, = struct.unpack_from("<h", d, p + 0x14)
        bonus, tipo, q, i = struct.unpack_from("<hHHH", d, p + 0x1A)
        golpes.append((d[p], alcance_, d[p + 0x12], acerto, d[p + 0x18], d[p + 0x16], bonus, tipo, ef(i, q)))
    return cat, enc, tuple(golpes), ef(ie, ne)


def difere(a, b):
    """em palavras, o que muda de um item para o outro"""
    out = [n for n, x, y in zip(("tipo", "encantamento", "", "efeito"), a, b) if n and x != y]
    if len(a[2]) != len(b[2]):
        return out + ["usos"]
    for x, y in zip(a[2], b[2]):
        out += [n for n, v, w in zip(("modo", "alcance", "velocidade", "acerto", "dano", "dano", "dano", "tipo de dano", "efeito do uso"), x, y) if v != w]
    return list(dict.fromkeys(out))


def ditos(l, nums, lingua="tlk"):
    """os nomes que estes numeros dizem, sem o "+N" """
    tlk = getattr(l, lingua)
    return {base(tlk[i].strip()) for i in nums if 0 <= i < len(tlk)} - {""}


def nomes_dos_originais(originais):
    """{ext: todo nome que os jogos comprados dao a um personagem ou item}: nome fora daqui foi escrito por um mod, de proposito"""
    return {ext: {t for o in originais.values() for n in o.nomes(ext) for y in [nomes(ext, o.ler(n, ext))] if y for t in ditos(o, y[0])} for ext in ("cre", "itm")}


def trocado(l, ext, n, nums, originais, conhecidos):
    """{jogo: nome em portugues de la} se nenhum original com este arquivo chama a coisa assim; {} se o nome esta certo.
    O ingles decide quando o portugues difere: duas traducoes do mesmo nome nao sao troca."""
    la = {}
    for alt in {n, n[1:-1]} if n[0] == "z" and n[-1] == "z" else {n}:  # z...z: item do IWD1 que mudou de arquivo para nao cobrir o do BG
        for j, o in originais.items():
            y = nomes(ext, o.ler(alt, ext)) if alt == n or j == "IWD1" else None
            # do item vale o nome de identificado (o ultimo); da criatura, qualquer um dos dois
            nl = (y[0][-1:] if ext == "itm" and ditos(o, y[0][-1:]) else y[0]) if y else ()
            if ditos(o, nl):
                la[j] = nl, " / ".join(dict.fromkeys(o.txt(i) for i in nl if o.txt(i)))
    meus = nums[-1:] if ext == "itm" and ditos(l, nums[-1:]) else nums
    if not la or not ditos(l, meus) & conhecidos or any(ditos(l, meus) & ditos(originais[j], nl) or ditos(l, meus, "en") & ditos(originais[j], nl, "en") for j, (nl, _) in la.items()):
        return {}
    return {j: t for j, (_, t) in la.items()}


def itens_da_area(d):
    q, = struct.unpack_from("<H", d, 0x76)
    o, = struct.unpack_from("<I", d, 0x78)
    return {res(d[p:p + 8]) for p in range(o, min(o + 20 * q, len(d) - 7), 20)}


def alcance(l):
    ex = R.Exame(l)
    ini, sempre = ex.raizes()
    pai = ex.alcancar([("are", a) for a in ini.values()] + sorted(sempre))
    no_chao = {("itm", i): ("are", a) for e, a in list(pai) if e == "are" and l.ler(a, "are")[:8] == b"AREAV1.0"
               for i in itens_da_area(l.ler(a, "are")) if ex.existe("itm", i)}
    for n, de in no_chao.items():
        pai.setdefault(n, de)
    return pai


def achar(l, nos, voc, originais):
    """[{classe, arquivo, numeros, nome, original}]"""
    conhecidos = nomes_dos_originais(originais)
    out, por_nome = [], collections.defaultdict(list)
    for ext, n in sorted(nos):
        if ext not in ("cre", "itm", "spl", "sto") or ext == "itm" and (n.lower() in gemeas.DE or n.lower() in gemeas.IRMA):  # a copia do Norte e o mesmo item, com o mesmo nome
            continue
        d = l.ler(n, ext)
        x = nomes(ext, d)
        if not x:
            continue
        nums, visivel = x
        textos = [l.txt(i) for i in nums]
        achados = {}
        if ext == "cre" and visivel and not all(textos) or ext == "itm" and visivel and not any(textos):
            achados["VAZIO"] = " / ".join(textos)
        for t in textos:
            c = t and classe(t, voc)
            if c and (visivel or ext in ("spl", "sto")):
                achados.setdefault(c, t)
        if ext in ("cre", "itm") and visivel and any(textos):
            certo = trocado(l, ext, n, nums, originais, conhecidos[ext])
            if certo:
                out.append({"classe": "TROCADO", "arquivo": f"{n}.{ext}", "numeros": list(nums), "nome": textos[-1] or textos[0], "la": certo, "original": []})
        orig = {j: [o.txt(i) for i in y[0]] for j, o in originais.items() for y in [nomes(ext, o.ler(n, ext))] if y}
        for c, t in achados.items():
            igual = [j for j, ts in orig.items() if (not all(ts) if c == "VAZIO" else t in ts)]
            out.append({"classe": c, "arquivo": f"{n}.{ext}", "numeros": list(nums), "nome": t, "la": {j: " / ".join(dict.fromkeys(ts)) for j, ts in orig.items()}, "original": igual})
        if ext == "itm" and visivel and any(textos):
            por_nome[re.sub(r"\s+", " ", textos[1] or textos[0]).lower()].append((n, nums, faz(d, n), orig))
    for nome, v in sorted(por_nome.items()):
        fichas = collections.defaultdict(list)
        for x in v:
            fichas[x[2]].append(x)
        if len(fichas) < 2:
            continue
        # um mesmo original ja da o mesmo nome a todos estes (comparado LA, porque aqui o "+N" pode ter sido cortado)?
        junto = [j for j in originais if all(x[3].get(j) for g in fichas.values() for x in g[:1])
                 and set.intersection(*({t.lower() for t in x[3][j][-1:]} for g in fichas.values() for x in g[:1]))]
        g = list(fichas.items())
        out.append({"classe": "IGUAL", "arquivo": nome, "numeros": [], "nome": nome, "la": {}, "original": junto,
                    "grupos": [{"itens": [x[0] for x in v], "numeros": list(v[0][1]), "la": {j: t[-1] for j, t in v[0][3].items()}, "difere": difere(g[0][0], f)} for f, v in g]})
    return out


def chave(x):
    return f"{x['classe']}:{x['arquivo']}"


def motivo(x, mot):
    k = chave(x)
    return mot.get(k) or next((v for p, v in mot.items() if "*" in p and fnmatch.fnmatchcase(k, p)), "")


def conferir_propostas(l, props):
    """[problema]: arquivo que nao existe, ou nome proposto que outro item ja tem (trocaria uma colisao por outra)"""
    usados, out = collections.defaultdict(set), []
    for n in l.nomes("itm"):
        x = nomes("itm", l.ler(n, "itm"))
        if x and x[1]:
            usados[(l.txt(x[0][1]) or l.txt(x[0][0])).lower()].add(n)
    novos = collections.Counter(p["nome"].lower() for p in props if p["arquivo"].endswith(".itm"))
    for p in props:
        n, _, e = p["arquivo"].rpartition(".")
        if not l.ler(n, e):
            out.append(f"{p['arquivo']} nao existe")
        elif e == "itm" and (usados[p["nome"].lower()] - {n} and not p.get("igual_a") or novos[p["nome"].lower()] > 1):
            out.append(f"{p['arquivo']}: {p['nome']!r} ja e o nome de {sorted(usados[p['nome'].lower()])[:3]}")
    return out


def relatorio(achados, sem, mot, props):
    por = {p["arquivo"]: p for p in props}
    s = ["# P108: nomes do EET (gerado por nomes.py, nao editar)", "", "| Classe | Casos | Ja no original | Com motivo | Por resolver |", "|---|---|---|---|---|"]
    for c in CLASSES:
        v = [x for x in achados if x["classe"] == c]
        s.append(f"| {c} | {len(v)} | {sum(bool(x['original']) for x in v)} | {sum(bool(motivo(x, mot)) and not x['original'] for x in v)} | {sum(x['classe'] == c for x in sem)} |")
    s += ["", "## Nome certo proposto", "", "Trocar so o numero do texto DESTE arquivo: varios numeros servem a outros itens, e mudar o texto mudaria todos. Nunca o nome do arquivo.", "",
          "| Arquivo | Numeros hoje | Nome hoje | Ingles original | Nome certo | Por que |", "|---|---|---|---|---|---|"]
    s += [f"| {p['arquivo']} | {p['hoje']} | {p['era']} | {p.get('ingles', '')} | {p['nome']}{' (INVENTADO: o original nao distingue)' if p.get('inventado') else ''}{' (ja existe no texto n. ' + str(p['numero']) + ')' if p.get('numero') else ''} | {p['porque']} |" for p in props]
    resto = [x for x in sem if x["arquivo"] not in por and not any(f"{i}.itm" in por for g in x.get("grupos", ()) for i in g["itens"])]
    s += ["", "## Por resolver sem proposta", ""] + ([f"- {chave(x)}: {x['nome']}" for x in resto] or ["Nenhum."])
    s += ["", "## Ficam como estao, com motivo", ""]
    s += [f"- {chave(x)} ({x['nome'][:60]}): {motivo(x, mot)}" for x in achados if motivo(x, mot) and not x["original"]]
    return "\n".join(s) + "\n"


def abrir_originais(pastas=None):
    """{jogo: Leitor}, so com o que veio da loja (o override de la tem mods)"""
    out = {}
    for j, p in (pastas or ORIGINAIS).items():
        out[j] = Leitor(p)
        out[j].over = {}
        out[j].en = ler_tlk(p / "lang/en_US/dialog.tlk")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path, nargs="?", default=Path.home() / "Jogos/EET-iwd/eet", help="sem nome: a versao final")
    ap.add_argument("--conferir", action="store_true")
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    falta = [str(p) for p in ORIGINAIS.values() if not (p / "chitin.key").is_file()]
    if falta:
        print("falta o original (disco Kodak montado?):", *falta, file=sys.stderr)
        return 2
    originais = abrir_originais()
    voc = ingles([o.en for o in originais.values()], [o.tlk for o in originais.values()])
    l = Leitor(a.jogo)
    l.en = ler_tlk(a.jogo / "lang/en_US/dialog.tlk")
    nos = alcance(l)
    achados = achar(l, nos, voc, originais)
    mot = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    sem = [x for x in achados if not x["original"] and not motivo(x, mot)]
    props = json.loads(PROPOSTAS.read_text(encoding="utf-8")) if PROPOSTAS.exists() else []
    # proposta ja aplicada sai da lista sozinha
    for p in props:
        nome, _, e = p["arquivo"].rpartition(".")
        nums = (nomes(e, l.ler(nome, e)) or ((), 0))[0]
        p["hoje"], p["era"] = list(nums), " / ".join(dict.fromkeys(l.txt(i) for i in nums if l.txt(i)))
        p["feita"] = bool(nums) and all(l.txt(i) == p["nome"] for i in (nums[-1:] if e == "itm" else nums))
    props = [p for p in props if not p["feita"]]
    n = collections.Counter(e for e, _ in nos)
    print("olhados:", ", ".join(f"{n[e]} {q}" for e, q in (("cre", "personagens"), ("itm", "itens"), ("sto", "lojas"), ("spl", "magias"))))
    for c in CLASSES:
        v = [x for x in achados if x["classe"] == c]
        print(f"{c}: {len(v)}; ja no original {sum(bool(x['original']) for x in v)}; com motivo {sum(bool(motivo(x, mot)) and not x['original'] for x in v)}; por resolver {sum(x['classe'] == c for x in sem)}")
    for x in sem:
        extra = " || ".join(f"{','.join(g['itens'][:4])} {'/'.join(g['difere'])}" for g in x.get("grupos", ()))
        print(f"  {x['classe']} {x['arquivo']} {x['numeros'] or ''} {x['nome'][:70]!r} {x['la'] or ''}{extra}")
    ruins = conferir_propostas(l, props)
    print(f"propostas por aplicar: {len(props)}; com problema: {len(ruins)}", *ruins, sep="\n  ")
    if a.md:
        a.md.write_text(relatorio(achados, sem, mot, props), encoding="utf-8")
    if a.json:
        a.json.write_text(json.dumps(achados, ensure_ascii=False, indent=1), encoding="utf-8")
    return int(a.conferir and bool(sem))


if __name__ == "__main__":
    sys.exit(main())
