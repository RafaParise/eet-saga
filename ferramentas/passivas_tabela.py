#!/usr/bin/env python3
"""passivas_tabela.py - P327: TODAS as pericias e passivas de cada classe e kit, lidas do jogo, com tres fiscais (so le; univo-core, 29/12/2026)

Pericia: thiefscl.2da, conhecimento (lore), golpe pelas costas, armadilhas armadas. Passiva: todo AP_ da CLAB da classe ou kit, com nivel e efeito.
Fiscais: "vazia" = passiva sem efeito nenhum alem de aparencia e marcador; "repetida" = duas passivas do mesmo kit com os mesmos numeros no mesmo nivel;
"texto" = bonus fixo que a descricao da classe ou kit nao cita (o numero nao aparece nela). Motivo aceito: docs/passivas-motivos.json, {"KIT recurso fiscal": "motivo"}.
Uso: python3 ferramentas/passivas_tabela.py JOGO [--md SAIDA] [--motivos ARQ]     Saida 0 = tudo certo ou com motivo; 1 = ha o que olhar; 2 = nao leu
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import habilidades_originais as h  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

EET = Path(__file__).resolve().parents[1]
MAE = {1: "MAGE", 2: "FIGHTER", 3: "CLERIC", 4: "THIEF", 5: "BARD", 6: "PALADIN", 11: "DRUID", 12: "RANGER", 19: "SORCERER", 20: "MONK", 21: "SHAMAN"}  # CLASS.IDS
PERICIAS = {"PICK_POCKETS": "Bater Carteiras", "OPEN_LOCKS": "Abrir Fechaduras", "FIND_TRAPS": "Achar Armadilhas", "MOVE_SILENTLY": "Mover-se em Silêncio",
            "HIDE_IN_SHADOWS": "Esconder-se nas Sombras", "DETECT_ILLUSION": "Detectar Ilusões", "SET_TRAPS": "Armar Armadilhas"}
NOMES = {0: "classe de armadura", 1: "ataques por rodada", 5: "encanto", 6: "Carisma", 10: "Constituição", 12: "dano", 15: "Destreza", 16: "pressa", 17: "cura", 18: "vida máxima", 19: "Inteligência",
         20: "invisível", 21: "conhecimento", 23: "moral", 24: "medo", 25: "veneno", 27: "resistência a ácido", 28: "resistência a frio", 29: "resistência a eletricidade", 30: "resistência a fogo",
         31: "resistência a dano mágico", 33: "salvamento contra morte", 34: "salvamento contra varinhas", 35: "salvamento contra petrificação", 36: "salvamento contra sopro",
         37: "salvamento contra feitiços", 39: "sono", 40: "lentidão", 44: "Força", 49: "Sabedoria", 54: "TAC0 de base", 59: "Mover-se em Silêncio", 73: "dano com arma", 78: "doença", 84: "resistência a fogo mágico",
         85: "resistência a frio mágico", 86: "resistência a corte", 87: "resistência a contusão", 88: "resistência a perfuração", 89: "resistência a projéteis", 90: "Abrir Fechaduras",
         91: "Achar Armadilhas", 92: "Bater Carteiras", 93: "fadiga", 98: "regeneração", 101: "imune ao efeito", 106: "ponto de fuga", 109: "paralisia", 120: "imune a arma de encanto até", 122: "ganha item",
         126: "velocidade", 144: "tira botão", 146: "lança", 161: "tira o medo", 166: "resistência à magia", 167: "acerto à distância", 171: "ganha poder", 173: "resistência a veneno", 175: "imobilização",
         176: "velocidade", 177: "por alvo", 185: "imobilização", 190: "fator de velocidade da arma", 206: "imune à magia", 216: "perda de nível", 248: "no golpe corpo a corpo", 249: "no golpe à distância", 251: "troca a canção",
         263: "multiplicador do golpe pelas costas", 272: "a cada período", 275: "Esconder-se nas Sombras", 276: "Detectar Ilusões", 277: "Armar Armadilhas", 278: "acerto",
         286: "dano à distância", 323: "nível de expulsar mortos-vivos"}
# bonus de numero fixo, que a descricao tem de contar; o resto (imunidade, botao, item) nao tem numero
COM_NUMERO = {0, 10, 21, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 44, 59, 73, 84, 85, 86, 87, 88, 89, 92, 166, 167, 173, 263, 275, 276, 277, 278, 286}
EVASAO = 252  # estado EVASION: quem o consulta e a linha 63 da splprot.2da (EVASIONCHECK), em 151 feiticos em 29/12/2026
MARCA = h.VISUAL | h.TECNICO - {171, 206}  # dar poder e ficar imune a uma magia sao regra; tirar efeito velho e por marcador nao


def efeitos(l, nome):
    """[(nivel minimo, [efeitos])] por forma da passiva, os globais em todas; None = o arquivo nao existe"""
    d = l.ler(nome, "spl")
    if not d:
        return None
    m = h.magia(d)
    return [(n, m["globais"] + x) for n, _, x in m["niveis"]] or [(1, m["globais"])]


def no_nivel(formas, n):
    """os efeitos da forma que vale no nivel n"""
    return next((e for minimo, e in reversed(formas or []) if minimo <= n), formas[0][1] if formas else [])


def util(e, lidos=frozenset()):
    return e["op"] not in MARCA or e["op"] == 328 and (e["p2"] == EVASAO or e["p2"] in lidos)


def estados_lidos(l):
    """os estados que algum feitico pergunta (318, 324 ou 326 com uma linha SPLSTATE da splprot): quem poe um deles faz efeito pela mao desse feitico (o terreno predileto dos patrulheiros)"""
    linha = {}
    for i, x in enumerate((l.ler("splprot", "2da") or b"").decode("latin1").splitlines()[3:]):
        y = x.split()
        if len(y) > 3 and y[1].lower() in ("0x112", "0x103", "0x104"):
            linha[i] = y[1].lower(), y[2], y[3]

    def de(n, p1, fundo=0):
        k = linha.get(n)
        if not k or fundo > 4:
            return set()
        if k[0] == "0x112":
            return {p1 if k[1] in ("-1", "*") else int(k[1], 0)}
        return {e for z in k[1:] if z.isdigit() for e in de(int(z), p1, fundo + 1)}  # 0x103 e 0x104 juntam duas linhas

    out = set()
    for n in l.nomes("spl"):
        for _, efs in efeitos(l, n) or []:
            for e in efs:
                if e["op"] in (318, 324, 326):
                    out |= de(e["p2"], e["p1"])
    return out


def regra(e):
    return e["op"], e["p1"], e["p2"], e["rec"], e["esp"]


def diz(e):
    """o efeito em portugues, com o numero"""
    n, op = NOMES.get(e["op"], f"efeito {e['op']}"), e["op"]
    if op in (101,):
        return f"{n} {e['p2']} ({NOMES.get(e['p2'], 'sem nome aqui')})"
    if op == 328:
        return "evasão" if e["p2"] == EVASAO else f"estado {e['p2']}, que outro feitiço consulta"
    if op in (120,):
        return f"{n} +{e['p1']}"
    if op == 326:  # p1 e o valor comparado (-2147483648 = mascara de kit), nao um bonus
        return f"lança `{e['rec']}` em quem passa na pergunta {e['p2']} da splprot"
    if op in (122, 146, 171, 177, 206, 248, 249, 251, 272):
        return f"{n} `{e['rec']}`" if e["rec"] else n
    if op == 176 or op == 126:
        return f"{n} {'+' if e['p2'] == 0 else '= ' if e['p2'] == 1 else ''}{e['p1']}{'%' if e['p2'] == 2 else ''}"
    if op in (24, 144, 161, 20):
        return n
    return f"{n} {'= ' + str(e['p1']) if e['p2'] == 1 and op not in (0,) else format(e['p1'], '+d')}{'%' if e['p2'] == 2 and op not in (0,) else ''}"


def niveis(ns):
    if len(ns) > 2 and ns[1] != ns[0] and len({b - a for a, b in zip(ns, ns[1:])}) == 1:
        p = ns[1] - ns[0]
        return f"{ns[0]} a {ns[-1]}, {'todo nível' if p == 1 else f'a cada {p}'}"
    c = collections.Counter(ns)
    if any(q > 1 for q in c.values()) and len(c) > 1 and sorted(c) == list(range(min(c), max(c) + 1)):
        return f"{min(c)} a {max(c)}, todo nível" + "".join(f"; {q} vezes no {n}" for n, q in sorted(c.items()) if q > 1)
    return ", ".join(f"{n} ({q} vezes)" if q > 1 else str(n) for n, q in sorted(c.items()))


def descricao(l, linha):
    """a descricao do kit: a coluna HELP da kitlist.2da"""
    return (l.txt(int(linha[4])) or "") if len(linha) > 4 and linha[4].lstrip("-").isdigit() else ""


def descricoes(l):
    """{KIT ou CLASSE: texto}; a classe sem kit vem da clastext.2da"""
    out = {x[1].upper(): descricao(l, x) for x in h.linhas(l.ler("kitlist", "2da"))[1:] if len(x) > 5}
    for x in h.linhas(l.ler("clastext", "2da"))[1:]:
        if x[0].upper() not in out and len(x) > 4 and x[4].lstrip("-").isdigit():
            out[x[0].upper()] = l.txt(int(x[4])) or ""
    return out


def conta(n, texto):
    return re.search(rf"(?<!\d){abs(n)}(?!\d)", texto) is not None


def por_nivel(e, ns, texto):
    """"+1 de Conhecimento por nível, do 5 em diante": o numero tem de ser o da conta em cada nivel desta passiva"""
    for q, nome, k in re.findall(r"\+(\d+) de ([^.+]+?) por nível, do (\d+) em diante", texto):
        if nome.lower() == NOMES.get(e["op"], "").lower() and all(n >= int(k) and e["p1"] == int(q) * (n - int(k) + 1) for n in ns):
            return True
    return False


def citado(e, ns, somas, texto):
    """a descricao conta o bonus: pelo passo, pelo total da passiva, pelo total de todas as passivas do kit, pela conta por nivel; 100% vale como "imune" """
    if por_nivel(e, ns, texto):
        return True
    if e["p1"] >= 100 and re.search(r"(?i)\bimun|\binvulner", texto):
        return True
    return any(conta(n, texto) for n in {e["p1"], e["p1"] * len(ns), somas[e["op"]]})


def tabela_por_nome(b):
    """2da -> {linha: {coluna: valor}}"""
    x = h.linhas(b)
    return {y[0].upper(): dict(zip((c.upper() for c in x[0]), y[1:])) for y in x[1:]} if x else {}


def levantar(l):
    """{KIT: {'clab', 'pericias': [..], 'passivas': [(recurso, niveis, [efeitos])], 'olhar': [(recurso, fiscal, detalhe)]}}"""
    mae = {x[1].upper(): MAE.get(int(x[8])) for x in h.linhas(l.ler("kitlist", "2da"))[1:] if len(x) > 8 and x[8].isdigit()}
    ladrao = tabela_por_nome(l.ler("thiefscl", "2da"))
    textos, out, lidos = descricoes(l), {}, estados_lidos(l)
    kits = h.kits(l.ler("kitlist", "2da"))
    todos = {**{v: k for k, v in h.CLASSES.items() if k not in kits.values()}, **kits}  # a clabso01 e so do Discipulo do Dragao: o feiticeiro comum nao tem tabela
    for kit, clab in sorted(todos.items()):
        b = l.ler(clab, "2da")
        x = out[kit] = {"clab": clab, "pericias": [n for c, n in PERICIAS.items() if ladrao.get(c, {}).get(kit, "0") != "0"], "passivas": [], "olhar": []}
        if not b:
            x["olhar"].append((clab, "vazia", "a tabela de poderes nao existe"))
            continue
        vistas, somas = {}, collections.Counter()
        for (tipo, rec), ns in h.poderes(b).items():
            f = efeitos(l, rec) if tipo == "AP" else None
            for n in ns if f else []:
                for e in no_nivel(f, n):
                    somas[e["op"]] += e["p1"]
        for (tipo, rec), ns in sorted(h.poderes(b).items(), key=lambda p: (p[1][0], p[0])):
            if tipo != "AP":
                continue
            formas = efeitos(l, rec)
            efs = no_nivel(formas, ns[0]) if formas else None
            uteis = [e for e in efs or [] if util(e, lidos)]
            alto = [e for e in no_nivel(formas, ns[-1]) if util(e, lidos)]
            muda = list(map(regra, alto)) != list(map(regra, uteis))  # a forma do nivel mais alto: o monge vai de +9 a -6 contra projeteis
            x["passivas"].append((rec, ns, uteis, alto if muda else []))
            if efs is None or not uteis:
                x["olhar"].append((rec, "vazia", "o arquivo nao existe" if efs is None else "so aparencia ou marcador: " + ", ".join(sorted({str(e["op"]) for e in efs})) or "sem efeito"))
                continue
            chave = tuple(sorted(map(regra, uteis))), tuple(ns)
            if chave in vistas:
                x["olhar"].append((rec, "repetida", f"os mesmos numeros de {vistas[chave]}"))
            vistas[chave] = rec
            t = "\n".join(filter(None, (textos.get(kit), textos.get(mae.get(kit)))))  # o texto do kit nao repete o da classe
            fora = sorted({diz(e) for e in ([] if muda else uteis) if e["op"] in COM_NUMERO and e["p1"] and not citado(e, ns, somas, t)})
            if fora:
                x["olhar"].append((rec, "texto", ("a descricao nao cita: " if t else "sem descricao: ") + "; ".join(fora)))
    return out


def motivo(motivos, kit, rec, fiscal):
    """* no lugar do kit = vale para todos"""
    return motivos.get(f"{kit} {rec} {fiscal}") or motivos.get(f"* {rec} {fiscal}")


def markdown(m, motivos):
    y = ["# Perícias e passivas de cada classe e kit, lidas do jogo (P327)", "",
         "Gerado por `python3 ferramentas/passivas_tabela.py JOGO --md docs/PASSIVAS-TABELA.md`; não editar à mão. A regra de cada perícia e o que o livro diz: `PERICIAS-E-PASSIVAS.md` e `FICHAS-CLASSES.md`.", "",
         f"{len(m)} classes e kits, {len({r for x in m.values() for r, *_ in x['passivas']})} passivas distintas.", ""]
    for kit, x in m.items():
        y += [f"## {kit} (`{x['clab']}`)", "", "Perícias: " + (", ".join(x["pericias"]) or "nenhuma de ladrão") + ".", ""]
        if x["passivas"]:
            y += ["| Passiva | Níveis | O que faz | A olhar |", "|---|---|---|---|"]
        olhar = collections.defaultdict(list)
        for r, f, d in x["olhar"]:
            olhar[r].append(f"{f}: {d}" + (f" (aceito: {motivo(motivos, kit, r, f)})" if motivo(motivos, kit, r, f) else ""))
        y += [f"| `{r}` | {niveis(ns)} | {'; '.join(dict.fromkeys(map(diz, e))) or 'nada'}{f" (no nível {ns[-1]}: {'; '.join(dict.fromkeys(map(diz, z)))})" if z else ''} | {'; '.join(olhar[r])} |" for r, ns, e, z in x["passivas"]] + [""]
    return "\n".join(y)


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--md", type=Path)
    a.add_argument("--motivos", type=Path, default=EET / "docs/passivas-motivos.json")
    a = a.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        print("nao e pasta de jogo:", a.jogo)
        return 2
    motivos = json.loads(a.motivos.read_text(encoding="utf-8")) if a.motivos.is_file() else {}
    m = levantar(Leitor(a.jogo))
    if a.md:
        a.md.write_text(markdown(m, motivos), encoding="utf-8")
    abertos = [(k, *o) for k, x in m.items() for o in x["olhar"] if not motivo(motivos, k, *o[:2])]
    c = collections.Counter(o[2] for o in abertos)
    print(f"{len(m)} classes e kits, {sum(len(x['passivas']) for x in m.values())} passivas; a olhar: {dict(c) or 0}")
    for o in abertos:
        print(" ", *o)
    return int(bool(abertos))


if __name__ == "__main__":
    sys.exit(main())
