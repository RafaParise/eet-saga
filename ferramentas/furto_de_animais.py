#!/usr/bin/env python3
"""furto_de_animais.py - P355 da EET: que animais da saga tem o que furtar, e o que o motor faz com cada um.

O motor furta o que esta na mochila, nos lugares rapidos e no pescoco, dedos e afins, se o item se pode largar, e cada lugar pede uma pericia (SLTSTEAL.2DA); e, por sorteio, ouro. Animal e GENERAL 2 na ficha.
So conta quem aparece no jogo: posto numa area ou criado por roteiro ou conversa.
O que o livro diz de cada bicho (ficha "Treasure" e o que a descricao manda tirar dele) esta em LIVRO, com a pagina lida; bicho fora de LIVRO sai na pagina como nao lido, nunca como "nada".
Uso: python3 ferramentas/furto_de_animais.py JOGO [--documento SAIDA.md]
"""
import collections
import concurrent.futures
import re
import struct
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402

LUGARES = ["elmo", "armadura", "escudo", "luvas", "anel esquerdo", "anel direito", "amuleto", "cinto", "botas", "arma 1", "arma 2", "arma 3", "arma 4", "municao 1", "municao 2", "municao 3", "municao 4",
           "capa", "rapido 1", "rapido 2", "rapido 3", *[f"mochila {i}" for i in range(1, 17)], "arma magica"]

WIKI = "https://adnd2e.fandom.com/wiki/"  # transcricao de fa dos livros da 2a edicao, lida em 30/12/2026 (Duet, rodadas 17 e 18, entrada-duet/FONTES-FURTO.md e FONTES-ANIMAIS-2.md)
NIL = "Nil"
SEM = "a ficha não traz"  # pagina lida, sem linha Treasure
# (bicho, nome na ficha sem acento, classes da ficha ou None, tesouro na ficha do livro, o que o livro diz que se tira dele, livro, pagina). Vale a primeira linha que servir.
LIVRO = [
    ("cão infernal", r"\bcao (infernal|do inferno)\b", None, "C", "guarda na toca as bolsas das vítimas", "Monstrous Manual", "Hell_Hound"),
    ("cão teleportador", r"\bcao teleportador\b", None, "(C)", "filhote treinável vale de 1.000 a 2.000 po", "Monstrous Manual", "Blink_Dog"),
    ("fera deslocadora", r"\bdeslocador", None, "(D)", "couro e olhos procurados; couro 3.000 po no Complete Barbarian's Handbook", "Monstrous Manual", "Displacer_Beast"),
    ("fora do mundo comum", r"infern|celestial|demoniac|teleport|boalisk|de pedra|ankheg", None, None, "", "", ""),
    ("lobo invernal", r"", frozenset({"WOLF_WINTER"}), "I", "a pele em bom estado vale 5.000 po", "Monstrous Manual", "Wolf"),
    ("lobo, worg e lobo atroz", r"\b(lobo|worg)", None, NIL, "", "Monstrous Manual", "Wolf"),
    ("urso", r"\burs[oa]\b", None, NIL, "fala do pelo denso, sem preço", "Monstrous Manual", "Bear"),
    ("cão de guerra", r"\bcao de (guerra|caca)\b", None, NIL, "", "Monstrous Manual", "War_Dog"),
    ("cão selvagem", r"\bcao selvagem\b", None, NIL, "", "Monstrous Manual", "Wild_Dog"),
    ("grande felino", r"leopardo|\bpantera\b|\bleao\b|sucuarana|tigre|jaguar|puma|guepardo|\blince\b", None, NIL, "", "Monstrous Manual", "Great_Cat"),
    ("cavalo", r"\bcavalo|\begua\b|\bponei\b|\bmula\b", None, NIL, "", "Monstrous Manual e Monstrous Compendium", "Horse"),
    ("animal de rebanho", r"\b(vaca|boi|touro|ovelha|camelo|bufalo|antilope)\b", None, NIL, "couro, pelo, carne e leite, sem preço", "Monstrous Manual", "Herd_Mammal"),
    ("rato gigante", r"\brato gigante", None, "C", "", "Monstrous Manual", "Rat"),
    ("rato", r"\brato\b", None, NIL, "", "Monstrous Manual", "Rat"),
    ("morcego", r"\bmorcego", None, NIL, "", "Monstrous Manual", "Bat"),
    ("cobra", r"\b(cobra|vibora|serpente)", None, NIL, "", "Monstrous Manual e MC2", "Snake_(MM)"),
    ("aranha enorme", r"", frozenset({"SPIDER_HUGE"}), "J-N, Q", "", "Monstrous Manual, MC2 e FOR2", "Spider_(Creature)"),
    ("aranha de fase", r"", frozenset({"SPIDER_PHASE"}), "E", "", "Monstrous Manual, MC2 e FOR2", "Spider_(Creature)"),
    ("javali", r"\bjavali", None, NIL, "carne, banha, couro e cerdas, sem preço", "MC1", "Boar"),
    ("cervo", r"\b(cervo|veado)\b", None, NIL, "", "MC4 (Dragonlance)", "Stag"),
    ("gato", r"^gato( selvagem)?$", None, NIL, "", "Monstrous Manual", "Small_Cat_(MM)"),
    ("coelho", r"^coelho$", None, SEM, "", "Monstrous Manual e MC2", "Small_Mammal"),
    ("furão", r"^furao$", None, SEM, "filhote se treina, sem preço", "Monstrous Manual e MC2", "Small_Mammal"),
    ("esquilo", r"^esquilo$", None, SEM, "5 peles por 1 po no Complete Barbarian's Handbook", "Monstrous Manual e MC2", "Small_Mammal"),
    ("marmota", r"^marmota$", None, SEM, "a pele vale 1 po", "Monstrous Manual e MC2", "Small_Mammal"),
    ("abutre", r"\babutre\b", None, NIL, "ovo ou filhote do gigante, de 30 a 60 po", "MC3 (Forgotten Realms)", "Vulture"),
    ("águia", r"^aguia$", None, "só no ninho", "10% de chance de o ninho guardar moedas ou gemas; ovo ou filhote, de 60 a 100 po", "MC2", "Eagle"),
    ("besouro broca", r"\bbesouro (broca|perfurador)\b", None, "C, R, S, T", "o ninho junta os bens das vítimas", "Monstrous Manual e MC1", "Giant_Beetle"),
    ("besouro bombardeiro", r"\bbesouro bombardeiro\b", None, NIL, "os químicos, 50 po por dose", "Monstrous Manual e MC1", "Giant_Beetle"),
    ("besouro de fogo", r"\bbesouro d[eo] fogo\b", None, NIL, "três glândulas que brilham de 1 a 6 dias; 50 po no Complete Barbarian's Handbook", "Monstrous Manual e MC1", "Giant_Beetle"),
    ("besouro rinoceronte", r"\bbesouro rinoceronte\b", None, NIL, "o casco inteiro vale para clérigos egípcios, sem preço", "Monstrous Manual e MC1", "Giant_Beetle"),
]


