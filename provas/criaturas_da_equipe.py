#!/usr/bin/env python3
"""criaturas_da_equipe.py - P318: as criaturas que um livro da 2a edicao deixa ser personagem de jogador, com numeros, poderes e o codigo de cada poder na saga.

Os numeros vem das paginas de raca do 2ehero (Complete Book of Humanoids, PHBR10) guardadas em PASTA e dos limites de nivel da tabela da WKU; o juizo (serve, falta, fora) e escrito aqui.
Uso: criaturas_da_equipe.py --baixar | --md [SAIDA] | --conferir     (--pasta: padrao ~/.cache/criaturas-da-equipe; --conferir: saida 1 se um codigo citado nao existe no catalogo nem no gerador da EET)
"""
import argparse
import html
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CASA = Path.home() / ".cache"
SITE, WKU = "https://2ehero.app/races", "https://people.wku.edu/charles.plemons/ad&d/races/class.html"
CATALOGO = CASA / "catalogo-saga/catalogo.json"
GERADORES = (CASA / "eet-fada/ferramentas/gerar_racas.py", Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas/gerar_racas.py")
CAMPOS = ("Ability adjustments", "Infravision", "Ability range", "Classes", "Multiclass")
ROTULOS = {*CAMPOS, "Movement", "Languages", "Special abilities", "Level limits", "Requirements", "Abilities", "Class access", "Kits", "Notes", "At a glance"}
PT = {"STR": "For", "DEX": "Des", "CON": "Con", "INT": "Int", "WIS": "Sab", "CHA": "Car", "none": "não", "None": "nenhuma", " ft": " pés", "Fighter": "guerreiro", "Ranger": "patrulheiro", "Paladin": "paladino",
      "Mage": "mago", "Cleric": "clérigo", "Druid": "druida", "Thief": "ladrão", "Bard": "bardo", "Shaman (Humanoid)": "xamã", "Witch Doctor": "feiticeiro tribal", "illusionist": "ilusionista", "Illusionist": "ilusionista"}
COLUNAS = ("Fighter", "Ranger", "Paladin", "Mage", "Specialist", "Cleric", "Druid", "Shaman", "Witch Doctor", "Thief", "Bard")
JA, FEITA, SERVE, FORA = "já na saga", "escrita, em prova", "serve, falta fazer", "fora"
# pagina: (nome, familia, nome na tabela da WKU, estado, [(poder, codigo do jogo; "" = a escrever; None = o motor nao tem)], por que)
LISTA = {
    "pixie": ("Pixie", "fada", "Pixie", FEITA, [("Invisibilidade, 1 por dia (no livro, à vontade)", "UVPINV"), ("Conhecer Tendência, 1 por dia", "UVPTEN"), ("Confusão pelo toque, 1 por dia", "UVPCON"), ("Dissipar Magia como mago de 8º nível, 1 por dia", "UVPDIS"),
              ("Voo, ilusão com som, Luzes Dançantes, ESP", None)], "A fada que o Rafael pediu"),
    "lizard-man": ("Homem-lagarto", "réptil", "Lizard Man", FEITA, [("Garras e cauda", "UVLGAR"), ("Nado", None)], ""),
    "minotaur": ("Minotauro", "homem-fera", "Minotaur", FEITA, [("Cabeçada de 2d6", "UVTCAB"), ("Imune a Labirinto", "efeito da raça"), ("Faro e surpresa", None)], ""),
    "ogre-mage": ("Ogro mago", "gigante", "Ogre Mage", JA, [("Invisibilidade", "UVOINV"), ("Forma Gasosa", "UVOGAS"), ("Escuridão", "UVOESC"), ("Dormir", "UVOSON"), ("Encantar Pessoa", "UVOENC"), ("Cone de Frio", "ver gerar_racas.py")], ""),
    "ogre": ("Ogro", "gigante", "Ogre", JA, [], ""), "half-ogre": ("Meio-ogro", "gigante", "Ogre, Half-", JA, [], ""),
    "orc": ("Orc", "goblinoide e parentes", "Orc", JA, [], ""), "half-orc": ("Meio-orc", "goblinoide e parentes", "Orc, Half-", JA, [], "do próprio jogo"),
    "goblin": ("Goblin", "goblinoide e parentes", "Goblin", JA, [], ""), "hobgoblin": ("Hobgoblin", "goblinoide e parentes", "Hobgoblin", JA, [], ""),
    "bugbear": ("Bugbear", "goblinoide e parentes", "Bugbear", JA, [], ""), "kobold": ("Kobold", "goblinoide e parentes", "Kobold", JA, [], ""), "gnoll": ("Gnoll", "homem-fera", "Gnoll", JA, [], ""),
    "satyr": ("Sátiro", "fada", "Satyr", SERVE, [("Cabeçada de 2d4", ""), ("Flauta: encantar", "SPWI104"), ("Flauta: dormir", "SPWI116"), ("Flauta: medo", "SPWI205"), ("Esconder-se na mata (bônus de ladrão)", "")], "Corpo de gente com chifre e casco: desenho novo só da cabeça e das pernas. A melhor segunda fada"),
    "saurial-finhead": ("Sáurio de crista", "réptil", "Saurial, Finhead", SERVE, [("Garras 1d3 e cauda 1d2", "")], "O corpo do homem-lagarto serve com outra cabeça; único não humano do livro que pode ser paladino. Se vier um sáurio, é este"),
    "saurial-hornhead": ("Sáurio de chifres", "réptil", "Saurial, Hornhead", SERVE, [("Garras 1d4 e cauda 2d4", ""), ("Carga de chifre 2d6", "UVTCAB")], "Mesmo corpo; mago sem limite de nível"),
    "saurial-bladeback": ("Sáurio de placas", "réptil", "Saurial, Bladeback", SERVE, [("Garras 1d4 e cauda 1d6", "")], "Mesmo corpo; clérigo sem limite de nível"),
    "saurial-flyer": ("Sáurio voador", "réptil", "Saurial, Flyer", FORA, [("Voo", None)], "Vale pelo voo, que o motor não tem; sem ele é o de crista mais fraco"),
    "bullywug": ("Bullywug", "réptil", "Bullywug, Advanced", SERVE, [("Salto com +1 e dano dobrado", ""), ("Pele de camaleão (bônus de ladrão)", "")], "Cabeça de sapo no corpo do homem-lagarto; o banho de três vezes por dia não entra"),
    "firbolg": ("Firbolg", "gigante", "Giant-kin, Firbolg", SERVE, [("Detectar magia", ""), ("Diminuir de tamanho", ""), ("Ouro de tolo", None), ("Esquecer", ""), ("Alterar a si mesmo", "SPWI416")], "Corpo humano na escala do ogro; o livro proíbe armadura e cobra o dobro da experiência"),
    "voadkyn": ("Voadkyn", "gigante", "Giant-kin, Voadkyn", SERVE, [("Mudar de forma, do 7º nível", "SPWI416"), ("90% contra sono e encanto", ""), ("Esconder-se na mata (bônus de ladrão)", "")], "Corpo de elfo na escala do ogro"),
    "flind": ("Flind", "homem-fera", "Gnoll, Flind", SERVE, [("Desarmar com o flindbar", "")], "É o gnoll com +1 de força: boneco pronto, ganho pequeno"),
    "alaghi": ("Alaghi", "homem-fera", "Alaghi", SERVE, [("Punhos de 2d6", ""), ("Esconder-se e andar em silêncio (bônus de ladrão)", "")], "Corpo largo com cabeça de macaco; nome feio, druida bom"),
    "mongrelman": ("Mestiço (mongrelman)", "homem-fera", "Mongrelman", SERVE, [("Bater carteira 70% de base", ""), ("Imitar sons", None)], "Carisma até 8 e nenhum poder de botão: é o que menos rende"),
    "swanmay": ("Donzela-cisne", "metamorfo", "Swanmay", FORA, [("Virar cisne", None)], "O jogo não tem cisne; sem a forma é uma patrulheira humana. Kit seria o lugar dela, não raça"),
    "beastman": ("Homem-besta", "homem-fera", "Beastman", FORA, [("80% de resistência à magia, também contra cura", "")], "80% de resistência à magia no nível 1 passa por cima de qualquer outra raça, e o preço do livro (não usa item mágico) tira a pessoa do jogo"),
    "fremlin": ("Fremlin", "fada", "Fremlin", FORA, [("Só arma +1 a fere", "")], "No começo do BG1 quase nenhum inimigo tem arma +1: seria intocável. O dano de um terço não conserta para um mago"),
    "aarakocra": ("Aarakocra", "homem-pássaro", "Aarakocra", FORA, [("Voo e mergulho", None), ("Garras e bico 1d3", "")], "Tudo nele é o voo, que o motor não tem"),
    "centaur": ("Centauro", "meio-animal de quatro patas", "Centaur", FORA, [("Dois cascos de 1d6", "")], "Nenhum boneco do jogo tem quatro patas, armadura e arma na mão; seria desenhar o corpo inteiro, em todos os movimentos"),
    "wemic": ("Wemic", "meio-animal de quatro patas", "Wemic", FORA, [("Duas garras de 1d4", "")], "O mesmo do centauro, com leão"),
}

# pagina em que a raca comeca no PHBR10, pelo sumario publicado no dnd-wiki.org (transcricao de fa; o livro impresso nao foi aberto). Lido inteiro em 30/12/2026
SUMARIO = "https://dnd-wiki.org/wiki/Publication:The_Complete_Book_of_Humanoids"
PAGINAS = {"aarakocra": 16, "alaghi": 18, "beastman": 19, "bugbear": 21, "bullywug": 22, "centaur": 24, "fremlin": 25, "firbolg": 27, "voadkyn": 29, "gnoll": 31, "flind": 32, "goblin": 35, "hobgoblin": 36, "kobold": 38,
           "lizard-man": 40, "minotaur": 42, "mongrelman": 43, "ogre": 46, "half-ogre": 46, "ogre-mage": 47, "orc": 49, "half-orc": 49, "pixie": 51, "satyr": 53,
           "saurial-finhead": 55, "saurial-hornhead": 55, "saurial-bladeback": 55, "saurial-flyer": 55, "swanmay": 59, "wemic": 60}


def pedacos(texto):
    t = re.sub(r"(?is)<(script|style).*?</\1>", "", texto)
    p = [y for y in (re.sub(r"\s+", " ", z).strip() for z in html.unescape(re.sub(r"<[^>]+>", "|", t)).split("|")) if y]
    return p[p.index("← All races") + 1:] if "← All races" in p else p


def pagina(texto):
    """{campo: texto}; o glossario do site parte as frases em pedacos, por isso junta ate o proximo rotulo"""
    p, d = pedacos(texto), {}
    for c in CAMPOS:
        if c in p:
            i = p.index(c) + 1
            fim = next((k for k in range(i, len(p)) if p[k] in ROTULOS), len(p))
            d[c] = re.sub(r"\s+,", ",", " ".join(p[i:fim])).strip()
    return d


def limites(texto):
    """{raca da WKU: {classe: limite}}, so as linhas da fonte PHBR10 e PHB"""
    t, out, cab = re.sub(r"(?is)<(script|style).*?</\1>", "", texto), {}, None
    for linha in re.findall(r"(?is)<tr.*?</tr>", t):
        q = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", z))).strip() for z in re.findall(r"(?is)<t[dh].*?</t[dh]>", linha)]
        if q and q[0] == "Race":
            cab = q
        elif cab and "Source" in cab and len(q) == len(cab) and "PHB" in q[cab.index("Source")]:
            out.setdefault(q[0].rstrip("*").strip(), {c: v for c, v in zip(cab, q) if c in COLUNAS and v != "—"})
    return out


def pt(s):
    for a, b in PT.items():
        s = s.replace(a, b)
    return re.sub(r" (own|as [A-Z]\w+)$", "", s)


def codigos():
    return {c for *_, poderes, _ in LISTA.values() for _, c in poderes if c and re.fullmatch(r"[A-Z0-9#]{4,8}", c)}


def faltam(catalogo=CATALOGO, geradores=GERADORES):
    """codigos citados que nao existem no jogo catalogado nem no gerador de racas"""
    tem = {x[1].upper() for x in json.loads(Path(catalogo).read_text(encoding="utf-8"))["linhas"] if x[0] == "Magia"}
    fonte = "".join(g.read_text(encoding="utf-8") for g in map(Path, geradores) if g.is_file())
    return sorted(c for c in codigos() if c not in tem and c not in fonte)


def baixar(pasta):
    pasta.mkdir(parents=True, exist_ok=True)
    def um(x):
        r = urllib.request.Request(x[0], headers={"User-Agent": "Mozilla/5.0"})
        (pasta / f"{x[1]}.html").write_bytes(urllib.request.urlopen(r, timeout=40).read())
    with ThreadPoolExecutor(6) as e:
        list(e.map(um, [(f"{SITE}/{s}", s) for s in LISTA] + [(WKU, "wku")]))


def md(pasta):
    lim = limites((pasta / "wku.html").read_text(encoding="utf-8", errors="replace"))
    o = ["# Criaturas que servem de membro da equipe (P318)", "", "Gerado por `criaturas_da_equipe.py --md`. Não editar à mão.", "",
         "Livro: The Complete Book of Humanoids (PHBR10, 1993), as raças que ele abre ao jogador. Os números foram lidos na transcrição do 2ehero.app e os limites de nível na tabela da WKU, porque o livro impresso não foi aberto: "
         f"A página de cada raça é a do sumário publicado em {SUMARIO} (transcrição de fã).", "", "Código: o feitiço ou arma que dá o poder na saga. \"a escrever\" = ainda não existe; \"o motor não tem\" = não vai ser prometido no texto.", ""]
    for estado in (FEITA, SERVE, JA, FORA):
        nomes = [s for s, x in LISTA.items() if x[3] == estado]
        o += [f"## {estado[0].upper()}{estado[1:]}: {len(nomes)}", ""]
        for s in nomes:
            nome, familia, wku, _, poderes, motivo = LISTA[s]
            d, n = pagina((pasta / f"{s}.html").read_text(encoding="utf-8", errors="replace")), lim.get(wku, {})
            niveis = ", ".join(f"{pt(c) if c != 'Shaman' else 'xamã'} {'sem limite' if v.startswith('U') else v.rstrip('*')}" for c, v in n.items() if c != "Specialist") or "a tabela não traz esta raça"
            o += [f"### {nome} ({familia})", "", *([motivo + ".", ""] if motivo else []), f"- Ajustes: {pt(d.get('Ability adjustments', '?')).replace('não', 'nenhum')}. Faixas: {pt(d.get('Ability range', '?'))}. Infravisão: {pt(d.get('Infravision', '?'))}.",
                  f"- Classes: {pt(d.get('Classes', '?'))}. Juntas: {pt(d.get('Multiclass', 'nenhuma'))}.", f"- Nível máximo no livro: {niveis}."]
            o += [f"- {p}: {'o motor não tem' if c is None else 'a escrever' if not c else f'`{c}`' if re.fullmatch(r'[A-Z0-9#]{4,8}', c) else c}" for p, c in poderes] + [f"- Fonte: PHBR10, p. {PAGINAS[s]}; {SITE}/{s}", ""]
    return "\n".join(o)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pasta", type=Path, default=CASA / "criaturas-da-equipe")
    ap.add_argument("--baixar", action="store_true")
    ap.add_argument("--conferir", action="store_true")
    ap.add_argument("--md", nargs="?", type=Path, const=Path(__file__).with_name("CRIATURAS-DA-EQUIPE.md"))
    a = ap.parse_args(argv)
    if a.baixar:
        baixar(a.pasta)
    if a.md:
        a.md.write_text(md(a.pasta), encoding="utf-8")
        print(a.md)
    f = faltam() if a.conferir else []
    print(*(f"{c}: citado e inexistente" for c in f), sep="\n", end="\n" if f else "")
    return int(bool(f))


if __name__ == "__main__":
    sys.exit(main())
