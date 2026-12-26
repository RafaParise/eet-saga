#!/usr/bin/env python3
"""livro_tabelas.py - P276: tira os numeros das tabelas do Player's Handbook (AD&D 2a edicao) da transcricao publica e grava docs/regras-livro.json.

Le os .txt (wikitexto) de uma pasta; com --baixar busca as paginas antes, num pedido so. So numeros vao para o projeto, nunca o texto do livro.
Uso: python3 ferramentas/livro_tabelas.py [--baixar] [--pasta ~/.cache/eet-regras/phb] [--saida docs/regras-livro.json]
"""
import argparse
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://adnd2e.fandom.com/"
PAGINAS = ["Warrior Tables (PHB)", "Wizard Tables (PHB)", "Priest Tables (PHB)", "Rogue Tables (PHB)", "Character Race Tables (PHB)", "Strength (PHB)", "Dexterity (PHB)",
           "Constitution (PHB)", "Intelligence (PHB)", "Wisdom (PHB)", "Charisma (PHB)", "Calculating THAC0 (PHB)", "The Saving Throw (PHB)", "Turning Undead (PHB)", "Weapon List (PHB)",
           "Armor (PHB)", "Armor List (PHB)", "Proficiencies (PHB)", "Weapon Specialization (PHB)",
           "Starting Money (PHB)", "Combat Tables (PHB)", "Weapon Types vs. Armor Modifiers (PHB)", "Multi-Class and Dual-Class Characters (PHB)"]
RAIZ = Path(__file__).resolve().parent.parent


def arquivo(titulo):
    return re.sub(r"[^A-Za-z0-9]+", "_", titulo) + ".txt"


def baixar(pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    u = BASE + "api.php?" + urllib.parse.urlencode({"action": "query", "prop": "revisions", "rvprop": "content", "rvslots": "main", "titles": "|".join(PAGINAS), "format": "json"})
    d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=40))
    for p in d["query"]["pages"].values():
        (pasta / arquivo(p["title"])).write_text(p["revisions"][0]["slots"]["main"]["*"])