def no_corpo(tesouro):
    """o tipo de tesouro inclui algum de individuo ou covil pequeno (J a Z)? A a I so existem na toca (Tabela 84 do Dungeon Master's Guide)"""
    return bool(re.fullmatch(r"[A-Z()., -]+", tesouro) and re.search("[J-Z]", tesouro))


def do_livro(nome, classe):
    """a linha de LIVRO deste bicho, ou None: ninguem leu a pagina dele"""
    n = "".join(c for c in unicodedata.normalize("NFD", nome.lower()) if not unicodedata.combining(c))
    for x in LIVRO:
        if classe in x[2] if x[2] else re.search(x[1], n):
            return x if x[3] else None
    return None


def classes(l):
    return {int(m[1], 0): m[2] for x in (l.ler("class", "ids") or b"").decode("latin1").splitlines() if (m := re.match(r"\s*(0x[0-9a-fA-F]+|\d+)\s+(\S+)", x))}


def itens(d):
    """[(lugar, item, marcas do item na ficha)]"""
    lo, io, ni = struct.unpack_from("<I", d, 0x2B8)[0], *struct.unpack_from("<II", d, 0x2BC)
    out = []
    for k, lugar in enumerate(LUGARES):
        if lo + 2 * k + 2 > len(d):
            break
        i, = struct.unpack_from("<h", d, lo + 2 * k)
        if 0 <= i < ni:
            p = io + 20 * i
            out.append((lugar, res(d[p:p + 8]), struct.unpack_from("<I", d, p + 16)[0]))
    return out


def aparecem(l):
    """as fichas postas em alguma area ou citadas por roteiro, conversa, feitico ou campanha"""
    from vender_o_resto import CRIA, atores_are, textos_dlg
    cres, out = set(l.nomes("cre")), set()
    for n in l.nomes("are"):
        d = l.ler(n, "are")
        if d[:8] == b"AREAV1.0":
            out |= atores_are(d) & cres
    for ext in ("bcs", "dlg"):
        for n in l.nomes(ext):
            d = l.ler(n, ext)
            t = d if ext == "bcs" else textos_dlg(d).encode("latin-1", "replace")
            out |= {m.lower().decode("latin-1") for m in CRIA.findall(t)} & cres
    return out


def levantar(l):
    """[(ficha, nome, ouro, defesa contra punga, [(lugar, item, nome)], classe)] dos animais"""
    out, cl = [], classes(l)
    for n in sorted(l.nomes("cre")):
        d = l.ler(n, "cre") or b""
        if d[:8] != b"CRE V1.0" or d[0x271] != 2:
            continue
        tira = []
        for lugar, i, marcas in itens(d):
            b = l.ler(i, "itm") or b""
            if len(b) < 0x72 or marcas & 10 or lugar.startswith("arma") or not struct.unpack_from("<I", b, 0x18)[0] & 4:  # marcas da ficha: 2 nao se furta, 8 nao se larga (sai() da pericias.c); item: 4 = pode-se largar
                continue
            nome = l.txt(struct.unpack_from("<i", b, 0xC)[0]) or l.txt(struct.unpack_from("<i", b, 8)[0])
            tira.append((lugar, i, nome))
        out.append((n, l.txt(struct.unpack_from("<i", d, 8)[0]), struct.unpack_from("<I", d, 0x1C)[0], d[0x6A], tira, cl.get(d[0x273], '')))
    return out


