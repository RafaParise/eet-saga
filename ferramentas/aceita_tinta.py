#!/usr/bin/env python3
"""aceita_tinta.py - P127 da EET: todo item visível aceita tinta em cada parte dele, e de que cor cada parte começa? (só lê)

O desenho de arma, escudo e elmo é em cor falsa: 7 faixas da paleta, uma por parte, mais 21 faixas de mistura de duas partes (IESDP, efeito 7). A tinta entra pela faixa:
parte que o desenho tem, aceita qualquer cor. Armadura e roupa pintam o próprio corpo. Acusa, por item:
  SEM DESENHO    tem letras de boneco e nenhuma parte dele aparece, nem na figura nem no mapa: não há o que pintar
  FORA DO PADRÃO o desenho não é BAM V1 com a paleta de cor falsa (nem de fábrica): a tinta sairia em cor errada
  LUGAR RUIM     efeito de cor num lugar que não existe (o IESDP avisa que o jogo fecha)
  NÃO SEGURA     a cor do item não está marcada como "enquanto vestido": pode sumir, e aí não há cor original
  CORPO          corpo que veste armadura e não tem cor falsa ligada, ou tem um nível fora do padrão
Informa, sem reprovar:
  cor própria    a parte já tem cor no item: é a cor original dela
  da pessoa      a parte aparece e o item não diz a cor: ela sai da cor da pessoa que veste (GemRB; no motor da EE é provável, falta a foto)
  brilho         efeito 8, 9 ou 50 a 52 por cima da parte: a tinta entra e o brilho continua

Uso: python3 aceita_tinta.py JOGO [--ferramentas PASTA] [--regua PASTA] [--originais PASTA...] [--partes JSON] [--itens JSON] [--md SAIDA] [--provar [--tph ARQ]]
  --partes  {letras: {parte: [% da figura, % do mapa]}}: o que a janela do Rupert deve oferecer para cada desenho
  --itens   a ficha de cada item: partes com cor própria, da pessoa e com brilho
  --provar  instala o cor_que_segura.tph (o conserto do NÃO SEGURA) com o WeiDU numa miniatura em /tmp, confere byte a byte, repete, desinstala e apaga
Saída 0 = nada acusado (com --provar: provado); 1 = há achado sem motivo; 2 = não deu para ler. Só saem códigos e números.
NÃO prova: quem ganha quando a pessoa e o item pintam a mesma parte, nem a cor vista em jogo.
"""
import argparse
import collections
import itertools
import json
import re
import struct
import sys
import tempfile
import zlib
from pathlib import Path

CASA = Path.home() / "Projetos"
PARTES = "metal", "cor menor", "cor maior", "pele", "couro", "armadura", "cabelo"
ROSTO = {3, 6}  # pele e cabelo vistos pela viseira ou acima da gola: são de quem veste, não do item
PARES = tuple(itertools.combinations(range(7), 2))  # as 21 misturas de 8 tons, de 88 a 255, nesta ordem
LUGAR = {"armadura": 0, "arma": 1, "escudo": 2, "elmo": 3}
CORES, BRILHOS, VESTIDO = (7,), (8, 9, 50, 51, 52), 2
FAIXAS = slice(16, 88 * 4)  # a parte da paleta que diz se o desenho é em cor falsa


