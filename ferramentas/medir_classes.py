#!/usr/bin/env python3
"""medir_classes.py - numeros de cada classe e kit por nivel, lidos das tabelas do jogo (so le). Pedido P66 (23/12/2026).

Para cada classe pura e kit, nos niveis pedidos: vida (dado cheio, sem Constituicao), THAC0 e ataques com a arma da classe, dano medio por rodada
contra uma armadura de referencia do nivel, bonus de armadura dos poderes, protecao contra magia (media), resistencia a magia, golpe pelas costas,
magias por dia e quantos usos de poderes a classe ja ganhou.
Regua igual para todos: sem atributo alto, uma arma so, espada longa 1d8 magica conforme o nivel; estrelas: o maximo que a WEAPPROF deixa, com 1 a cada 3 niveis
para guerreiros (4 no comeco) e a cada 4 para os outros. Monge usa o punho da monkfist.2da. HLA, itens e poderes ATIVADOS ficam fora: a regua mede o corpo da classe.
Uso: python3 ferramentas/medir_classes.py JOGO [--niveis 1,8,14,20,30,40] [--md ARQUIVO] [--classe MONK]
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

PURAS = {1: "MAGE", 2: "FIGHTER", 3: "CLERIC", 4: "THIEF", 5: "BARD", 6: "PALADIN", 11: "DRUID", 12: "RANGER", 19: "SORCERER", 20: "MONK", 21: "SHAMAN"}
CLAB = {1: "clabma01", 2: "clabfi01", 3: "clabpr01", 4: "clabth01", 5: "clabba01", 6: "clabpa01", 11: "clabdr01", 12: "clabrn01", 19: "clabma01", 20: "clabmo01", 21: "clabsh01"}
SAVE = {1: "savewiz", 2: "savewar", 3: "saveprs", 4: "saverog", 5: "saverog", 6: "savewar", 11: "saveprs", 12: "savewar", 19: "savewiz", 20: "savemonk", 21: "saveprs"}
MAGIA = {1: "mxsplwiz", 3: "mxsplprs", 5: "mxsplbrd", 6: "mxsplpal", 11: "mxspldru", 12: "mxsplran", 19: "mxsplsrc", 21: "mxsplshm"}
GUERREIROS = {2, 6, 12}
# armadura do inimigo e bonus da arma esperados no nivel (regua, nao medida)
ALVO = ((1, 6, 0), (8, 2, 1), (14, -2, 2), (20, -5, 3), (30, -8, 4), (40, -10, 5))
ATAQUES = {0: 0, 1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 6: .5, 7: 1.5, 8: 2.5, 9: 3.5, 10: 4.5}


def ler_2da(txt):
    """(padrao, {linha: {coluna: valor}}); nomes em maiusculas."""
    ls = [x.split() for x in txt.replace("\r", "").split("\n")]
    ls = [x for x in ls[1:] if x]
    cab = [c.upper() for c in ls[1]]
    linhas = {}
    for x in ls[2:]:
        nome, n = x[0].upper(), 2
        while nome in linhas:  # tabela de kit repete o nome da linha (ABILITY, UVPURA): cada uma vale
            nome, n = f"{x[0].upper()}#{n}", n + 1
        linhas[nome] = dict(zip(cab, x[1:]))
    return ls[0][0], linhas


def efeitos_spl(d, nivel):
    """Efeitos do feitico na habilidade que vale neste nivel: [(op, p1, p2, tempo, recurso)]."""
    if len(d) < 0x72:
        return []
    oa, na, oe = struct.unpack_from("<IHI", d, 0x64)
    melhor = None
    for i in range(na):
        p = oa + 0x28 * i
        if struct.unpack_from("<H", d, p + 0x10)[0] <= max(nivel, 1):
            melhor = p
    if melhor is None:
        return []
    n, ini = struct.unpack_from("<HH", d, melhor + 0x1E)
    saida = []
    for i in range(ini, ini + n):
        p = oe + 0x30 * i
        op, _alvo, _poder, p1, p2, tempo = struct.unpack_from("<HBBiiB", d, p)
        rec = d[p + 0x14:p + 0x1C].split(b"\0")[0].decode("latin-1").lower()
        saida.append((op, p1, p2, tempo, rec))
    return saida


def vida(tab, nivel):
    total = 0
    for n in range(1, nivel + 1):
        r = tab.get(str(n)) or tab[max(tab, key=int)]
        total += int(r["SIDES"]) * int(r["ROLLS"]) + int(r["MODIFIER"])
    return total


def estrelas(maximo, nivel, guerreiro):
    return min(maximo, (2 if guerreiro and maximo > 1 else 1) + nivel // (3 if guerreiro else 4))


def ataques_por_estrela(valor):
    """wspatck.2da: ataques a mais; negativo = meio ataque a menos (-1 = 1,5 no total)."""
    return valor if valor >= 0 else -valor - .5


def ataques_punho(nivel, divisor):
    """Lido no executavel 2.7.3 (CheckCombatStatsWeapon): meio ataque a cada `divisor` niveis, contando ate o nivel 20."""
    return 1 + min(nivel, 20) // divisor / 2


def referencia(nivel):
    return [r for r in ALVO if r[0] <= nivel][-1][1:]


def acerto(thac0, ca):
    return min(max((21 - (thac0 - ca)) / 20, .05), .95)


class Medidor:
    def __init__(self, pasta):
        from lojas_itens import Leitor
        self.l = Leitor(pasta)
        self.t = {}
        self.spl = {}

    def tab(self, nome):
        if nome.lower() not in self.t:
            d = self.l.ler(nome.lower(), "2da")
            if not d:
                raise SystemExit(f"tabela {nome} nao existe neste jogo")
            self.t[nome.lower()] = ler_2da(d.decode("latin-1"))[1]
        return self.t[nome.lower()]

    def classes(self):
        for c, nome in PURAS.items():
            yield nome, c, CLAB[c]
        for r in self.tab("kitlist").values():
            c = int(r["CLASS"]) if r.get("CLASS", "*").isdigit() else 0
            if c in PURAS and r["ABILITIES"] != "*" and r["ROWNAME"] not in ("GRIZZLY_BEAR", "LATHANDER_X", "UVMONT"):  # o ultimo e so do Montaron (2730): nao se escolhe na criacao
                yield r["ROWNAME"].upper(), c, "clabma01" if r["ROWNAME"].upper() == "WILDMAGE" else r["ABILITIES"].lower()  # o motor da a do mago ao desvairado (partida de 29/12)

    def linha(self, tabela, kit, classe):
        t = self.tab(tabela)
        # HPCLASS escreve alguns kits com outro nome (ARCHER, BEAST_MASTER)
        apelidos = {"FERALAN": "ARCHER", "BEASTMASTER": "BEAST_MASTER"}
        return t.get(kit) or t.get(apelidos.get(kit, "")) or t.get(PURAS[classe])

    def vale(self, linha, p1, classe, kit, nivel):
        """a condicao de um 326 (linha da splprot) para esta classe, kit e nivel; estado que ninguem tem ainda vale por falso"""
        r = list(self.tab("splprot").values())[linha] if linha < len(self.tab("splprot")) else None
        if not r:
            return True
        stat, valor, rel = (int(x, 0) if x.lstrip("-").replace("x", "").isalnum() else 0 for x in list(r.values())[-3:])
        valor = p1 if valor == -1 else valor
        tem = {0x10D: classe, 152: kit, 34: nivel, 68: 0, 69: 0, 0x112: None}.get(stat, "?")
        if tem == "?":
            return True
        if tem is None:
            return rel == 5
        return {0: tem <= valor, 1: tem == valor, 2: tem < valor, 3: tem > valor, 4: tem >= valor, 5: tem != valor}.get(rel, True)

    def poderes(self, clab, nivel, classe=0, kit=""):
        """(efeitos permanentes somados, usos de poderes ganhos, magias que faltaram ler). O 321 tira o que o feitico citado tinha posto: os nossos poderes se renovam a cada nivel (29/12: o Bobo com +10 de armadura)"""
        ativos, usos, faltam, dados = [], 0, set(), []
        numero = next((int(r["KITIDS"], 0) for r in self.tab("kitlist").values() if r["ROWNAME"].upper() == kit.upper()), 0x4000) if kit not in PURAS.values() else 0x4000

        def aplicar(nome, prof=0):
            if nome not in self.spl:
                self.spl[nome] = self.l.ler(nome, "spl")
            if not self.spl[nome]:
                faltam.add(nome)
            por = lambda k, v, modo="soma": ativos.append((nome, k, v, modo))  # noqa: E731
            if nome == "uvmofi":  # univo_eet 670: tira o reforco de novico do monge
                por("hit", -2), por("dano", -2)
            for op, p1, p2, tempo, rec in efeitos_spl(self.spl[nome], nivel):
                if op == 177 and p2 == 5 and rec:  # efeito num .eff que so vale para uma classe (as medidas aqui sao puras)
                    e = self.l.ler(rec, "eff")
                    if p1 != classe or len(e) < 0x28:
                        continue
                    op, p1, p2 = struct.unpack_from("<I", e, 0x10)[0], *struct.unpack_from("<ii", e, 0x1C)
                if op == 171:  # uso dado por um AP_ que pergunta quem e
                    dados.append(rec)
                elif op == 321:
                    ativos[:] = [a for a in ativos if a[0] != rec]
                elif op in (146, 148, 326) and rec and prof < 6:
                    if op != 326 or self.vale(p2, p1, classe, numero, nivel):
                        aplicar(rec, prof + 1)
                elif op == 1 and p2 in (0, 1):
                    v = ATAQUES.get(p1, 0) if p1 >= 0 else -ATAQUES.get(-p1, 0)
                    por("apr" if p2 == 0 else "apr_fixo", v, "soma" if p2 == 0 else "fixo")
                elif op == 0:
                    por(*(("ca_base", p1, "menor") if p2 == 16 else ("ca" if p2 == 0 else "ca_parte", p1)))
                elif op in (54, 278, 284, 306):
                    por("hit", p1 if p2 == 0 else 0)
                elif op in (73, 285, 289):
                    por("dano", p1 if op != 73 or p2 == 0 else 0)
                elif op == 18 and p2 in (0, 3):
                    por("vida", p1)
                elif op in (33, 34, 35, 36, 37):
                    por("prot", p1 / 5 if p2 == 0 else 0)
                elif op == 325:
                    por("prot", p1)
                elif op == 166:
                    por("rm", p1, "fixo" if p2 == 1 else "soma")
                elif op in (86, 87, 88, 89):
                    por("fis", p1 / 4, "soma" if p2 == 0 else "maior")
                elif op == 101:
                    por("imune", p2, "imune")

        for hab in (self.tab(clab) if clab else {}).values():  # feiticeiro puro nao tem tabela: a clabso01 e do discipulo de dragao
            for n in range(1, nivel + 1):
                v = hab.get(str(n), "****")
                if v[:3].upper() == "GA_":
                    usos += 1
                elif v[:3].upper() == "AP_":
                    aplicar(v[3:].lower())
        soma, imunes = {}, {v for _, _, v, modo in ativos if modo == "imune"}
        for _, k, v, modo in ativos:
            if modo != "imune":
                soma[k] = {"soma": soma.get(k, 0) + v, "fixo": v, "menor": min(soma.get(k, 10), v), "maior": max(soma.get(k, 0), v)}[modo]
        soma["imunes"] = len(imunes)
        soma["quais"] = frozenset(imunes)
        return soma, usos + len(dados), faltam

    def punho(self, nivel):
        d = self.l.ler(self.tab("monkfist")[str(nivel)]["RESREF"].lower(), "itm")
        p = struct.unpack_from("<I", d, 0x64)[0]
        thac0, lados, dados, dano = struct.unpack_from("<h", d, p + 0x14)[0], d[p + 0x16], d[p + 0x18], struct.unpack_from("<h", d, p + 0x1A)[0]
        return thac0, dados * (lados + 1) / 2 + dano, struct.unpack_from("<I", d, 0x60)[0]

    def medir(self, kit, classe, clab, nivel):
        g = classe in GUERREIROS
        ca_alvo, mais = referencia(nivel)
        soma, usos, faltam = self.poderes(clab, nivel, classe, kit)
        hp = vida(self.tab(self.linha("hpclass", kit, classe)["TABLE"]), nivel) + soma.get("vida", 0)
        thac0 = int(self.tab("thac0")[PURAS[classe]][str(nivel)])
        if classe == 20:
            hit, dano, _enc = self.punho(nivel)
            apr, est = ataques_punho(nivel, int(self.linha("clswpbon", kit, classe)["UNARMED_DIVISOR"])), 0
        else:
            prof = self.tab("weapprof")
            col = kit if kit in prof["LONGSWORD"] else PURAS[classe]
            maximo = max(int(r.get(col, 0)) for n, r in prof.items() if int(r["ID"]) in range(89, 116))
            est = estrelas(maximo, nivel, g)
            esp = self.tab("wspecial")[str(est)]
            hit, dano = mais + int(esp["HIT"]), 4.5 + mais + int(esp["DAMAGE"])
            wa = self.tab("wspatck")[str(est if g else 0)]
            col = "LEVEL1" if nivel == 1 else str(nivel)
            apr = 1 + (ataques_por_estrela(int(wa[col])) if g else 0)
        apr = min(soma.get("apr_fixo", apr) + soma.get("apr", 0), 5)
        hit, dano = hit + soma.get("hit", 0), dano + soma.get("dano", 0)
        real = thac0 - hit
        sv = self.tab(SAVE[classe])
        prot = sum(int(r.get(str(nivel), r[max(r, key=int)])) for r in sv.values()) / len(sv) - soma.get("prot", 0)
        mag, topo = 0, 0
        if classe in MAGIA:
            nome = "mxspldd" if kit == "DRAGON_DISCIPLE" else MAGIA[classe]
            t = self.tab(nome)
            r = t.get(str(nivel)) or (t[max(t, key=int)] if nivel > int(max(t, key=int)) else {})
            extra = 1 if kit == "DRAGON_DISCIPLE" else 0  # o motor soma 1 por circulo a quem tem kit: provado em jogo (provar_classes.py)
            mag = sum(int(x) + extra for x in r.values() if int(x))
            topo = max([int(k) for k, x in r.items() if int(x)] or [0])
        try:
            b = self.tab("backstab")
            costas = int((b.get(kit) or (b["THIEF"] if classe == 4 else {})).get(str(nivel), 1))
        except (KeyError, ValueError):
            costas = 1
        if kit == "SWASHBUCKLER":
            costas = 1
        return {"kit": kit, "classe": PURAS[classe], "nivel": nivel, "vida": hp, "thac0": real, "apr": apr, "dano": round(dano, 1),
                "dpr": round(apr * dano * acerto(real, ca_alvo), 1), "ca": soma.get("ca", 0), "ca_base": soma.get("ca_base"), "prot": round(prot, 1),
                "rm": soma.get("rm", 0), "fis": round(soma.get("fis", 0)), "costas": costas, "magias": mag, "circulo": topo, "usos": usos,
                "imunes": soma["imunes"], "quais": soma["quais"], "estrelas": est, "faltam": sorted(faltam)}


def tabela_md(linhas, nivel):
    s = [f"### Nível {nivel}", "| Classe ou kit | Vida | THAC0 | Ataques | Dano por golpe | Dano por rodada | Armadura | Proteções | Res. magia | Res. física | Costas | Magias (círculo) | Usos de poder |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted((r for r in linhas if r["nivel"] == nivel), key=lambda r: (r["classe"], r["kit"] != r["classe"], r["kit"])):
        ca = f"base {r['ca_base']}" if r["ca_base"] is not None else f"{r['ca']:+d}" if r["ca"] else "-"
        nome = r["kit"] if r["kit"] == r["classe"] else f"{r['classe']}: {r['kit']}"
        s.append(f"| {nome} | {r['vida']} | {r['thac0']} | {r['apr']:g} | {r['dano']:g} | {r['dpr']:g} | {ca} | {r['prot']:g} | {r['rm'] or '-'} | {r['fis'] or '-'} | "
                 f"{'x' + str(r['costas']) if r['costas'] > 1 else '-'} | {str(r['magias']) + ' (' + str(r['circulo']) + ')' if r['magias'] else '-'} | {r['usos'] or '-'} |")
    return "\n".join(s) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    ap.add_argument("--niveis", default="1,8,14,20,30,40")
    ap.add_argument("--classe")
    ap.add_argument("--md")
    a = ap.parse_args(argv)
    m = Medidor(a.jogo)
    niveis = [int(x) for x in a.niveis.split(",")]
    quem = [q for q in m.classes() if not a.classe or a.classe.upper() in (q[0], PURAS[q[1]])]
    linhas = [m.medir(*q, n) for q in quem for n in niveis]
    texto = "\n".join(tabela_md(linhas, n) for n in niveis)
    faltam = sorted({x for r in linhas for x in r["faltam"]})
    if faltam:
        texto += "\nFeitiços citados nas tabelas e ausentes do jogo: " + ", ".join(faltam) + "\n"
    if a.md:
        Path(a.md).write_text(texto, encoding="utf-8")
        print(f"{len(quem)} classes e kits, {len(niveis)} niveis: {a.md}")
    else:
        print(texto)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