def pagina(bichos, historia):
    com = [b for b in bichos if b[4] or b[2]]
    t = ["# O que se furta de animal (P355)", "",
         f"Gerado por `ferramentas/furto_de_animais.py`. Animal = GENERAL 2 na ficha (`GENERAL.IDS`). De {len(bichos)} fichas de animal que aparecem na saga, {len(com)} têm item ou ouro.", "",
         "Quem não está na primeira tabela não tem nada: o motor responde que não havia o que furtar, e o ladrão se abaixa do mesmo jeito.", "",
         "## No jogo", "",
         "\"Preso à história\": alguma conversa, roteiro ou fechadura conta com a peça (`itens_historia.py`). A Punga usada pelo botão a tira; a Punga automática em combate (P330), nunca.", "",
         "| Ficha | Nome | Ouro | Defesa contra punga | Itens | Preso à história | No livro |", "|---|---|---|---|---|---|---|"]
    for n, nome, ouro, pp, tira, classe in com:
        x = do_livro(nome, classe)
        livro = "não lido" if not x else f"{x[0]}: tesouro {x[3]}" + (f"; {x[4]}" if x[4] else "")
        pecas = "; ".join(f"{i[2]} (`{i[1]}`, {i[0]})" for i in tira) or "-"
        t.append(f"| {n} | {nome} | {ouro} | {pp} | {pecas} | {', '.join(f'`{i[1]}`' for i in tira if i[1].lower() in historia) or 'não'} | {livro} |")
    grupos, fora = collections.defaultdict(list), collections.Counter()
    for b in bichos:
        if x := do_livro(b[1], b[5]):
            grupos[x].append(b)
        else:
            fora[b[1] or "(sem nome)"] += 1
    t += ["", "## No livro", "",
          "A linha \"Treasure\" da ficha de cada bicho na 2ª edição. \"Nil\" é nenhum; letra é a tabela de tesouro do Dungeon Master's Guide. \"A ficha não traz\": a página foi lida e não tem essa linha. Lido numa transcrição de fã, não no livro impresso. Preço de pele é de esfolar o bicho morto, e não de furtar.", "",
          "| Bicho | Fichas na saga | Com o que furtar | Tesouro no livro | O que se tira dele | Livro | Página |", "|---|---|---|---|---|---|---|"]
    t += [f"| {x[0]} | {len(grupos[x])} | {sum(bool(b[4] or b[2]) for b in grupos[x])} | {x[3]} | {x[4] or '-'} | {x[5]} | <{WIKI}{x[6]}> |" for x in LIVRO if x in grupos]
    vazios = [f"{x[0]} ({', '.join('`' + b[0] + '`' for b in grupos[x] if not (b[4] or b[2]))})" for x in LIVRO if x in grupos and no_corpo(x[3]) and any(not (b[4] or b[2]) for b in grupos[x])]
    toca = [x[0] for x in LIVRO if x in grupos and re.fullmatch(r"\(?[A-I]\)?", x[3])]
    if toca:
        t += ["", "Tesouro só de toca (tipos A a I da Tabela 84 do Dungeon Master's Guide), que o bicho não leva no corpo: " + ", ".join(toca) + ". Ficha vazia, nesses, está de acordo com o livro."]
    if vazios:
        t += ["", "O livro dá tesouro que o próprio bicho pode levar (tipos J a Z) e a ficha do jogo está vazia: " + "; ".join(vazios) + "."]
    t += ["", f"Livro ainda não lido, {sum(fora.values())} fichas: " + ", ".join(f"{n} {q}" for n, q in sorted(fora.items(), key=lambda x: (-x[1], x[0]))) + ". Cachorro, galinha e alce foram procurados e não têm ficha própria nas páginas lidas."]
    return "\n".join(t) + "\n"


def de_historia(jogo):
    import itens_historia
    return {i.lower() for i in itens_historia.levantar(Leitor(Path(jogo)))}


def main(a):
    if not a:
        print(__doc__)
        return 2
    documento = len(a) == 3 and a[1] == "--documento"
    with concurrent.futures.ProcessPoolExecutor(1) as outro:  # as duas leituras do jogo inteiro nao dependem uma da outra
        historia = outro.submit(de_historia, a[0]) if documento else None
        l = Leitor(Path(a[0]))
        vivos = aparecem(l)
        bichos = [b for b in levantar(l) if b[0].lower() in vivos]
        lidos = sum(bool(do_livro(b[1], b[5])) for b in bichos)
        print(len(bichos), "animais;", sum(bool(b[4]) for b in bichos), "com item que se furta;", sum(bool(b[2]) for b in bichos), "com ouro;", lidos, "com a pagina do livro lida")
        print(collections.Counter(i for b in bichos for _, i, _ in b[4]).most_common(12))
        if documento:
            Path(a[2]).write_text(pagina(bichos, historia.result()), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
