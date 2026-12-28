#!/usr/bin/env python3
"""tamanho_dos_monstros.py - P308 (dado contra grandes): o tamanho de cada raca e classe de criatura da saga, pela linha SIZE da ficha do Monstrous Manual.

Le as criaturas da copia (so le), busca as fichas em completecompendium.com (guardadas em ~/.cache/tamanho-monstros) e escreve o .md e o .json.
Uso: python3 tamanho_dos_monstros.py COPIA PASTA_DE_SAIDA     (~1 min)   Saida 0 = escrito; 2 = faltou ficha ou coluna
Sem ficha que diga o tamanho: "sem fonte" (nunca palpite). T, S e M levam o dado comum; L, H e G, o dado contra grandes.
"""
import argparse
import collections
import html
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
SITE, GUARDA = "https://www.completecompendium.com/appendix/", Path.home() / ".cache/tamanho-monstros"
SEM = "sem fonte"
# raca: (ficha de quem nao tem classe propria, {classe: ficha}, nota). ficha = "pagina" ou "pagina:coluna"; varias, separadas por "+", quando a classe junta bichos diferentes
MAPA = {
    1: ("human", {}, "o livro mede os outros pelo humano (M = do tamanho de um homem); a ficha do humano não tem a linha"),
    2: ("elf", {}, "os drow têm ficha própria, também M"), 3: ("elfhalf", {}, ""),
    4: ("dwarf:Hill", {}, "anão da colina S a M, da montanha M; os duergar desta raça são S"), 5: ("halfling:Hairfoot", {}, ""), 6: ("gnome:Gnome (Rock)", {}, ""),
    7: ("orc:Orc", {}, "a ficha do orc trata do meio-orc, sem coluna própria"),
    101: ("ankheg", {226: "remorhaz"}, ""), 102: ("", {102: "basilisk:Lesser", 103: "basilisk:Greater"}, ""),
    103: ("", {104: "bear:Black", 105: "bear:Brown", 106: "bear:Cave", 107: "bear:Polar"}, ""), 104: ("carrcraw", {226: "remorhaz"}, ""),
    105: ("", {109: "dog:Wild Dog", 110: "dog:War Dog", 144: "hellhoun"}, "a classe 144 aqui é o cão infernal"), 106: ("doppelga", {112: "doppgrea"}, "o maior varia com a forma que toma"),
    107: ("ettercap", {}, ""), 108: ("ghoul:Ghoul", {117: "mummy", 118: "ghoul:Ghast", 223: "wight", 198: "zombie:Common"}, ""), 109: ("gibberli", {}, ""),
    110: ("gnoll:Gnoll", {120: "gnoll:Gnoll+gnoll:Flind"}, "o flind (M) usa a mesma classe do gnoll (L): só o nome ou o arquivo separa"), 111: ("hobgobli", {}, ""),
    112: ("kobold:Kobold", {123: "tasloi", 124: "xvart"}, ""), 113: ("ogre:Ogre", {126: "ogre:Ogre Mage", 127: "ogrehalf:Half-Ogre", 128: "ogrehalf:Ogrillon"}, ""),
    115: ("skeleton:Skeleton", {135: "skelwarr", 136: "baneguar", 183: ""}, ""),
    116: ("", {137: "spider:Giant", 138: "spider:Huge", 139: "spider:Phase", 140: "spider:Sword", 141: "wraispid", 7: "elfdrow:Drider", 8: "elfdrow:Drider"}, ""),
    117: ("", {143: "wolf:Wolf", 144: "wolf:Worg", 145: "wolf:Dire", 146: "wolf:Winter", 147: "wolfvamp", 148: "wolfdrea", 157: "lycawewo", 158: "wolfwere"}, ""),
    118: ("", {149: "wyvern+drnefadr+drnepsdr"}, "dragão-fada e pseudodragão (T) usam a classe do wyvern (G): só o nome ou o arquivo separa"),
    119: ("", {150: "ooslje00:Olive Slime", 151: "ooslje00:Mustard Jelly", 152: "ooslje01:Ochre Jelly", 153: "ooslje01:Gray Ooze", 154: "ooslje01:Green Slime"}, ""),
    120: ("nymph", {131: "dryad", 132: "elekwate:Nereid", 1: "sirine"}, ""),
    121: ("", {160: "tanatgla+tanatbal+tanagnab+imp:Quasit", 179: "baatcorn+baatabis:Red+baatabis:Black+baatlemu+baaterin", 4: "tanaleca:Major"}, "as classes 160 e 179 juntam demônios de todo tamanho"),
    122: ("lycawewo", {158: "wolfwere", 149: ""}, ""), 123: ("beholde1:Beholder", {1: "beholde2:Hive Mother", 161: "beholde1:Beholder+beholde1:Gauth+beholde2:Director+behoelor"}, "gauth (L) e diretor (H) usam a classe do observador (M)"),
    124: ("mindflay", {221: "neotheli", 255: "ulithari"}, ""), 125: ("vampire0", {}, ""), 126: ("vamypre", {}, ""), 127: ("otyugh:Otyugh", {}, "o neo-otyugh é L"), 128: ("rakshasa:Rakshasa", {}, ""),
    129: ("troll:Troll", {222: "troll:Spectral", 230: "trollice"}, ""), 130: ("umbehulk:Umber Hulk", {}, ""), 131: ("sahuagin", {}, "M, com alguns L (o livro não diz quais)"),
    132: ("shadow", {145: ""}, ""), 133: ("spectre", {180: "", 255: "wraith+invistal"}, ""), 134: ("wraith", {171: "banshee", 174: "mistvamp", 210: ""}, ""),
    135: ("kuotoa", {}, "M; os de nível alto são L"), 136: ("mistvamp", {}, "a raça junta luzes, morcegos e formas gasosas"),
    137: ("", {4: "catsmall:Domestic", 175: "blacpant+catgreat:Jaguar+catgreat:Leopard+catsmall:Domestic", 200: "catgreat:Leopard+catgreat:Mountain Lion+catgreat:Jaguar"}, ""),
    138: ("dwarduer:Duergar", {}, ""), 139: ("mephit5:Dust", {}, "as 16 fichas de mephit são M"), 140: ("mimic:Killer", {}, ""), 141: ("imp:Imp", {255: ""}, ""),
    142: ("gianfire", {180: "gianfros+giancycl:Cyclops+gianhill+yeti+gianverb"}, "todos L ou H"), 143: ("orc:Orc", {125: ""}, "o orog e o neo-orog também são M"),
    144: ("", {182: "golem1:Iron", 183: "golem2:Flesh", 184: "golem1:Stone", 185: "golem2:Clay", 136: "golem3:Bone"}, "golens de gelo e adamantita, monges e estátuas animadas não têm ficha"),
    145: ("", {186: "element1:Air", 187: "element2:Fire", 188: "element1:Earth", 219: "element2:Water", 177: "mephit7:Magma"}, "os elementais menores são S a M; usam a mesma classe dos outros"),
    146: ("", {190: "dragcred", 191: "dragshad", 192: "dragmsil", 220: "dragcgre"}, "todo dragão adulto do livro é H ou G"),
    147: ("genie:Djinni", {194: "genie:Dao", 195: "genie:Efreeti", 193: "genie:Djinni", 196: "geninodj", 197: "geninoef"}, ""), 148: ("zombie:Common", {}, "o zumbi monstro é L"),
    150: ("lich:Lich", {}, ""), 151: ("", {199: "rat:Common"}, "o coelho não tem tamanho na ficha"), 152: ("githyank", {}, ""), 153: ("tiefling", {}, "o rilmani aurumach é L"),
    154: ("yuanti", {255: "yuanhist"}, "M ou L: o livro separa pelo corpo (puro-sangue, mestiço, abominação), que a classe não mostra"), 155: ("lich:Demilich", {}, ""),
    156: ("", {3: "aasisola+aasideva:Astral"}, "o solar é L e os devas, M"), 157: ("aasideva:Astral", {}, ""), 158: ("aasiplan", {}, ""), 159: ("aasiplan", {}, ""),
    160: ("", {228: "beetlegi:Rhinoceros", 101: "beetlegi:Boring+beetlegi:Bombardier+beetlegi:Fire", 200: "beetlegi:Boring+beetlegi:Bombardier+beetlegi:Fire", 255: "beetlegi:Boring+beetlegi:Bombardier"},
          "broca e rinoceronte L; bombardeiro e de fogo S: só o nome ou o arquivo separa"),
    161: ("goblin", {}, ""), 162: ("lizarman:Lizard Man", {}, "o rei é L"), 163: ("gnome:Svirfneblin", {}, ""), 164: ("myconid", {}, "2 pés por dado de vida: L a partir de 4 dados"), 165: ("bugbear", {}, ""),
    166: ("", {1: "feyr:Great Feyr", 255: "feyr:Feyr+feyr:Great Feyr"}, ""), 167: ("hookhorr", {}, ""), 168: ("fungus:Shrieker", {}, ""),
    169: ("elekfire:Salamander", {216: "frossala:Frost Salamander", 225: "frossala:Frost Salamander", 219: "frossala:Frost Salamander"}, ""), 171: ("minotaur", {}, ""), 172: ("elfdrow:Drider", {}, ""), 174: ("harpy", {}, ""),
    175: ("specmini", {104: "", 107: "", 143: ""}, ""), 176: ("shammoun", {}, ""), 177: ("chimera:Chimera", {}, ""), 179: ("yeti", {}, ""), 181: ("willowis", {}, ""),
    182: ("", {255: "mammherd:Cattle+horse:Riding+bat:Common", 199: "boar:Wild+mammherd:Cattle+rat:Common"}, ""), 183: ("", {255: "snake:Poison (Giant)+snake:Boalisk+snake:Poison (Normal)"}, ""), 184: ("treaevil", {}, ""),
    185: ("aasimar", {}, ""), 186: ("dragcwhi", {}, ""), 189: ("gnome:Svirfneblin", {}, ""), 193: ("human", {}, ""), 194: ("human", {}, ""), 195: ("genie:Efreeti", {}, ""), 196: ("elfdrow:Drow", {}, ""),
    197: ("dwarduer:Duergar", {}, "o derro também é S"), 199: ("gianetti", {}, ""),
}


