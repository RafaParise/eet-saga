#!/usr/bin/env python3
"""gerar_equipamento.py - escreve mods/univo_eet/lib/equipamento.tpa a partir do molde do Rafael (o BG:EE modificado dele).

So le os jogos; o unico arquivo escrito e o .tpa. As regras (pedido de 22/12/2026, docs/PERSONAGENS-NA-ESTALAGEM.md):
proficiencias iguais as dele; arma de +1 sobe para a +2 generica; municao em ate PILHAS pilhas; item proprio do personagem
(Boo, amuleto do Edwin, Rancor) nunca entra na tabela, porque ja esta no .cre do EET, as vezes com outro nome (misc89_).

Uso:
  python3 ferramentas/gerar_equipamento.py [--molde PASTA] [--eet PASTA] [--aplicar]      (sem --aplicar: so mostra os avisos)
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from molde_personagens import POSICOES, Leitor, ler_cre  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "mods/univo_eet/lib/equipamento.tpa"
PILHAS = 2
WEIDU = dict(zip(POSICOES, ["HELMET", "ARMOR", "SHIELD", "GLOVES", "LRING", "RRING", "AMULET", "BELT", "BOOTS", "WEAPON1", "WEAPON2",
                            "WEAPON3", "WEAPON4", "QUIVER1", "QUIVER2", "QUIVER3", "QUIVER4", "CLOAK", "QITEM1", "QITEM2", "QITEM3"]
                 + [f"INV{i}" for i in range(1, 17)]))
MUNICAO, DARDO = {5, 14, 31}, 24
# nome: (arquivo do molde, versoes no EET do BG1 e de Dragonspear). Nome sem "_" pode ser o do BG2: conferir pelo dialogo.
QUEM = {
    "Ajantis": ("ajanti", "ajanti ajanti4 ajanti6"), "Alora": ("alora", "alora alora6"), "Baeloth": ("baeloth", "baeloth baelot7"),
    "Branwen": (None, "branwe branwe5"), "Coran": ("coran", "coran coran5"), "Corwin": ("corwin7", "corwin7"),
    "Dorn": ("dorn", "dorn dorn2 dorn4 dorn6 dorn7"), "Dynaheir": ("dynahe", "dynahe dynahe2 dynahe4 dynahe6 dynahe7"),
    "Edwin": ("edwin2", "edwin edwin2 edwin4 edwin6 edwin7_"), "Eldoth": ("eldoth", "eldoth eldoth5"),
    "Faldorn": ("faldor", "faldor faldor5"), "Garrick": ("garric", "garric garric2 garric4 garric6"), "Glint": ("glint7", "glint7"),
    "Imoen": ("imoen2", "imoen1 imoen2 imoen4 imoen6_"), "Jaheira": ("jaheir", "jaheir jaheir2 jaheir4 jaheir6 jaheir7_"),
    "Kagain": ("kagain", "kagain kagain2 kagain4 kagain6"), "Khalid": ("khalid", "khalid khalid2 khalid4 khalid6 khalid7"),
    "Kivan": ("kivan", "kivan kivan4 kivan6"), "Minsc": ("minsc", "minsc minsc2 minsc4 minsc6 minsc7_"), "M'Khiin": (None, "bdmkhi7"),
    "Montaron": ("montar", "montar montar2 montar4 montar6"), "Neera": ("neera", "neera neera2 neera4 neera6 neera7"),
    "Quayle": ("quayle", "quayle_ quayle4 quayle6"), "Rasaad": ("rasaad", "rasaad rasaad2 rasaad4 rasaad6 rasaad7"),
    "Safana": ("safana", "safana safana4 safana6 safana7"), "Shar-Teel": ("sharte", "sharte sharte4 sharte6"),
    "Skie": ("skie", "skie skie6"), "Tiax": ("tiax", "tiax tiax4 tiax6"), "Viconia": ("viconi", "viconi viconi4 viconi6_ viconi7"),
    "Voghiln": ("voghil7", "voghil7"), "Xan": ("xan", "xan_ xan4 xan6"), "Xzar": ("xzar", "xzar_ xzar2 xzar4 xzar6"),
    "Yeslick": ("yeslic", "yeslic yeslic5"),
}
# +1 -> +2, so generico: nada aqui e item unico
SOBE = {"sw1h02": "sw1h42", "sw2h02": "sw2h11", "bow04": "bow17", "bow02": "bow16", "bow05": "bow18", "dagg02": "dagg15", "sw1h22": "ohsw1h55",
        "sper02": "sper05", "ax1h02": "ax1h11", "xbow02": "xbow07", "halb02": "halb07", "slng02": "slng04", "sw1h08": "bdsw1h13",
        "blun36": "ohblun51", "staf02": "staf18", "hamm02": "hamm08"}
# item do molde que pode faltar no EET -> o do jogo, usado se o mod dele (More Styles for Mages) nao estiver instalado
RESERVA = {"rgclc14a": "clck14", "rgclc15a": "clck15", "rgclc16a": "clck16", "rgclc17a": "clck17", "rgclc17b": "clck17"}
# "wand12" no EET e a Vara Imprevisivel do BG2; a de Projeteis Magicos ganhou o "_"
TROCA = {"dw#ptn13": "potn13", "dw#ptn37": "potn37", "wand12": "wand12_"}
# proprios do personagem: o .cre do EET ja traz o certo (misc89_ e bag02_ mudaram de nome la)
PROPRIOS = {"misc84", "misc88", "misc89", "baring", "imoenhp1", "mihp1", "minhp1", "monhp1", "bag02", "sw2hd1", "bdbow06"}
# consertos do molde: {posicao: item ou (item, quantidade) ou None (deixa como esta no EET)}
CONSERTO = {
    "Corwin": {"arma1": None, "arma2": "sw1h42"},  # o arco dela ja esta na arma1
    "Dynaheir": {"rapido2": ("potn24", 6)},  # mago nao bebe Invulnerabilidade: Pocao de Defesa
    "Rasaad": {"rapido1": ("potn52", 6)},  # monge nao usa Oleo de Velocidade: Cura Extra, como o dele em Dragonspear
    "Edwin": {"aljava1": None, "aljava2": None, "aljava3": None},  # balas sem funda
    "Faldorn": {"arma2": ("dart11", 80), "arma3": ("dart11", 80), "arma4": ("sper04", 10)},  # os dardos estavam na mochila
    "Minsc": {"rapido1": None},  # lugar do Boo
    "Skie": {"aljava1": ("bolt04", 80), "aljava2": ("bolt04", 80), "aljava3": None},  # besta com flechas nao atira
    "Xan": {"arma1": "dagg15", "arma3": ("bddagg04", 40)},
}
NOVOS = {
    "Branwen": ({97: 1, 107: 1, 112: 1}, {
        "elmo": "helm01", "armadura": "plat01", "escudo": "shld30a", "luvas": "brac05", "cinto": "belt01", "botas": "bdmisc35", "arma1": "hamm08",
        "arma2": "slng04", "aljava1": ("bull08", 80), "aljava2": ("bull03", 80), "rapido1": ("potn08", 6), "rapido2": ("potn17", 6)}),
    # o que ela ja traz (machado, broquel e couraca proprios) fica; falta a arma de distancia
    "M'Khiin": ({92: 1, 102: 1, 105: 1}, {"arma2": "bow18", "aljava1": ("arow04", 80), "aljava2": ("arow08", 80)}),
}


def montar(nome, itens, categoria, pilha):
    """{posicao: (item, quantidade)} final, na ordem das posicoes. itens = {posicao: (item, quantidade)} do molde."""
    conserto = {p: (v, 1) if isinstance(v, str) else v for p, v in CONSERTO.get(nome, {}).items()}
    out, pilhas = {}, 0
    for pos in POSICOES:
        par = conserto[pos] if pos in conserto else itens.get(pos)
        if not par or (par[0] in PROPRIOS):
            continue
        item, qtd = par
        item = TROCA.get(item, SOBE.get(item, item))
        municao = categoria(item) in MUNICAO or (pilha(item) > 1 and (categoria(item) == DARDO or pos.startswith("arma")))
        if municao:
            if pilhas >= PILHAS and pos not in conserto:
                continue
            pilhas += 1
        elif pos.startswith("mochila") and pilha(item) > 1:
            continue
        if pos.startswith("rapido"):
            qtd = min(qtd, 6)
        out[pos] = (item, qtd)
    return out


def tpa(tabela, conhecidos=()):
    """conhecidos = itens que os .cre do EET ja trazem: entram no indice para o WeiDU ler cada um uma vez so"""
    linhas = ["// GERADO por ferramentas/gerar_equipamento.py a partir do molde do Rafael: mudar la, nao aqui.",
              "// uv_vestir: posicao item reserva quantidade (a pilha maxima do item manda)", "ACTION_DEFINE_ARRAY uv_itens BEGIN"]
    todos = {i for _v, _p, itens in tabela.values() for i, _ in itens.values()}
    todos = sorted(todos | {RESERVA[i] for i in todos if i in RESERVA} | set(conhecidos))
    linhas += ["  " + " ".join(f"~{i}~" for i in todos[k:k + 12]) for k in range(0, len(todos), 12)]
    linhas += ["END", "LAUNCH_ACTION_MACRO ~uv_ler_itens~"]
    for nome, (versoes, prof, itens) in tabela.items():
        lista = " ".join(sorted({i for i, _ in itens.values()} | {RESERVA[i] for i, _ in itens.values() if i in RESERVA}))
        ocupa = " ".join(str(POSICOES.index(p)) for p in itens)
        linhas += ["", f"// {nome}", f"ACTION_FOR_EACH uv_c IN {' '.join(f'~{v}~' for v in versoes)} BEGIN",
                   "  COPY_EXISTING ~%uv_c%.cre~ ~override~", f"    LPF uv_despir STR_VAR lista = ~ {lista} ~ ocupa = ~ {ocupa} ~ END"]
        linhas += [f"    LPF uv_saber INT_VAR qual = {t} pontos = {n} END" for t, n in sorted(prof.items())]
        linhas += [f"    LPF uv_vestir INT_VAR qtd = {q} STR_VAR lugar = ~{WEIDU[p]}~ item = ~{i}~ reserva = ~{RESERVA.get(i, '')}~ END"
                   for p, (i, q) in itens.items()]
        if "arma1" in itens or nome == "Corwin":
            linhas.append("    LPF uv_empunhar END")
        linhas += ["  BUT_ONLY", "END"]
    return "\n".join(linhas) + "\n"


def tipo(leitor, item):
    d = leitor.recurso(item, "itm")
    return struct.unpack_from("<H", d, 0x1C)[0], struct.unpack_from("<I", d, 0x60)[0]


def montar_tabela(molde, eet):
    avisos, tabela, cache = [], {}, {}

    def campo(item, off):
        if item not in cache:
            cache[item] = eet.recurso(item, "itm") or molde.recurso(item, "itm") or b""
        d = cache[item]
        return struct.unpack_from("<H", d, off)[0] if len(d) > 0x72 else 0
    for nome, (arq, versoes) in QUEM.items():
        if arq:
            r = ler_cre(molde.recurso(arq, "cre"))
            prof, itens = {t: n for t, n in r["prof"].items() if n}, r["itens"]
        else:
            prof, itens = NOVOS[nome]
            itens = {p: (v, 1) if isinstance(v, str) else v for p, v in itens.items()}
        tabela[nome] = (versoes.split(), prof, montar(nome, itens, lambda i: campo(i, 0x1C), lambda i: campo(i, 0x38)))
        for p, (i, _q) in tabela[nome][2].items():
            no_eet, no_molde = eet.item(i)[0], molde.item(i)[0]
            if not no_eet and i not in RESERVA:
                avisos.append(f"{nome}: {p} {i} ({no_molde}) nao existe no EET")
            elif no_eet and (eet.recurso(i + "_", "itm") or b"")[:4] == b"ITM ":
                avisos.append(f"{nome}: {p} {i} no EET e {no_eet!r}, mas ha {i}_ = {eet.item(i + '_')[0]!r}; no molde: {no_molde!r}")
            elif no_eet and no_molde and tipo(eet, i) != tipo(molde, i):
                avisos.append(f"{nome}: {p} {i} mudou de tipo ou de encantamento: {no_eet.strip()!r} no EET, {no_molde.strip()!r} no molde")
        for v in versoes.split():
            if not eet.recurso(v, "cre"):
                avisos.append(f"{nome}: {v}.cre nao existe no EET")
    return tabela, avisos


def main(argv=None):
    fotos = sorted((Path.home() / "Jogos/EET-ptBR/_fotos").glob("eet-ANTES-*"), key=lambda p: p.name[-15:])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--molde", default=str(RAIZ / "Baldur's Gate Enhanced Edition"))
    ap.add_argument("--eet", default=str(fotos[-1]) if fotos else None)
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    if not a.eet or not Path(a.eet).is_dir() or not Path(a.molde).is_dir():
        print("falta a pasta do molde ou a do EET")
        return 2
    eet = Leitor(a.eet)
    tabela, avisos = montar_tabela(Leitor(a.molde), eet)
    for nome, (versoes, prof, itens) in tabela.items():
        print(f"{nome} ({len(versoes)}): " + ", ".join(f"{eet.item(i)[0] or i + '?'}{f' x{q}' if q > 1 else ''}" for p, (i, q) in itens.items()
                                                      if p.startswith(("arma", "aljava", "escudo", "mochila"))))
    print("\n".join(["", *("AVISO " + x for x in avisos)]))
    if a.aplicar:
        conhecidos = {i for vs, _p, _i in tabela.values() for v in vs for i, _q in ler_cre(eet.recurso(v, "cre"))["itens"].values()}
        SAIDA.write_text(tpa(tabela, conhecidos), encoding="utf-8")
        print(f"escrito: {SAIDA.relative_to(RAIZ)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
