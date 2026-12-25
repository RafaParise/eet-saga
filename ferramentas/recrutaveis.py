#!/usr/bin/env python3
"""recrutaveis.py - pedido P49: um SIM ou NAO com motivo para CADA mod de personagem da lista da LCC. So le e escreve o documento.

  python3 ferramentas/recrutaveis.py [--html ARQUIVO]             mostra a contagem
  python3 ferramentas/recrutaveis.py [--html ARQUIVO] --aplicar   escreve docs/RECRUTAVEIS-TODOS.md e docs/ESCOLHER-PERSONAGENS.txt (numerado, em portugues)
Regra geral em `julgar`; os casos a mao em MAO. "SIM" e candidato: o .tp2 ainda tem de ser lido antes de instalar.
"""
import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lista_mods  # noqa: E402

DOC = Path(__file__).resolve().parent.parent / "docs/RECRUTAVEIS-TODOS.md"
MESMO = "a pessoa já existe no jogo e já vai até o fim da saga (P56, P57); o mod criaria uma segunda cópia dela"
ESCOLHER = DOC.with_name("ESCOLHER-PERSONAGENS.txt")
PT = DOC.with_name("recrutaveis-pt.json")
HIST = "traz de volta ou muda de lado quem a história original mata ou põe como inimigo (P31)"
FORA = "personagem de outro universo ou piada"
LOJA = "vem junto de loja ou pacote de itens inventados (regra dele de 23/12)"
OUTRO = "já há outro mod do mesmo personagem na lista dos sim"
# trecho do nome na lista -> motivo do NAO
MAO = {
    "Alora NPC": MESMO, "Branwen NPC": MESMO, "Coran NPC": MESMO, "Faldorn BG2EE": MESMO, "Kivan and Deheriana": MESMO, "Quayle BG2": MESMO,
    "Safana in Amn": MESMO, "Shar-Teel": MESMO, "Sharteel": MESMO, "Tiax NPC": MESMO, "Xan NPC": MESMO, "Yeslick NPC": MESMO, "Ajantis NPC": MESMO,
    "Corwin": MESMO, "Return of Xzar": MESMO, "Skie: The Cost": MESMO,
    "Khalid BG2": HIST, "Dynaheir BG2EE": HIST, "The Longer Road": HIST, "Hephernaan": HIST,
    "Zelink": FORA, "Tyris Flare": FORA, "Sub-zero": FORA, "NWN Aribeth": FORA, "Xardas": FORA, "Biff the Understudy": FORA, "Banana!": FORA,
    "Region of Terror": LOJA, "Saradas Magic": LOJA, "The Undying": LOJA, "Vampire Tales": LOJA, "Autumn's Twilight": LOJA, "Will of the Wisps": LOJA,
    "Barbarian Companion": "o próprio autor o chama de desequilibrado: quase indestrutível",
    "NPC Generator": "ferramenta de criar equipe, não um personagem com missão",
    "Saerileth": "romance com personagem de 15 anos, pelo texto do próprio mod: não entra",
    "RPG Solaufein Flirt": "complemento de outro mod, não um personagem", "Solaufein's Rescue": OUTRO, "Vlad's Sime": OUTRO, "hellmouse/valen": OUTRO,
}


def julgar(m):
    """(decisao, motivo): sim | converter | nao"""
    sinais = " ".join(m["sinais"])
    if m["categoria"] == "npc_other":
        return "nao", "não traz ninguém novo: mexe em quem já está no jogo"
    if "EET" not in m["jogos"] and "IWDEE" not in m["jogos"]:
        return "nao", "não declara o EET nem o IWD:EE"
    if "obsolete" in sinais:
        return "nao", "marcado como obsoleto ou a evitar na lista"
    if "problems" in sinais:
        return "nao", "marcado como problemático na lista"
    if "not translated" in sinais:
        return "nao", "sem tradução nem para o inglês"
    for trecho, motivo in MAO.items():
        if trecho in m["nome"] or any(trecho in u for u in m["urls"]):
            return "nao", motivo
    if "EET" not in m["jogos"]:
        return "converter", "só para o IWD:EE: precisa ser convertido para o IWD da saga"
    return "sim", "candidato: falta ler o instalador"


