#!/usr/bin/env python3
"""juiz_classes.py - diz que classe ou kit e dominado por outro da mesma base (so le). Pedidos P319, P322 (28/12/2026).

Dominado = o outro e igual ou melhor em TODOS os olhos, e melhor em algum, no mesmo nivel. Dominado em todos os niveis medidos = ninguem teria motivo para escolher.
Numero compara por tamanho; poder, imunidade, magia que aprende, arma e armadura comparam por CONJUNTO: so domina quem tem tudo o que o outro tem. Dois kits com
poderes diferentes nao se dominam: ali a decisao e de leitura e de partida, nao deste programa.
Usa a regua de medir_classes.py e acrescenta: magias de especialista (+1 por circulo, dada pelo motor), escolas proibidas, itens que o kit pode usar (marcas do .itm)
e o golpe medio da melhor forma ou animal chamado (docs/KITS-FORMAS-DRUIDA.md).
LIMITES: nao ve exigencia de atributo, raca ou alinhamento, nem trava de item por roteiro (efeito 319), nem a pena de atributo da criacao (ABCLSMOD.2da); efeito permanente
que a regua nao le conta como poder, mesmo se for pena. E leitura, nao partida.
Uso: python3 ferramentas/juiz_classes.py JOGO [--niveis 1,10,20,30] [--classe DRUID] [--md ARQUIVO]      sai 1 se ha dominado em todos os niveis
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir_classes as mc

RAIZ = Path(__file__).resolve().parent.parent
# olho: (nome para gente, +1 = maior e melhor, -1 = menor e melhor, 0 = conjunto; folga que conta como empate)
OLHOS = {"vida": ("vida", 1, 0), "thac0": ("TAC0", -1, 0), "dpr": ("dano por rodada", 1, .2), "ca": ("CA dos poderes", -1, 0), "prot": ("proteções", -1, .1),
         "rm": ("resistência à magia", 1, 0), "fis": ("resistência física", 1, 0), "costas": ("golpe pelas costas", 1, 0), "magias": ("magias por dia", 1, 0),
         "circulo": ("círculo mais alto", 1, 0), "aprende": ("magias que pode aprender", 0, 0), "poderes": ("poderes", 0, 0), "quais": ("imunidades", 0, 0),
         "ladino": ("pontos de ladrão por nível", 1, 0), "surto": ("surto de magia", -1, 0),
         "armadura": ("armaduras", 0, 0), "armas": ("armas", 0, 0), "forma": ("golpe da melhor forma", 1, .5), "animal": ("golpe do animal", 1, .5)}
BIT = {"MAGE": 18, "SORCERER": 18, "FIGHTER": 11, "CLERIC": 7, "THIEF": 22, "BARD": 6, "PALADIN": 20, "DRUID": 30, "SHAMAN": 30, "RANGER": 21, "MONK": 29}
PERICIAS = range(89, 111)  # de espada bastarda a clava, no byte 0x31 do .itm
# efeitos que a regua ja transforma em numero; feitico permanente com outro efeito entra como poder. Enfeite (icone, som, texto) nao conta.
NA_REGUA = {0, 1, 18, 33, 34, 35, 36, 37, 54, 73, 86, 87, 88, 89, 101, 146, 148, 166, 177, 278, 284, 285, 289, 306, 325, 326}
ENFEITE = {50, 61, 139, 141, 142, 169, 174, 215, 240, 267, 321, 330}
SECAO = {"Druida sem kit": "DRUID", "Totêmico": "TOTEMIC_DRUID", "Metamorfo": "SHAPESHIFTER", "Vingador": "BEAST_FRIEND"}


def domina(a, b):
    """Olhos em que a vence b, se a domina b; senao None."""
    vence = []
    for o, (_, sinal, folga) in OLHOS.items():
        if not sinal:
            if not a[o] >= b[o]:
                return None
            if a[o] > b[o]:
                vence.append(o)
            continue
        d = (a[o] - b[o]) * sinal
        if d < -folga - 1e-9:
            return None
        if d > folga + 1e-9:
            vence.append(o)
    return vence or None


def julgar(linhas):
    """[(classe, dominado, dominante, {nivel: olhos})] so dentro da mesma classe de base."""
    por = {}
    for r in linhas:
        por.setdefault((r["classe"], r["kit"]), {})[r["nivel"]] = r
    saida = []
    for (cb, b), nb in por.items():
        for (ca, a), na in por.items():
            if ca == cb and a != b:
                onde = {n: v for n in nb if n in na and (v := domina(na[n], nb[n]))}
                if onde:
                    saida.append((cb, b, a, onde))
    return saida


def usavel(item, bit, mascara):
    """Marcas do .itm: classe em 0x1E; kit em quatro bytes, do mais alto (0x29) ao mais baixo (0x2F)."""
    if struct.unpack_from("<I", item, 0x1E)[0] >> bit & 1:
        return False
    return not (item[0x29] << 24 | item[0x2B] << 16 | item[0x2D] << 8 | item[0x2F]) & mascara


def formas(texto):
    """{kit: [(nivel em que vale, 'forma' ou 'animal', media por rodada)]} da tabela medida pelo nucleo."""
    saida, kit = {}, None
    for l in texto.splitlines():
        if l.startswith("## "):
            kit = SECAO.get(l[3:].strip())
        c = [x.strip() for x in l.strip("|").split("|")]
        if kit and l.startswith("|") and (m := re.search(r"\(([\d, ]+)(?:; degrau (\d+))?\)", c[0])):
            media = float(c[9].replace(",", "."))
            saida.setdefault(kit, []).append((int(m[2]) if m[2] else int(m[1].split(",")[0]), "animal" if m[2] else "forma", media))
    return saida


class Juiz(mc.Medidor):
    def __init__(self, pasta, texto_formas):
        super().__init__(pasta)
        self.formas = formas(texto_formas)
        itens = [d for n in self.l.nomes("itm") if len(d := self.l.ler(n, "itm") or b"") >= 0x72]
        itens = [d for d in itens if struct.unpack_from("<I", d, 0x18)[0] & 4 and struct.unpack_from("<I", d, 0x0C)[0] not in (0, 0xFFFFFFFF)]  # cai e tem nome: fora o corpo de criatura
        self.corpo = [d for d in itens if struct.unpack_from("<H", d, 0x1C)[0] == 2]
        self.arma = [d for d in itens if d[0x31] in PERICIAS]
        self.arcanas = [d for n in self.l.nomes("spl") if re.fullmatch(r"spwi[1-9]\d\d", n) and len(d := self.l.ler(n, "spl") or b"") >= 0x72
                        and struct.unpack_from("<I", d, 8)[0] not in (0, 0xFFFFFFFF)]
        self.kits = {r["ROWNAME"].upper(): r for r in self.tab("kitlist").values()}

    def olhos(self, r):
        k, c, n = r["kit"], r["classe"], r["nivel"]
        linha = self.kits.get(k) if k != c else None
        mascara = int(linha["UNUSABLE"], 16) if linha else 0x4000 if c == "MAGE" else 0
        if (k, "itens") not in self.t:
            prof = {int(x["ID"]): int(x.get(k, x.get(c, 0))) for x in self.tab("weapprof").values()}
            tipos = frozenset(i for i, d in enumerate(self.arma) if prof.get(d[0x31], 0) > 0 and usavel(d, BIT[c], mascara))
            veste = frozenset(i for i, d in enumerate(self.corpo) if usavel(d, BIT[c], mascara))
            escola = mascara & 0x3FC0 if c == "MAGE" else 0
            sabe = frozenset(i for i, d in enumerate(self.arcanas) if not struct.unpack_from("<I", d, 0x1E)[0] & escola) if c in ("MAGE", "BARD") else frozenset()
            self.t[(k, "itens")] = (veste, tipos, sabe, bool(escola))
        arm, tipos, sabe, especial = self.t[(k, "itens")]
        f = [x for x in self.formas.get(k, []) if x[0] <= n]
        return {**r, "armadura": arm, "armas": tipos, "aprende": sabe, "poderes": self.ganha(r["clab"], n), "surto": int(k == "WILDMAGE"), "ladino": self.ladino(k, c),
                "magias": r["magias"] + (r["circulo"] if especial else 0),
                "forma": max([m for _, t, m in f if t == "forma"] or [0]), "animal": max([m for _, t, m in f if t == "animal"] or [0])}

    def ladino(self, kit, classe):
        r = self.tab("thiefskl").get(kit) or self.tab("thiefskl").get(classe)
        return int(r["LEVEL_POINTS"]) if r else 0

    def ganha(self, clab, nivel):
        """Conjunto de (poder, vez): 3 usos do mesmo poder contam mais que 2, e so contra o mesmo poder."""
        s = set()
        for hab in (self.tab(clab) if clab else {}).values():
            for n in range(1, nivel + 1):
                v = hab.get(str(n), "****").upper()
                nome = v[3:].lower()
                if v[:3] == "AP_":
                    if not {e[0] for e in mc.efeitos_spl(self.l.ler(nome, "spl") or b"", nivel)} - NA_REGUA - ENFEITE:
                        continue
                elif v[:3] != "GA_":
                    continue
                s.add((nome, sum(x == nome for x, _ in s)))
        return frozenset(s)


def texto(achados, niveis):
    s = []
    for c, b, a, onde in sorted(achados, key=lambda x: (-len(x[3]), x[0], x[1])):
        s.append(f"{'SEMPRE' if len(onde) == len(niveis) else 'nivel ' + ', '.join(map(str, sorted(onde))):18} {c}: {b} dominado por {a} em "
                 + ", ".join(OLHOS[o][0] for o in dict.fromkeys(o for v in onde.values() for o in v)))
    return "\n".join(s)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    ap.add_argument("--niveis", default="1,10,20,30")
    ap.add_argument("--classe")
    ap.add_argument("--md")
    ap.add_argument("--ver", help="mostra todos os olhos destas classes ou kits, separados por virgula")
    a = ap.parse_args(argv)
    j = Juiz(a.jogo, (RAIZ / "docs/KITS-FORMAS-DRUIDA.md").read_text(encoding="utf-8"))
    niveis = [int(x) for x in a.niveis.split(",")]
    linhas = [j.olhos({**j.medir(*q, n), "clab": q[2]}) for q in j.classes() if not a.classe or a.classe.upper() == mc.PURAS[q[1]] for n in niveis]
    if a.ver:
        for r in linhas:
            if r["kit"] in a.ver.upper().split(","):
                print(r["kit"], r["nivel"], {o: len(r[o]) if isinstance(r[o], frozenset) else r[o] for o in OLHOS})
        return 0
    achados = julgar(linhas)
    sempre = [x for x in achados if len(x[3]) == len(niveis)]
    t = texto(achados, niveis)
    if a.md:
        Path(a.md).write_text("# Classes e kits dominados\n\nGerado por `ferramentas/juiz_classes.py`; leitura de arquivo, sem partida.\n\n```\n" + t + "\n```\n", encoding="utf-8")
    print(t)
    print(f"{len(linhas) // len(niveis)} classes e kits, niveis {a.niveis}: {len({x[1] for x in sempre})} dominados em todos, {len({x[1] for x in achados})} em algum")
    return 1 if sempre else 0


if __name__ == "__main__":
    raise SystemExit(main())
