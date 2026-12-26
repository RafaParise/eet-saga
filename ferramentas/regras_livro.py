#!/usr/bin/env python3
"""regras_livro.py - P276: as regras numericas do AD&D 2a edicao, casa por casa, contra as tabelas do JOGO (so le).

Livro: docs/regras-livro.json (livro_tabelas.py). Cada casa diferente precisa de motivo em docs/regras-motivos.json ("regra|onde|livro|jogo|origem", por expressao regular).
origem: "original" = o jogo comprado ja era assim; "mod" = alguem mudou depois. O livro vai ate o nivel 20: acima dele nada se compara aqui.
Uso: python3 ferramentas/regras_livro.py JOGO [--md docs/REGRAS-TABELAS.md] [--tudo]     saida 1 = diferenca sem motivo
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from auditar_progressao import DOISDA, Tab, num  # noqa: E402
from chave_jogo import K  # noqa: E402

DOCS = Path(__file__).resolve().parent.parent / "docs"
GRUPO = {"Warrior": ("FIGHTER", "PALADIN", "RANGER"), "Wizard": ("MAGE",), "Priest": ("CLERIC", "DRUID"), "Rogue": ("THIEF", "BARD")}
ATRIB = {"STR": "Força", "DEX": "Destreza", "CON": "Constituição", "INT": "Inteligência", "WIS": "Sabedoria", "CHA": "Carisma"}
ORDEM = list(ATRIB)
LONGO = {"Strength": "STR", "Dexterity": "DEX", "Constitution": "CON", "Intelligence": "INT", "Wisdom": "WIS", "Charisma": "CHA"}
SALVA = ("DEATH", "WANDS", "POLY", "BREATH", "SPELL")
LADRAO = (("Pick Pockets", "PICK_POCKETS"), ("Open Locks", "OPEN_LOCKS"), ("Find/Remove Traps", "FIND_TRAPS"), ("Move Silently", "MOVE_SILENTLY"), ("Hide in Shadows", "HIDE_IN_SHADOWS"))
NOMES = {"acerto": "Acerto (THAC0) por nível", "salvamentos": "Salvamentos por nível", "experiencia": "Experiência por nível", "vida": "Dado de vida por nível", "magias": "Magias por dia",
         "forca": "Força", "destreza": "Destreza", "constituicao": "Constituição", "inteligencia": "Inteligência", "sabedoria": "Sabedoria: magias a mais do sacerdote",
         "carisma": "Carisma: reação", "raca_limites": "Atributo mínimo e máximo por raça", "raca_ajustes": "Ajuste de atributo por raça", "raca_salvamento": "Salvamento de anão, gnomo e halfling pela Constituição",
         "classe_minimos": "Atributo mínimo por classe", "ataques": "Ataques por rodada do guerreiro", "patrulheiro": "Furtividade do patrulheiro", "ladrao_raca": "Perícias de ladrão: base e raça",
         "ladrao_destreza": "Perícias de ladrão: Destreza", "costas": "Ataque pelas costas",
         "armas": "Armas: dano, velocidade e peso", "armaduras": "Armaduras: classe e peso", "pericias": "Perícias com arma por nível", "especialista": "Ataques do guerreiro especialista",
         "armadura_tipo": "Armadura contra corte, perfuração e impacto", "tiro": "Tiros por rodada",
         "ouro": "Ouro inicial por classe", "troca_de_classe": "Atributo para trocar de classe"}
# item comum do jogo -> linha do livro. Katana, wakizashi, ninja-to e maca de duas maos nao estao na Table 44: a fonte delas sao outros livros
ARMAS = {"AX1H01": "Battle axe", "AX1H04": "Hand or throwing axe", "BLUN01": "Club", "BLUN02": "Footman's flail", "BLUN04": "Footman's mace", "BLUN06": "Morning star", "DAGG01": "Dagger or dirk",
         "DAGG05": "Dagger or dirk", "DART01": "Dart", "HALB01": "Halberd", "HAMM01": "Warhammer", "SPER01": "Spear", "SPER04": "Javelin", "STAF01": "Quarterstaff", "SW1H01": "Two-handed",
         "SW1H04": "Long sword", "SW1H07": "Short sword", "SW1H20": "Scimitar", "SW2H01": "Two-hand. sword", "BOW01": "Composite long bow", "BOW03": "Long bow", "BOW05": "Short bow",
         "XBOW01": "Heavy crossbow", "XBOW04": "Light crossbow", "SLNG01": "Sling", "AROW01": "Flight arrow", "BOLT01": "Light quarrel", "BULL01": "Sling bullet"}
TIRO = {"BOW01": "Comp. long bow, flight arrow", "BOW03": "Longbow, flight arrow", "BOW05": "Short bow", "XBOW01": "Heavy crossbow", "XBOW04": "Light crossbow", "DART01": "Dart", "DAGG05": "Dagger",
        "SLNG01": "Sling bullet", "AX1H04": "Hand axe", "SPER04": "Javelin"}
LANCADORES = {"BOW01", "BOW03", "BOW05", "XBOW01", "XBOW04", "SLNG01"}
ARMADURAS = {"LEAT01": ("leather", "Leather"), "LEAT04": ("studded leather", "Studded leather"), "LEAT10": ("hide", "Hide"), "CHAN01": ("chain mail", "Chain mail"),
             "CHAN04": ("splint mail", "Splint mail"), "PLAT01": ("plate mail", "Plate mail"), "PLAT04": ("full plate", "Full plate")}
ESCUDOS = {"SHLD01": "Small", "SHLD03": "Medium", "SHLD05": "Body", "SHLD08": "Buckler"}


def n(x):
    m = re.search(r"[+-]?\d+", str(x).replace(",", ""))
    return int(m.group()) if m else 0


def casas(d):
    """[(regra, onde, valor do livro, tabela do jogo, linha, coluna)]"""
    out = []

    def p(regra, onde, valor, tabela, linha, coluna):
        out.append((regra, onde, valor, tabela, str(linha), str(coluna)))

    def dados(k):
        return d[k]["dados"]

    for g, v in dados("acerto").items():
        for c in GRUPO.get(g, ()):
            for i, x in enumerate(v, 1):
                p("acerto", f"{c} nível {i}", x, "THAC0", c, i)
    for g, t in (("Warriors", "SAVEWAR"), ("Wizards", "SAVEWIZ"), ("Priests", "SAVEPRS"), ("Rogues", "SAVEROG")):
        for nv, v in dados("salvamentos")[g].items():
            for s, x in zip(SALVA, v):
                if int(nv) <= 20:
                    p("salvamentos", f"{t[4:]} {s} nível {nv}", x, t, s, nv)
    for g, cl in (("Fighter", ("FIGHTER",)), ("Paladin", ("PALADIN", "RANGER")), ("Mage", ("MAGE",)), ("Cleric", ("CLERIC",)), ("Druid", ("DRUID",)), ("Thief", ("THIEF", "BARD"))):
        for c in cl:
            for nv, x in dados("experiencia")[g].items():
                p("experiencia", f"{c} nível {nv}", x, "XPLEVEL", c, nv)
    for g, t in (("Fighter", "HPWAR"), ("Mage", "HPWIZ"), ("Cleric", "HPPRS"), ("Thief", "HPROG")):
        v, antes = dados("vida")[g], [0]
        for nv, x in v["por_nivel"].items():
            rola = x[0] - antes[0]
            fixo = (x[1] if len(x) > 1 else 0) - (antes[1] if len(antes) > 1 else 0)
            if rola:
                p("vida", f"{t[2:]} nível {nv} dado", v["dado"], t, nv, "SIDES")
            p("vida", f"{t[2:]} nível {nv} dados", rola, t, nv, "ROLLS")
            p("vida", f"{t[2:]} nível {nv} fixo", fixo, t, nv, "MODIFIER")
            antes = x
    for g, ts in (("Wizard", ("MXSPLWIZ",)), ("Priest", ("MXSPLPRS", "MXSPLDRU")), ("Bard", ("MXSPLBRD",)), ("Paladin", ("MXSPLPAL",)), ("Ranger", ("MXSPLRAN",))):
        for t in ts:
            for nv, v in dados("magias")[g].items():
                for c, x in enumerate(v, 1):
                    p("magias", f"{t[5:]} nível {nv} círculo {c}", x, t, nv, c)
    f18 = None
    for k, v in dados("forca").items():
        if "/" in k:
            lo, hi = (100, 100) if k.endswith("/00") else map(int, k.split("/")[1].split("-"))
            for i in range(lo, hi + 1):
                for col, j in (("TO_HIT", 0), ("DAMAGE", 1), ("BEND_BARS_LIFT_GATES", 5), ("WEIGHT_ALLOWANCE", 2)):
                    p("forca", f"18/{i:02d} {col}", n(v[j]) - n(f18[j]), "STRMODEX", i, col)
            continue
        if k == "18":
            f18 = v
        a = [int(x) for x in k.split("-")]
        for i in range(a[0], a[-1] + 1):
            for col, j in (("TO_HIT", 0), ("DAMAGE", 1), ("BEND_BARS_LIFT_GATES", 5), ("WEIGHT_ALLOWANCE", 2)):
                p("forca", f"{i} {col}", n(v[j]), "STRMOD", i, col)
    for k, v in dados("destreza").items():
        a = [int(x) for x in k.split("-")]
        for i in range(a[0], a[-1] + 1):
            for col, x in zip(("REACTION", "MISSILE", "AC"), v):
                p("destreza", f"{i} {col}", n(x), "DEXMOD", i, col)
    for k, v in dados("constituicao").items():
        g = re.search(r"\(\+(\d+)\)", v[0])
        p("constituicao", f"{k} OTHER", n(v[0]), "HPCONBON", k, "OTHER")
        p("constituicao", f"{k} WARRIOR", int(g.group(1)) if g else n(v[0]), "HPCONBON", k, "WARRIOR")
    for k, v in dados("inteligencia").items():
        if int(k) >= 9:
            for col, x in zip(("MAX_SPELL_LEVEL", "LEARN_SPELL", "MAX_SPELLS_PER_LEVEL"), v[1:4]):
                p("inteligencia", f"{k} {col}", 999 if x == "All" else n(x), "INTMOD", k, col)
    soma = collections.Counter()
    for k, v in dados("sabedoria").items():
        if int(k) >= 13:
            soma.update(int(x) for x in re.findall(r"\d+", v[1]))
            for c in range(1, 8):
                p("sabedoria", f"{k} círculo {c}", soma[c], "MXSPLWIS", k, c)
    for k, v in dados("carisma").items():
        p("carisma", k, n(v[2]), "RMODCHR", 1, k)
    for r, v in dados("raca_limites").items():
        raca = r.upper().replace("-", "_")
        for a in ORDEM:
            lo, hi = v[a] or (3, 18)
            col = "CHR" if a == "CHA" else a
            p("raca_limites", f"{raca} {a} mínimo", lo, "ABRACERQ", raca, f"MIN_{col}")
            p("raca_limites", f"{raca} {a} máximo", hi, "ABRACERQ", raca, f"MAX_{col}")
    for raca in ("HUMAN", "HALF_ELF", "DWARF", "ELF", "GNOME", "HALFLING"):
        v = {LONGO[a]: x for a, x in dados("raca_ajustes").get(raca.capitalize(), {}).items()}
        for a in ORDEM:
            p("raca_ajustes", f"{raca} {a}", v.get(a, 0), "ABRACEAD", raca, "MOD_CHR" if a == "CHA" else f"MOD_{a}")
    for k, x in dados("raca_salvamento").items():
        for t, linhas in (("SAVECNDH", ("DEATH", "WANDS", "SPELL")), ("SAVECNG", ("WANDS", "SPELL"))):
            for s in linhas:
                p("raca_salvamento", f"{'anão e halfling' if t == 'SAVECNDH' else 'gnomo'} {s} Con {k}", x, t, s, k)
    for c, v in dados("classe_minimos").items():
        if c != "Specialist":
            for a, x in zip(ORDEM, v):
                p("classe_minimos", f"{c.upper()} {a}", x, "ABCLASRQ", c.upper(), "MIN_CHR" if a == "CHA" else f"MIN_{a}")
    for nv, x in dados("ataques").items():
        p("ataques", f"nível {nv}", {"1": 0, "3/2": -1, "2": 1}[x], "WSPATCK", 1, "LEVEL1" if nv == "1" else nv)
    for nv, v in dados("patrulheiro").items():
        p("patrulheiro", f"nível {nv}", v[1], "SKILLRNG", nv, "MOVE_SILENTLY")
    base = dados("ladrao_base")
    for raca, v in {"Human": {}, **dados("ladrao_raca")}.items():
        for ing, col in LADRAO:
            p("ladrao_raca", f"{raca.upper().replace('-', '_')} {col}", base[ing] + v.get(ing, 0), "SKILLRAC", raca.upper().replace("-", "_"), col)
    for k, v in dados("ladrao_destreza").items():
        for (_, col), x in zip(LADRAO, v):
            p("ladrao_destreza", f"{k} {col}", x, "SKILLDEX", k, col)
    for nv, x in dados("costas").items():
        p("costas", f"nível {nv}", x, "BACKSTAB", "THIEF", nv)
    for i, nome in ARMAS.items():
        a = dados("armas")[nome]
        for c, x in (("peso", a["peso"]), ("velocidade", a["velocidade"])):
            if x is not None and not (i in ("DAGG05",) and c == "peso"):
                p("armas", f"{i} {nome} {c}", x, f"ITM:{i}", 0, c)
        for c, x in zip(("dados", "lados", "bônus"), a["dano"] or ([None, None, 0] if i in LANCADORES else [])):
            if x is not None:
                p("armas", f"{i} {nome} {c}", x, f"ITM:{i}", 0, c)
    for i, (ca, peso) in ARMADURAS.items():
        p("armaduras", f"{i} {ca} classe", dados("armadura_classe")[ca], f"ITM:{i}", 0, "classe")
        p("armaduras", f"{i} {ca} peso", dados("armadura_peso")[peso], f"ITM:{i}", 0, "peso")
        for col, x in zip(("corte", "perfuração", "impacto"), dados("armadura_tipo").get(ca, ())):  # a de pele nao esta na tabela 52
            p("armadura_tipo", f"{i} {ca} {col}", x, f"ITM:{i}", 0, col)
    for i, nome in TIRO.items():
        p("tiro", f"{i} {nome}", dados("tiro")[nome], f"ITM:{i}", 0, "tiros")
    for i, nome in ESCUDOS.items():
        p("armaduras", f"{i} escudo {nome} classe", 1, f"ITM:{i}", 0, "escudo")
        p("armaduras", f"{i} escudo {nome} peso", dados("armadura_peso")[nome], f"ITM:{i}", 0, "peso")
    for g, cl in (("Fighter", ("FIGHTER", "PALADIN", "RANGER")), ("Thief", ("THIEF", "BARD")), ("Cleric", ("CLERIC", "DRUID")), ("Wizard", ("MAGE",))):
        ini, cada, _ = dados("pericias")[g]
        for c in cl:
            p("pericias", f"{c} no nível 1", ini, "PROFS", c, "FIRST_LEVEL")
            p("pericias", f"{c} uma a cada", cada, "PROFS", c, "RATE")
    for nv, x in dados("especialista").items():
        p("especialista", f"nível {nv}", {"3/2": -1, "2": 1, "5/2": -2}[x], "WSPATCK", 2, "LEVEL1" if nv == "1" else nv)
    for g, cl in (("Cleric", ("CLERIC", "DRUID")), ("Rogue", ("THIEF", "BARD")), ("Warrior", ("FIGHTER", "PALADIN", "RANGER")), ("Wizard", ("MAGE",))):
        for c in cl:
            for x, col in zip(dados("ouro")[g], ("ROLLS", "SIDES", "MODIFIER", "MULTIPLIER")):
                p("ouro", f"{c} {col}", x, "STRTGOLD", c, col)
    for q, t in (("velha", "ABDCSCRQ"), ("nova", "ABDCDSRQ")):
        for c, a in (("FIGHTER", "STR"), ("MAGE", "INT"), ("CLERIC", "WIS"), ("THIEF", "DEX"), ("DRUID", "WIS"), ("DRUID", "CHR"), ("RANGER", "STR"), ("RANGER", "DEX"), ("RANGER", "WIS")):
            p("troca_de_classe", f"classe {q} {c} {a}", dados("troca_de_classe")[q], t, c, f"MIN_{a}")
    return out


def item(b):
    """campos do ITM que o livro da: da 1a habilidade (dano, velocidade) e do efeito 0 (classe de armadura)"""
    oa, na = struct.unpack_from("<IH", b, 0x64)
    d = {"peso": struct.unpack_from("<I", b, 0x4C)[0], "corte": 0, "perfuração": 0, "impacto": 0, "tiros": 1}
    if na:
        d.update({"velocidade": struct.unpack_from("<H", b, oa + 0x12)[0], "lados": b[oa + 0x16], "dados": b[oa + 0x18], "bônus": struct.unpack_from("<h", b, oa + 0x1A)[0]})
    oe = struct.unpack_from("<I", b, 0x6A)[0]
    for i in range((len(b) - oe) // 48):
        op, _, valor, tipo = struct.unpack_from("<HHii", b, oe + 48 * i)
        if op == 1 and tipo == 1:
            d["tiros"] = valor
        if op == 0 and tipo in (1, 4, 8):
            d[{1: "impacto", 4: "perfuração", 8: "corte"}[tipo]] = valor
        elif op == 0:
            d.setdefault("classe" if tipo == 16 else "escudo" if tipo == 0 else "outra", valor)
    return d


def comparar(lista, le):
    """[(regra, onde, livro, jogo, origem)] das casas diferentes; le(tabela, linha, coluna, original) -> numero, ou None se nao ha a casa"""
    out = []
    for regra, onde, valor, tab, lin, col in lista:
        jogo = le(tab, lin, col, False)
        if jogo != valor:
            out.append((regra, onde, valor, jogo, "original" if jogo == le(tab, lin, col, True) else "mod"))
    return out


def sem_motivo(difs, motivos):
    usados, soltas = set(), []
    for x in difs:
        s = "|".join(map(str, x))
        m = next((k for k in motivos if re.search(k, s)), None)
        usados.add(m) if m else soltas.append(x)
    return soltas, [k for k in motivos if k not in usados]


class Leitor:
    def __init__(self, jogo):
        self.k, self.memo = K(jogo), {}

    def __call__(self, tab, lin, col, original):
        ch = (tab, original)
        if tab.startswith("ITM:"):
            if ch not in self.memo:
                try:
                    self.memo[ch] = item((self.k.ler if original else self.k.pega)(tab[4:], 0x3ED))
                except (KeyError, StopIteration, TypeError):
                    self.memo[ch] = {}
            return self.memo[ch].get(col)
        if ch not in self.memo:
            try:
                self.memo[ch] = Tab((self.k.ler if original else self.k.pega)(tab, DOISDA).decode("latin1"))
            except (KeyError, StopIteration, AttributeError):
                self.memo[ch] = None
        t = self.memo[ch]
        if t is None or col not in t.col:
            return None
        return num(t.v(lin, col))


def markdown(d, lista, difs, motivos):
    out = ["# As tabelas do Player's Handbook contra o jogo (P276)", "", "Gerado por `python3 ferramentas/regras_livro.py JOGO --md ARQ`; não editar à mão. Base: AD&D 2ª edição, escolha do Rafael (26/12/2026).",
           "Números lidos na transcrição pública do livro (endereço em cada regra); a página impressa está por conferir.", "", "| Regra | Tabela do livro | Casas | Iguais | Diferentes |", "|---|---|---|---|---|"]
    por = collections.defaultdict(list)
    for x in difs:
        por[x[0]].append(x)
    total = collections.Counter(x[0] for x in lista)
    fonte = {"armaduras": "armadura_classe"}
    for r in NOMES:
        q = d[fonte.get(r, r)]
        out.append(f"| {NOMES[r]} | [{q['tabela']}]({q['url']}) | {total[r]} | {total[r] - len(por[r])} | {len(por[r])} |")
    out += ["", "## Diferenças, e o motivo de cada uma", ""]
    for r in NOMES:
        if not por[r]:
            continue
        out += [f"### {NOMES[r]}", ""]
        grupos = collections.defaultdict(list)
        for x in por[r]:
            grupos[next((motivos[k] for k in motivos if re.search(k, "|".join(map(str, x)))), "SEM MOTIVO")].append(x)
        for m, xs in grupos.items():
            ex = "; ".join(f"{o}: livro {a}, jogo {b}" for _, o, a, b, _ in xs[:4])
            out.append(f"- **{len(xs)} casa(s)**, {', '.join(sorted({'já no jogo original' if x[4] == 'original' else 'mudou por mod' for x in xs}))}: {m} (ex.: {ex})")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def principal(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--md", type=Path)
    a.add_argument("--tudo", action="store_true", help="lista toda casa diferente, com motivo ou sem")
    o = a.parse_args(argv)
    d = json.loads((DOCS / "regras-livro.json").read_text())
    arq = DOCS / "regras-motivos.json"
    motivos = {k: v for k, v in json.loads(arq.read_text()).items() if not k.startswith("_")} if arq.exists() else {}
    lista = casas(d)
    difs = comparar(lista, Leitor(o.jogo))
    soltas, velhos = sem_motivo(difs, motivos)
    por = collections.defaultdict(list)
    for x in difs if o.tudo else soltas:
        por[x[0], x[4]].append(x)
    for (r, orig), xs in por.items():
        print(f"{r} [{orig}] {len(xs)}: " + "; ".join(f"{w} {l}>{j}" for _, w, l, j, _ in xs[:14]))
    for k in velhos:
        print("motivo que nao serve mais:", k)
    if o.md:
        o.md.write_text(markdown(d, lista, difs, motivos))
    print(f"{len(lista)} casas do livro, {len(lista) - len(difs)} iguais, {len(difs)} diferentes, {len(soltas)} sem motivo")
    return 1 if soltas or velhos else 0


if __name__ == "__main__":
    sys.exit(principal())