def montar(mods):
    casos = [(m, *julgar(m)) for m in mods if m["categoria"] in ("npc", "npc_1day", "npc_other")]
    # a lista repete entradas iguais
    unicos = list({(m["nome"], tuple(m["urls"])): (m, d, r) for m, d, r in casos}.values())
    n = {d: sum(x[1] == d for x in unicos) for d in ("sim", "converter", "nao")}
    out = ["# Todos os mods de personagem, um por um (P49)", "",
           "Gerado por `ferramentas/recrutaveis.py --aplicar` a partir da lista da LCC (https://riwspy.github.io/lcc-docs/en/). Não editar à mão.",
           "SIM é candidato pela ficha da lista: nada foi baixado e nenhum instalador foi lido. Nenhum está instalado.", "",
           f"**{len(unicos)} entradas: {n['sim']} sim, {n['converter']} só depois de converter, {n['nao']} não.**", ""]
    for d, titulo in (("sim", "Sim"), ("converter", "Só depois de converter (Icewind Dale)"), ("nao", "Não")):
        out += [f"## {titulo} ({n[d]})", "", "| Mod | Jogos | Motivo | Endereço |", "|---|---|---|---|"]
        for m, _, r in sorted((x for x in unicos if x[1] == d), key=lambda x: (x[2], x[0]["nome"].lower())):
            url = next((u for u in m["urls"] if "github.com" in u), m["urls"][0] if m["urls"] else "")
            out.append(f"| {m['nome'].replace('|', '/')} | {', '.join(m['jogos'])} | {r} | {url} |")
        out.append("")
    return "\n".join(out), n


def escolhidos(mods):
    """so mod de personagem (npc, npc_1day) que nao levou NAO, sem entrada repetida"""
    return list({(m["nome"], tuple(m["urls"])): m for m in mods if m["categoria"] in ("npc", "npc_1day") and julgar(m)[0] != "nao"}.values())


def onde(m):
    """a parte da saga em que o mod entra, pelos jogos que ele declara"""
    if "EET" not in m["jogos"]:
        return "IWD"
    um, dois = "BGEE" in m["jogos"] or "SoD" in m["jogos"], "BG2EE" in m["jogos"]
    return "BG1+BG2" if um and dois else "BG1" if um else "BG2"


def escolher(mods, pt):
    """(texto numerado para o Rafael marcar, mods sem descricao)"""
    vistos = escolhidos(mods)
    out, n, sem = ["PERSONAGENS PARA ESCOLHER", "Diga os números (ex.: 3, 17, 40) ou troque [ ] por [x] e salve.",
                   "Descrição resumida da ficha pública de cada mod. '(de memória)' = a ficha não descreve e eu não conferi.",
                   "Quase todos estão em inglês. A equipe tem 6 vagas. Nada disto foi baixado nem instalado."], 0, []
    for parte, titulo in (("BG1+BG2", "BG1 E BG2 (o mesmo mod vale nos dois)"), ("BG1", "BG1 E DRAGONSPEAR"), ("BG2", "BG2 E TRONO DE BHAAL"),
                          ("IWD", "ICEWIND DALE 1 (só depois de converter; cada um pede trabalho e pode não dar certo)")):
        out += ["", titulo, "-" * len(titulo)]
        for m in sorted((x for x in vistos if onde(x) == parte), key=lambda x: x["nome"].lower()):
            n += 1
            d = pt.get(f"{m['nome']}@{parte}") or pt.get(m["nome"])
            sem += [] if d else [m["nome"]]
            out.append(f"[ ] {n:>3}. {m['nome']}: {d or 'sem descrição'}")
    return "\n".join(out) + "\n", sem


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--html", type=Path)
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    if a.html:
        pagina = a.html.read_text(errors="replace")
    else:
        req = urllib.request.Request(lista_mods.URL, headers={"User-Agent": "Mozilla/5.0"})
        pagina = urllib.request.urlopen(req, timeout=60).read().decode()
    mods = lista_mods.ler(pagina)
    texto, n = montar(mods)
    nomes = [m["nome"] for m in mods]
    for t in MAO:
        if not any(t in x for x in nomes) and not any(t in u for m in mods for u in m["urls"]):
            print("motivo sem mod na lista (nome mudou?):", t)
    print(n)
    if not n["sim"]:
        print("nenhum mod lido: a pagina mudou?")
        return 1
    if a.aplicar:
        DOC.write_text(texto)
        print("escrito:", DOC)
        lista, sem = escolher(mods, json.loads(PT.read_text()))
        if ESCOLHER.exists() and re.search(r"^\[ *x *\]", ESCOLHER.read_text(), re.I | re.M):
            print("NAO reescrevi", ESCOLHER, "- ja tem escolha marcada")
        else:
            ESCOLHER.write_text(lista)
            print("escrito:", ESCOLHER, "| sem descricao:", sem or "nenhum")
    return 0


if __name__ == "__main__":
    sys.exit(main())