def limpa(x):
    x=re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]",r"\1",x); x=re.sub(r"\{\{br\}\}|<br ?/?>"," ",x,flags=re.I); x=re.sub(r"<[^>]+>|'''?|\{\{[^}]*\}\}","",x)
    return x.replace("&nbsp;"," ").replace("−","-").replace("–","-").replace("—","-").strip()


def tabelas(s):
    out=[]
    for m in re.finditer(r"\{\|(.*?)\n\|\}",s,re.S):
        lin=[];cur=[];tit=""
        for l in m.group(1).split("\n")[1:]:
            l=l.strip()
            if l.startswith("|+"): tit=limpa(l[2:]);continue
            if l.startswith("|-"):
                if cur: lin.append(cur)
                cur=[];continue
            if l[:1] in "|!" and l:
                for c in re.split(r"\|\||!!",l[1:]):
                    if "|" in re.sub(r"\[\[[^\]]*\]\]|\{\{[^}]*\}\}","",c): c=re.sub(r"^[^|\[]*\|","",c)
                    cur.append(limpa(c))
            elif cur: cur[-1]+=" "+limpa(l)
        if cur: lin.append(cur)
        out.append((tit,lin))
    return out


def inteiro(x):
    """'+2(+3)' vira 2; '-' e 'nil' viram 0; '1/6 turns' fica como esta"""
    x = x.replace(",", "").replace("%", "").strip().rstrip("*").strip()
    if x in ("", "-", "nil", "Normal", "None"):
        return 0
    m = re.fullmatch(r"([+-]?\d+)(?:(?:st|nd|rd|th)|\(.*\))?", x)
    return int(m.group(1)) if m else x


def faixa(x):
    """'10-14' vira [10..14]; '17+' e '13 & up' vao ate 20"""
    n = [int(i) for i in re.findall(r"\d+", x)]
    if re.search(r"\+|up", x):
        return list(range(n[0], max(n[0], 20) + 1))
    return list(range(n[0], n[-1] + 1))


def acha(pasta, pagina, titulo):
    for t, l in tabelas((pasta / arquivo(pagina)).read_text()):
        if titulo in t:
            return [r for r in l if len(r) > 1]
    raise SystemExit(f"tabela {titulo!r} nao esta em {pagina}")


def colunas(linhas, cab=1):
    """{coluna: {nivel: numero}} de uma tabela com o nivel na 1a coluna"""
    out = {}
    for r in linhas[cab:]:
        for n in faixa(r[0]):
            for i, c in enumerate(r[1:]):
                out.setdefault(i, {})[n] = inteiro(c)
    return out


def montar(pasta):
    g = lambda pag, tit: acha(pasta, pag, tit)  # noqa: E731
    d = {"_leia": "Gerado por ferramentas/livro_tabelas.py; nao editar a mao. Player's Handbook, AD&D 2a edicao (TSR). Numeros lidos na transcricao adnd2e.fandom.com; pagina impressa por conferir."}

    def poe(nome, tabela, pagina, dados):
        d[nome] = {"tabela": tabela, "url": BASE + "wiki/" + pagina.replace(" ", "_"), "dados": dados}

    p = "Calculating THAC0 (PHB)"
    poe("acerto", 53, p, {r[0]: [inteiro(x) for x in r[1:21]] for r in g(p, "Table 53")[1:] if r[0] != "Group"})
    p = "The Saving Throw (PHB)"
    sv, grupo = {}, None
    for r in next(l for t, l in tabelas((pasta / arquivo(p)).read_text()) if any(x[0] == "Priests" for x in l)):
        if len(r) == 1 or not any(c for c in r[1:]):
            grupo = r[0]
        elif grupo and r[0] != "0" and re.match(r"\d", r[0]):
            for n in faixa(r[0]):
                sv.setdefault(grupo, {})[n] = [inteiro(x) for x in r[1:6]]
    poe("salvamentos", 60, p, sv)
    xp, vida = {}, {}
    for pag, tit, cols, dado in (("Warrior Tables (PHB)", "Table 14", ("Fighter", "Paladin"), 10), ("Wizard Tables (PHB)", "Table 20", ("Mage",), 4),
                                 ("Priest Tables (PHB)", "Table 23", ("Cleric", "Druid"), 8), ("Rogue Tables (PHB)", "Table 25", ("Thief",), 6)):
        l = g(pag, tit)
        c = colunas(l)
        for i, nome in enumerate(cols):
            xp[nome] = c[i]
        dados = {int(r[0]): r[-1] for r in l[1:]}
        vida[cols[0]] = {"dado": dado, "por_nivel": {n: [int(x) for x in re.findall(r"\d+", v)] for n, v in dados.items()}}
    poe("experiencia", "14, 20, 23 e 25", "Warrior Tables (PHB)", xp)
    poe("vida", "14, 20, 23 e 25", "Warrior Tables (PHB)", vida)
    mag = {}
    for nome, pag, tit, pula in (("Wizard", "Wizard Tables (PHB)", "Table 21", 0), ("Priest", "Priest Tables (PHB)", "Table 24", 0), ("Bard", "Rogue Tables (PHB)", "Table 32", 0),
                                 ("Paladin", "Warrior Tables (PHB)", "Table 17: Paladin", 1), ("Ranger", "Warrior Tables (PHB)", "Table 17: Ranger", 3)):
        mag[nome] = {int(re.match(r"\d+", r[0]).group()): [inteiro(x) for x in r[1 + pula:]] for r in g(pag, tit) if re.match(r"\d", r[0])}
    poe("magias", "17, 18, 21, 24 e 32", "Priest Tables (PHB)", mag)
    for nome, tab, pag in (("forca", 1, "Strength (PHB)"), ("destreza", 2, "Dexterity (PHB)"), ("constituicao", 3, "Constitution (PHB)"), ("inteligencia", 4, "Intelligence (PHB)"),
                           ("sabedoria", 5, "Wisdom (PHB)"), ("carisma", 6, "Charisma (PHB)")):
        poe(nome, tab, pag, {r[0]: r[1:] for r in g(pag, f"Table {tab}:")[1:]})
    p = "Character Race Tables (PHB)"
    r7 = g(p, "Table 7")
    poe("raca_limites", 7, p, {r7[0][i]: {r[0]: [int(x) for x in re.findall(r"\d+", r[i])] for r in r7[1:]} for i in range(1, len(r7[0]))})
    aj = next(l for t, l in tabelas((pasta / arquivo(p)).read_text()) if l[0] == ["Race", "Adjustments"])
    poe("raca_ajustes", 8, p, {r[0]: {b: int(a) for a, b in re.findall(r"([+-]\d) (\w+)", r[1])} for r in aj[1:]})
    cs = next(l for t, l in tabelas((pasta / arquivo(p)).read_text()) if l[0][0] == "Constitution Score")
    poe("raca_salvamento", 9, p, {n: inteiro(r[1]) for r in cs[1:] for n in faixa(r[0])})
    p = "Warrior Tables (PHB)"
    poe("classe_minimos", 13, p, {r[0].rstrip("*"): [inteiro(x) for x in r[1:]] for r in g(p, "Table 13")[1:]})
    poe("ataques", 15, p, {n: r[1].split("/")[0] + ("/2" if "/2" in r[1] else "") for r in g(p, "Table 15")[1:] for n in faixa(r[0])})
    poe("patrulheiro", 18, p, {n: v for n, v in {int(r[0]): [inteiro(r[1]), inteiro(r[2])] for r in g(p, "Table 17: Ranger") if re.match(r"\d", r[0])}.items()})
    p = "Rogue Tables (PHB)"
    poe("ladrao_base", 26, p, {r[0]: inteiro(r[1]) for r in g(p, "Table 26")[1:]})
    t = g(p, "Table 27")
    poe("ladrao_raca", 27, p, {t[0][i]: {r[0]: inteiro(r[i]) for r in t[1:]} for i in range(1, len(t[0]))})
    t = g(p, "Table 28")
    poe("ladrao_destreza", 28, p, {n: [inteiro(x) for x in r[1:]] for r in t[1:] for n in faixa(r[0])})
    poe("costas", 30, p, {n: int(r[1].lstrip("x")) for r in g(p, "Table 30")[1:] for n in faixa(r[0])})
    p = "Weapon List (PHB)"
    armas = {}
    for r in g(p, "Weapons")[1:]:
        m = re.fullmatch(r"(\d+)(?:d(\d+))?([+-]\d+)?", r[6]) if len(r) > 6 else None
        nome, k = re.sub(r"\s*\d$", "", r[0]), 2
        while nome in armas:  # "One-handed" so aparece uma vez; se a tabela mudar, nenhuma linha some calada
            nome, k = f"{r[0]} {k}", k + 1
        if len(r) > 5 and re.search(r"\d", r[5] + r[6]):
            armas[nome] = {"peso": inteiro(r[2]) if re.fullmatch(r"\d+", r[2]) else None, "velocidade": inteiro(r[5]) if r[5] != "-" else None,
                           "dano": [int(m[1]), int(m[2] or 1), int(m[3] or 0)] if m else None}
    poe("armas", 44, p, armas)
    p = "Armor List (PHB)"
    poe("armadura_peso", 44, p, {r[0]: inteiro(r[2].replace("lbs.", "")) for r in g(p, "Armor")[1:] if re.search(r"\d", r[2])})
    p = "Armor (PHB)"
    ca = {}
    for r in g(p, "Table 46")[1:]:
        for nome in re.split(r",\s*(?:or )?| or ", r[0]) if r[-1].isdigit() and "+" not in r[0] else []:
            ca[nome.replace(" armor", "").strip().lower()] = int(r[-1])
    ca.update({"studded leather": 7, "ring mail": 7, "brigandine": 6, "scale mail": 6, "hide": 6, "chain mail": 5, "splint mail": 4, "banded mail": 4, "bronze plate mail": 4, "plate mail": 3,
               "field plate": 2, "full plate": 1})  # na tabela, sem escudo, vem na mesma linha de outra com escudo
    poe("armadura_classe", 46, p, ca)
    p = "Proficiencies (PHB)"
    poe("pericias", 34, p, {r[0]: [inteiro(x) for x in r[1:4]] for r in g(p, "Table 34")[2:]})
    p = "Weapon Specialization (PHB)"
    nums = {"3 attacks in 2 rounds": "3/2", "2 attacks in 1 round": "2", "5 attacks in 2 rounds": "5/2"}
    poe("especialista", 35, p, {k: nums[re.sub(r"\s+", " ", r[1])] for r in g(p, "Table 35")[1:] for k in faixa(r[0])})
    p = "Weapon Types vs. Armor Modifiers (PHB)"
    poe("armadura_tipo", 52, p, {r[0].rstrip("*").lower().replace(" armor", ""): [inteiro(x) for x in r[1:4]] for r in g(p, "Table 52")[1:]})
    p = "Combat Tables (PHB)"
    tiro = {r[0]: r[1] for r in g(p, "Table 59")[2:] if len(r) > 2 and "hidden" not in r[0] and r[0] != "Target is:"}  # na transcricao a 45 e a 59 vem no mesmo quadro
    poe("tiro", 45, p, {k: 0.5 if k == "Heavy crossbow" else int(v.split("/")[0]) for k, v in tiro.items() if v.strip() or k == "Heavy crossbow"})  # a celula da besta pesada e a fracao 1/2, que o wikitexto perde
    p = "Starting Money (PHB)"
    poe("ouro", 43, p, {r[0].rstrip("*"): [int(x or 0) for x in re.search(r"(\d+)d(\d+)(?:\+(\d+))?\)? . (\d+)", r[1]).groups()] for r in g(p, "Table 43")})
    p = "Multi-Class and Dual-Class Characters (PHB)"
    m = re.search(r"scores of (\d+) or more in the prime requisites of his first class and scores of (\d+) or more", (pasta / arquivo(p)).read_text())
    poe("troca_de_classe", "texto", p, {"velha": int(m[1]), "nova": int(m[2])})
    return d


def principal(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--baixar", action="store_true")
    a.add_argument("--pasta", type=Path, default=Path.home() / ".cache/eet-regras/phb")
    a.add_argument("--saida", type=Path, default=RAIZ / "docs/regras-livro.json")
    o = a.parse_args(argv)
    if o.baixar:
        baixar(o.pasta)
    d = montar(o.pasta)
    o.saida.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    print(f"{len(d) - 1} tabelas em {o.saida}")


if __name__ == "__main__":
    principal()