def ficha(pagina):
    """[(coluna, texto do tamanho)] da pagina, da cache ou do site"""
    p = GUARDA / f"{pagina}.html"
    if not p.exists():
        GUARDA.mkdir(parents=True, exist_ok=True)
        r = subprocess.run(["curl", "-sfL", "-m", "20", "--retry", "2", "-A", "Mozilla/5.0", f"{SITE}{pagina}/"], capture_output=True)
        if r.returncode:
            raise LookupError(f"{pagina}: a ficha não veio (curl {r.returncode})")
        p.write_bytes(r.stdout)
    out = []
    for tab in re.findall(r"<table.*?</table>", p.read_text(encoding="utf-8"), re.S):
        ls = [[" ".join(html.unescape(re.sub(r"<[^>]*>", " ", c)).split()) for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", x, re.S)] for x in re.findall(r"<tr.*?</tr>", tab, re.S)]
        for i, x in enumerate(ls):
            if x and x[0].lower().startswith("size"):
                cab = next((y[1:] for y in ls[:i] if y and not y[0].strip() and any(y[1:])), [])
                out += [(cab[k] if k < len(cab) else "", v) for k, v in enumerate(x[1:])]
    return out


def letras(texto):
    """"L-H (10-20' long)" -> "L-H"; "Large (9'+)" -> "L"; "S to M" -> "S-M" """
    t = re.sub(r"\([^)]*\)?", "", texto).replace("Small", "S").replace("Large", "L").replace("Medium", "M")
    ls = re.findall(r"\b[TSMLHG]\b", t)
    return "-".join(dict.fromkeys(ls)) or SEM


def grande(t):
    """sim | não | depende: leva o dado contra grandes?"""
    ls = set(re.findall(r"[TSMLHG]", t)) if t != SEM else set()
    return "sem fonte" if not ls else "sim" if ls <= set("LHG") else "não" if ls <= set("TSM") else "depende"


def tamanho(refs):
    """(tamanho, fonte) de "pagina:coluna+pagina"; varias fichas com tamanhos diferentes viram "M, L" """
    if not refs:
        return SEM, ""
    ts, fontes = [], []
    for r in refs.split("+"):
        pag, _, col = r.partition(":")
        if pag == "human":
            ts.append("M")
            fontes.append(SITE.replace("appendix/", "about/the-monsters/") + " (M = man-sized, 4+' to 7')")
            continue
        achou = [v for c, v in ficha(pag) if not col or c == col]
        if not achou:
            raise LookupError(f"{r}: coluna não achada em {[c for c, _ in ficha(pag)]}")
        ts.append(letras(achou[0]))
        fontes.append(f"{SITE}{pag}/ ({col + ': ' if col else ''}{achou[0]})")
    return ", ".join(dict.fromkeys(ts)), "; ".join(fontes)


def contar(copia):
    """({id: raca}, {id: classe}, {raca: Counter(classe)}) lidos na copia"""
    import origem_override
    from lojas_itens import Leitor
    origem_override.TIPOS.setdefault("ids", 0x3F0)
    lt = Leitor(copia)

    def ids(n):
        d = {}
        for x in lt.ler(n, "ids").decode("latin1").splitlines():
            if m := re.match(r"\s*(0x[0-9a-fA-F]+|\d+)\s+(\S+)", x):
                d.setdefault(int(m[1], 0), m[2])
        return d
    nc = collections.defaultdict(collections.Counter)
    for n in lt.nomes("cre"):
        b = lt.ler(n, "cre")
        if b[:4] == b"CRE ":
            nc[b[0x272]][b[0x273]] += 1
    return ids("race"), ids("class"), nc


def tabela(racas, classes, nc):
    """{"raca": {...}, "classe": {...}} no formato que a EET pediu"""
    out = {"raca": {}, "classe": {}}
    for r, cs in sorted(nc.items()):
        nome = racas.get(r, f"RACA_{r}")
        nome = f"{nome}#{r}" if nome in out["raca"] else nome
        geral, proprias, nota = MAPA.get(r, ("", {}, ""))
        t0, f0 = tamanho(geral)
        vistos = {}
        for c in cs:
            vistos[c] = tamanho(proprias[c]) if c in proprias else (t0, f0)
            if c in proprias:
                out["classe"][f"{nome}/{classes.get(c, c)}"] = {"id": c, "raca": r, "criaturas": cs[c], "tamanho": vistos[c][0], "grande": grande(vistos[c][0]), "fonte": vistos[c][1]}
        com = {t for t, _ in vistos.values() if t != SEM}
        t = SEM if not com else com.pop() if len(com) == 1 else "misturada"
        g = {grande(x) for x, _ in vistos.values() if x != SEM}
        out["raca"][nome] = {"id": r, "criaturas": sum(cs.values()), "tamanho": t, "grande": "sem fonte" if not g else g.pop() if len(g) == 1 else "depende da classe",
                             "sem_fonte": sum(n for c, n in cs.items() if vistos[c][0] == SEM), "fonte": f0 or ("ver as classes" if com or t != SEM else ""), "nota": nota}
    return out


def texto(t):
    n = sum(x["criaturas"] for x in t["raca"].values())
    s = sum(x["sem_fonte"] for x in t["raca"].values())
    md = ["# Tamanho dos monstros pelo livro (P308)", "",
          f"Feito por `tamanho_dos_monstros.py` (univo-core); não editar à mão. {n} criaturas da cópia de prova, {len(t['raca'])} raças; {s} criaturas ficam sem fonte.",
          "Tamanho: a linha SIZE da ficha (Monstrous Manual e suplementos, AD&D 2ª edição), no endereço de cada linha. T, S e M levam o dado comum; L, H e G, o dado contra grandes.",
          "`misturada`: a raça junta tamanhos; a segunda tabela diz o que a classe separa. `depende`: nem a classe separa.", "",
          "| Raça | Id | Criaturas | Tamanho | Grande? | Sem fonte | Fonte | Nota |", "|---|---|---|---|---|---|---|---|"]
    md += [f"| {k} | {x['id']} | {x['criaturas']} | {x['tamanho']} | {x['grande']} | {x['sem_fonte'] or ''} | {x['fonte']} | {x['nota']} |" for k, x in t["raca"].items()]
    md += ["", "## Classes com ficha própria", "", "| Raça/classe | Id | Criaturas | Tamanho | Grande? | Fonte |", "|---|---|---|---|---|---|"]
    md += [f"| {k} | {x['id']} | {x['criaturas']} | {x['tamanho']} | {x['grande']} | {x['fonte']} |" for k, x in t["classe"].items()]
    return "\n".join(md) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("copia", type=Path)
    ap.add_argument("saida", type=Path)
    a = ap.parse_args(argv)
    try:
        t = tabela(*contar(a.copia))
    except LookupError as e:
        print("FALTA:", e)
        return 2
    (a.saida / "TAMANHO-DOS-MONSTROS.md").write_text(texto(t), encoding="utf-8")
    (a.saida / "tamanho-dos-monstros.json").write_text(json.dumps(t, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    c = collections.Counter()
    for x in t["raca"].values():
        c[x["grande"]] += x["criaturas"]
    print(dict(c), "sem fonte:", sum(x["sem_fonte"] for x in t["raca"].values()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