def peso(px):
    """[quanto de cada parte] nos pontos de um quadro; a mistura conta metade para cada uma"""
    v = [0.0] * 7
    for i, n in collections.Counter(px).items():
        if 4 <= i < 88:
            v[(i - 4) // 12] += n
        elif i >= 88:
            for p in PARES[(i - 88) // 8]:
                v[p] += n / 2
    return v


def aparecem(v):
    """{parte: %} do que se vê: 3 pontos ou mais e 2% do desenho"""
    t = sum(v)
    return {p: round(100 * n / t) for p, n in enumerate(v) if n >= 3 and n >= 0.02 * t}


def efeitos(b):
    """[(opcode, lugar, quando)] dos efeitos de cor que valem com o item vestido"""
    of, ini, n = struct.unpack_from("<IHH", b, 0x6A)
    out = []
    for p in range(of + 48 * ini, of + 48 * (ini + n), 48):
        if p + 48 <= len(b) and (op := struct.unpack_from("<H", b, p)[0]) in CORES + BRILHOS:
            out.append((op, struct.unpack_from("<I", b, p + 8)[0] & 0xFF, b[p + 12]))
    return out


def lugar_ruim(lugar):
    return lugar != 0xFF and (lugar >> 4 > 3 or lugar & 15 > 6)


def remendado(b):
    """o item como o cor_que_segura.tph o deixa: efeito 7 com "quando" 0 passa a 2"""
    if len(b) < 0x72 or b[:4] != b"ITM " or not b[0x18] & 4:
        return b
    r = bytearray(b)
    of, ini, n = struct.unpack_from("<IHH", b, 0x6A)
    for p in range(of + 48 * ini, of + 48 * (ini + n), 48):
        if p + 48 <= len(b) and struct.unpack_from("<H", b, p)[0] == 7 and b[p + 12] == 0:
            r[p + 12] = VESTIDO
    return bytes(r)


def soltos(efs):
    """os lugares cuja única cor não está marcada como "enquanto vestido" """
    return sorted({l for op, l, q in efs if op in CORES and q != VESTIDO} - {l for op, l, q in efs if op in CORES and q == VESTIDO})


def ficha(classe, partes, efs):
    """{parte: 'cor própria' | 'da pessoa'} e as partes com brilho"""
    def pega(ops, segura):
        ls = {l for op, l, q in efs if op in ops and (q == VESTIDO or not segura)}
        return set(range(7)) if 0xFF in ls else {l & 15 for l in ls if l >> 4 == LUGAR[classe]}
    propria, brilho = pega(CORES, True), pega(BRILHOS, False)
    return {p: "cor própria" if p in propria else "da pessoa" for p in sorted(partes)}, sorted(brilho & set(partes))


def mesma_divisao(corpo, golpe, folga=0.2):
    """o golpe divide os pontos entre as 7 partes como o corpo parado, com `folga`? (medido: irmaos diferem ate 0,07)"""
    if not golpe or not sum(golpe) or not sum(corpo):
        return False
    return all(abs(x / sum(corpo) - y / sum(golpe)) <= folga for x, y in zip(corpo, golpe))


class Desenhos:
    def __init__(self, j, cor, cob):
        self.j, self.cor, self.cob, self.nomes = j, cor, cob, j.nomes(cob.BAM)
        self.paletas = collections.defaultdict(set)

    def le(self, n, quais):
        """partes de um BAM; None se não existe. Guarda a paleta para se saber quem está fora do padrão"""
        if n not in self.nomes:
            return None
        try:
            b = self.cor.abre(self.j.pega(n, self.cob.BAM))
            if b[:8] != b"BAM V1  ":
                self.paletas[b[:8]].add(n)
                return None
            o = struct.unpack_from("<I", b, 16)[0]
            v = [sum(x) for x in zip([0.0] * 7, *(peso(q[2]) for q in self.cor.quadros(b, quais)[0]))]
            if aparecem(v):  # desenho em branco (o elmo invisível) não tem cor a conferir
                self.paletas[b[o:o + 1024][FAIXAS]].add(n)
            return v
        except (ValueError, struct.error, zlib.error, KeyError, IndexError):
            self.paletas[b"ilegivel"].add(n)
            return None

    def so_paleta(self, n):
        """guarda so a paleta, sem pesar o desenho: os outros movimentos de um corpo sao milhares (27/12/2026: so o G1 era lido, e a funda do vampiro, Y16B1SS, passou com as cores trocadas)"""
        try:
            b = self.cor.abre(self.j.pega(n, self.cob.BAM))
            o = struct.unpack_from("<I", b, 16)[0]
            self.paletas[b[o:o + 1024][FAIXAS] if b[:8] == b"BAM V1  " else b[:8]].add(n)
        except (ValueError, struct.error, zlib.error, KeyError, IndexError):
            self.paletas[b"ilegivel"].add(n)

    def fora(self):
        """os desenhos que não têm a paleta da maioria"""
        if not self.paletas:
            return set()
        maior = max(self.paletas, key=lambda k: len(self.paletas[k]))
        return {n for k, ns in self.paletas.items() if k != maior for n in ns}


def corpos_ini(j, cob):
    """{corpo: (cor falsa ligada, [prefixos por nível])} dos que vestem armadura"""
    cs = {}
    for n, tipo, _, _, _, pre in cob.corpos(j)[0]:
        t = j.pega(n, cob.INI).decode("latin1").lower()
        v = re.search(r"^false_color\s*=\s*(\d)", t, re.M)
        cs[n] = tipo, bool(v and v[1] == "1"), pre
    return cs


def levanta(j, cor, cob):
    d = Desenhos(j, cor, cob)
    alturas = sorted({x[2] for x in cob.corpos(j)[0] if x[1] == "novo"} | {y for x in cob.corpos(j)[0] if x[1] == "novo" for y in x[3:5]})
    itens, achados, vistos, conta = {}, [], {}, collections.Counter()
    cs = corpos_ini(j, cob)
    corpo = {}  # nível de armadura: partes que o corpo da maioria mostra
    niveis = collections.defaultdict(list)
    lidos, movimentos, outros = set(), {}, []
    for c, (tipo, liga, pre) in cs.items():
        if not liga:
            achados.append(("CORPO", c, "", "cor falsa desligada no INI"))
        for i, p in enumerate(pre, 1):
            v = d.le(p + "G1", 99)  # os primeiros ciclos do corpo novo são quadros vazios de 1 ponto
            if v:
                niveis[i].append(set(aparecem(v)))
                lidos.add(p + "G1")
                movimentos[p] = v
    for n in sorted(x for x in d.nomes if len(x) > 6 and any(x[:k] in movimentos for k in (4, 5, 6)) and x not in lidos):
        d.so_paleta(n)
        outros.append(n)
    for i, vs in niveis.items():
        corpo[i] = {p for p in range(7) if 2 * sum(p in v for v in vs) > len(vs)}
    for n in sorted(j.nomes(cob.ITM)):
        b = j.pega(n, cob.ITM)
        p = cob.pedidos(b)
        if not p:
            continue
        t, letras = p[:2]
        cl = cor.classe(t) or ("armadura" if t in cob.ARMADURA else None)
        efs = efeitos(b)
        for op, l, _ in efs:
            if lugar_ruim(l):
                achados.append(("LUGAR RUIM", n, letras, f"efeito {op}, lugar 0x{l:X}"))
        if soltas := soltos(efs):
            achados.append(("NÃO SEGURA", n, letras, "lugar " + " ".join(f"0x{x:X}" for x in soltas)))
        if not cl or not letras:
            conta[(cl or "capa") + " sem boneco"] += 1
            continue
        if cl == "armadura":
            partes = corpo.get(int(letras[0]) if letras[0].isdigit() else 0, set())
        else:
            if letras not in vistos:
                fig, mapa = d.le(f"WPL{letras}INV", None), d.le(f"WQL{letras}G1", 4)
                for a in alturas:
                    d.le(f"{a}{letras}G1", 1)
                vistos[letras] = aparecem(fig or [0] * 7), aparecem(mapa or [0] * 7)
            partes = set(vistos[letras][0]) | set(vistos[letras][1])
        partes = partes - ROSTO
        if not partes:
            achados.append(("SEM DESENHO", n, letras, cl))
            continue
        cores, brilho = ficha(cl, partes, efs)
        itens[n] = {"classe": cl, "letras": letras, "partes": {PARTES[k]: v for k, v in cores.items()}, "brilho": [PARTES[k] for k in brilho]}
    usados = collections.defaultdict(list)
    for n, f in itens.items():
        usados[f["letras"]].append(n)
    fora = d.fora()
    for n in outros:  # tabela diferente com os pontos nas faixas certas nao muda nada: com cor falsa o motor troca a tabela pelas cores da pessoa (23 assim, medidos em 27/12/2026)
        if n in fora and mesma_divisao(movimentos[next(n[:k] for k in (6, 5, 4) if n[:k] in movimentos)], d.le(n, None)):
            fora.discard(n)
    for x in sorted(fora):
        achados.append(("FORA DO PADRÃO", x, "", "paleta diferente da cor falsa da maioria"))
    return {"itens": itens, "achados": achados, "partes": vistos, "corpo": corpo, "corpos": len(cs), "desenhos": sum(map(len, d.paletas.values())), "sem boneco": conta}


def separa(achados, originais):
    """(sem motivo, com motivo); motivo = o mesmo achado, com o mesmo nome, está no jogo comprado"""
    la = collections.defaultdict(list)
    for nome, r in originais.items():
        for a in r["achados"]:
            la[tuple(a)].append(nome)
    return [a for a in achados if tuple(a) not in la], [(*a, "de fábrica: " + ", ".join(la[tuple(a)])) for a in achados if tuple(a) in la]


def relatorio(r, aberto, motivo):
    por = collections.defaultdict(collections.Counter)
    for f in r["itens"].values():
        c = por[f["classe"]]
        c["itens"] += 1
        c["toda"] += set(f["partes"].values()) == {"cor própria"}
        c["mista"] += len(set(f["partes"].values())) == 2
        c["pessoa"] += set(f["partes"].values()) == {"da pessoa"}
        c["brilho"] += bool(f["brilho"])
    s = [f"{len(r['itens'])} itens com desenho, todos com pelo menos uma parte que aceita tinta; {r['desenhos']} desenhos e {r['corpos']} corpos conferidos.",
         "Fora da conta, não têm boneco: " + ", ".join(f"{k.replace(' sem boneco', '')} {v}" for k, v in sorted(r["sem boneco"].items())) + ".", "",
         "| Classe | Itens | Toda parte com cor própria | Parte própria e parte da pessoa | Só cor da pessoa | Com brilho |", "|---|---|---|---|---|---|"]
    s += [f"| {k} | {c['itens']} | {c['toda']} | {c['mista']} | {c['pessoa']} | {c['brilho']} |" for k, c in sorted(por.items())]
    s += ["", "Parte que aparece e fica na cor da pessoa (itens):", ""]
    q = collections.Counter((f["classe"], p) for f in r["itens"].values() for p, v in f["partes"].items() if v == "da pessoa")
    s += [f"- {c}, {p}: {n}" for (c, p), n in sorted(q.items(), key=lambda x: (x[0][0], -x[1]))]
    ca, cm = (collections.Counter(a[0] for a in x) for x in (aberto, motivo))
    s += ["", "| Achado | Sem motivo | De fábrica |", "|---|---|---|"] + [f"| {t} | {ca[t]} | {cm[t]} |" for t in sorted(ca | cm)] + [""]
    s += [f"- {t} {n} {l}: {d}".replace("  ", " ").replace(" :", ":") for t, n, l, d in aberto]
    return "\n".join(s)


def tabela_partes(vistos):
    """{letras: {parte: [% da figura, % do mapa]}}"""
    return {l: {PARTES[p]: [f.get(p, 0), m.get(p, 0)] for p in sorted((set(f) | set(m)) - ROSTO)} for l, (f, m) in sorted(vistos.items()) if f or m}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--ferramentas", type=Path, default=Path(__file__).resolve().parent)
    ap.add_argument("--regua", type=Path, default=CASA / "univo-unificado/entregas-eet", help="onde estão cobertura_bonecos.py e cor_e_figura.py")
    ap.add_argument("--originais", type=Path, nargs="+", default=[])
    ap.add_argument("--partes", type=Path)
    ap.add_argument("--itens", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--provar", action="store_true")
    ap.add_argument("--tph", type=Path, default=Path(__file__).resolve().parents[1] / "mods/univo_eet/lib/cor_que_segura.tph")
    o = ap.parse_args(argv)
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(o.regua))
    try:
        import cobertura_bonecos as cob
        import cor_e_figura as cor
        j = cob.Jogo(o.jogo, o.ferramentas)
        if o.provar:
            from golpes_variados import provar
            itens = {n: j.pega(n, cob.ITM) for n in sorted(j.nomes(cob.ITM))}
            with tempfile.TemporaryDirectory(prefix="tinta-") as d:
                erros = provar(o.jogo, itens, o.tph, Path(d), remendado)
            print(f"{len(erros)} erros", *erros[:10], sep="\n")
            return int(bool(erros))
        r = levanta(j, cor, cob)
        aberto, motivo = separa(r["achados"], {p.name: levanta(cob.Jogo(p, o.ferramentas), cor, cob) for p in o.originais})
    except (OSError, ImportError, ValueError, KeyError) as e:
        print(f"não deu para ler: {e!r}", file=sys.stderr)
        return 2
    if not r["itens"]:
        print("nenhum item visível: a pasta é mesmo a do jogo?", file=sys.stderr)
        return 2
    txt = relatorio(r, aberto, motivo)
    print(txt)
    if o.partes:
        o.partes.write_text(json.dumps(tabela_partes(r["partes"]), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if o.itens:
        o.itens.write_text(json.dumps(r["itens"], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    if o.md:
        o.md.write_text("# Todo item aceita tinta? (P127, medida)\n\nGerado por `aceita_tinta.py`; não editar à mão.\n\n" + txt + "\n", encoding="utf-8")
    return int(bool(aberto))


if __name__ == "__main__":
    sys.exit(main())
