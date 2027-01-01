#!/usr/bin/env python3
"""juiz_racas.py - P304: diz que raca ou sub-raca e dominada por outra (so le o jogo).

Dominada = a outra e igual ou melhor em TUDO o que a raca muda, e melhor em algo. Dentro da mesma raca, ninguem teria motivo para escolher a dominada.
Tudo sai dos arquivos do jogo: abracead/abracerq (atributos), skillrac (ladrao), racethac (armas), savecndh/savecng (salvamento), textos das racas (infravisao, encantamento),
magia de cada sub-raca, m_uvracd.lua e magias UVR/UVT (nove racas novas).
LIMITES: compara a raca, nao a dupla raca e classe (o juiz de classes e outro); poder diferente nao domina poder diferente, a decisao ali e de leitura; o que so vale para ladrao
conta como qualquer outra vantagem, e --sem-ladrao mostra quem fica dominada para quem nao e ladrao. E leitura, nao partida.
Uso: python3 juiz_racas.py JOGO [--sem-ladrao] [--md ARQUIVO]      sai 1 se ha dominada dentro da propria raca
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enxuga_pacotes  # noqa: E402

ATR = ["Força", "Destreza", "Constituição", "Inteligência", "Sabedoria", "Carisma"]
OP_ATR = {44: 0, 15: 1, 10: 2, 19: 3, 49: 4, 6: 5}
LADRAO = {92: "furtar bolsos", 90: "abrir fechaduras", 91: "achar armadilhas", 59: "mover-se em silêncio", 275: "esconder-se", 276: "detectar ilusões", 277: "armar armadilhas"}
COL_LADRAO = dict(zip(("PICK_POCKETS", "OPEN_LOCKS", "FIND_TRAPS", "MOVE_SILENTLY", "HIDE_IN_SHADOWS", "DETECT_ILLUSION", "SET_TRAPS"), LADRAO.values()))
ELEMENTO = {27: "ácido", 28: "frio", 29: "eletricidade", 30: "fogo"}
SOMA = {18: "vida no nível 1", 166: "resistência à magia", 108: "reputação", 63: "visão no escuro", 69: "indetectável", 233: "perícia com machado"}
# numero da raca na tela: (linha das tabelas, texto da raca, nome)
BASE = {1: ("HUMAN", 9550, "Humano"), 2: ("ELF", 9552, "Elfo"), 3: ("HALF_ELF", 9555, "Meio-elfo"), 4: ("DWARF", 9551, "Anão"), 5: ("HALFLING", 9554, "Halfling"), 6: ("GNOME", 9553, "Gnomo"),
        7: ("HALFORC", 53191, "Meio-orc")}
CALADO = {7, 72, 142, 318, 321, 328}
SO_LADRAO = {f"ladrão: {x}" for x in LADRAO.values()} | {"poder SPCL412", "ladrão: no escuro do subterrâneo"}


def aplicar(olhos, ajuste, efeitos):
    """Soma os efeitos de uma magia de raca. Efeito sem regra derruba: melhor parar do que julgar pela metade."""
    def mais(k, v):
        olhos[k] = olhos.get(k, 0) + v
    for op, p1, p2, res, esp in efeitos:
        if op in OP_ATR:
            ajuste[OP_ATR[op]] += p1
        elif op in LADRAO:
            mais(f"ladrão: {LADRAO[op]}", p1)
        elif op in ELEMENTO:
            mais(f"resistência a {ELEMENTO[op]}", p1)
        elif op in SOMA:
            mais(SOMA[op], p1 or 1)
        elif op == 278:
            mais("acerto pelo tamanho", p1)
        elif op == 0 and p2 == 0:  # soma (tamanho, couro do kobold); o 16 e a armadura natural do livro
            mais("armadura", p1)
        elif op == 0:
            mais("CA contra projéteis" if p2 == 2 else "CA natural", p1 if p2 == 2 else 10 - p1)
        elif op == 126 and p2 == 5:
            mais("passo", p1 - 100)
        elif op == 37:
            mais("salvamento contra magias", p1)
        elif op == 325:
            for s in ("morte", "varinhas", "magias", "sopro", "transformação"):
                mais(f"salvamento contra {s}", p1)
        elif op == 101:
            olhos["imune a labirinto" if p2 == 213 else "imune a paralisia"] = 1
        elif op == 23:  # do minotauro; nao fere nem protege: fica na tabela, fora da forca
            mais("moral", p1)
        elif op == 104:
            olhos["experiência"] = p1
        elif op == 171 or op == 326 and res == "UVRPORC":  # o vigor do orc vem por um feitico que o roteiro devolve no descanso (P374)
            mais(f"poder {res}", 1)
        elif op == 178:
            mais(f"acerto contra tipo {p1}", esp)
        elif op == 219:
            olhos["CA contra gigantes"] = 2  # o motor da sempre 2, seja qual for o numero escrito (medido pela EET em provar_inimigos_raca.py)
        elif op == 272 and res == "SRDBLIND":
            mais("sob o sol", -2)  # acerto e salvamento
        elif op == 272 and res == "SRSVSHD":
            mais("ladrão: no escuro do subterrâneo", 10)
        elif op == 272 and res == "UVSVRM":
            mais("resistência à magia por nível", 30)
        elif op not in CALADO:
            raise ValueError(f"efeito {op} ({p1}, {p2}, {res}) sem regra")


def notas(olhos, minimo, maximo, ajuste, corta_depois):
    """Valor final de cada atributo para cada nota rolada de 3 a 18: assim o limite da raca entra na conta."""
    for i, nome in enumerate(ATR):
        for n in range(3, 19):
            olhos[f"{nome} com {n}"] = max(minimo[i], min(maximo[i], n + ajuste[i])) if corta_depois else max(minimo[i], min(maximo[i], n)) + ajuste[i]


def vence(a, b, fora=()):
    """Olhos em que a passa b, se a domina b; senao None."""
    chaves = (a.keys() | b.keys()) - set(fora)
    if any(a.get(k, 0) < b.get(k, 0) for k in chaves):
        return None
    return sorted(k for k in chaves if a.get(k, 0) > b.get(k, 0)) or None


def julgar(racas, fora=()):
    """[(dominada, dominante, olhos, mesma raca)]"""
    return [(b, a, v, racas[a][0] == racas[b][0]) for b in racas for a in racas if a != b and (v := vence(racas[a][1], racas[b][1], fora))]


def cru(olhos, ajuste, minimo, maximo):
    """os tracos sem as 96 notas roladas: ajuste e faixa de cada atributo, numa linha cada"""
    return {k: v for k, v in olhos.items() if not k.startswith("classe ")} | {n: v for n, v in zip(ATR, ajuste) if v} | {f"faixa de {n}": f"{a} a {b}" for n, a, b in zip(ATR, minimo, maximo)}


def blocos(lua):
    """um pedaco de texto por raca nova; cada um vai ate o comeco do seguinte (31/12: procurar o fim engolia a pixie com o ogro mago, e ninguem a julgava)"""
    return re.split(r"(?=\{ corpo = )", lua)[1:]


def ler_jogo(jogo, tracos=None):
    """{nome: (raca, olhos)} de tudo o que a criacao de personagem oferece. Com um dicionario em tracos, poe nele {raca ou sub-raca: {traco: valor}}, cada camada so com o que ela mesma da"""
    tracos = {} if tracos is None else tracos
    import auditar_subracas as aud
    import medir_classes as mc
    m = mc.Medidor(str(jogo))
    leitor, tab = m.l, {t: m.tab(t) for t in ("abracead", "abracerq", "skillrac", "racethac", "savecndh", "savecng", "clsrcreq")}
    lua = leitor.ler("m_zzsubr", "lua") or next(p for p in (jogo / "override").iterdir() if p.name.lower() == "m_zzsubr.lua").read_bytes()
    lua = lua.decode("utf-8", "replace")
    pode = lambda linha: {c for c, v in tab["clsrcreq"].items() if v.get(linha) == "1"}  # noqa: E731  quem manda na tela e na classe dupla; a abclasrq so pede nota
    saida = {}
    for n, (linha, texto, nome) in BASE.items():
        olhos = {"experiência": 100}
        t = leitor.txt(texto)
        olhos["visão no escuro"] = int("Infravis" in t)
        if (p := re.search(r"(\d+)% de resistência a magias de encantamento", t)):
            olhos["resistência a encantamento e sono"] = int(p[1])
        for col, k in COL_LADRAO.items():
            olhos[f"ladrão: {k}"] = int(tab["skillrac"][linha][col])
        for v in tab["racethac"].values():
            if linha in v and int(v[linha]):
                olhos[f"acerto com {v['LABEL'].lower()}"] = int(v[linha])
        con = {"DWARF": "savecndh", "HALFLING": "savecndh", "GNOME": "savecng"}.get(linha)
        for s, k in (("DEATH", "morte"), ("WANDS", "varinhas"), ("SPELL", "magias")) if con else ():
            olhos[f"salvamento contra {k}"] = int(tab[con][s]["18"])
        olhos |= {f"classe {c}": 1 for c in pode(linha) & set(CLASSES.values())}
        if "DUALCLASS" in pode(linha):
            olhos["dupla classe"] = 1
        r = tab["abracerq"][linha]
        minimo, maximo = ([int(r[f"{m}_{a}"]) for a in ("STR", "DEX", "CON", "INT", "WIS", "CHR")] for m in ("MIN", "MAX"))
        base = [int(tab["abracead"][linha][f"MOD_{a}"]) for a in ("STR", "DEX", "CON", "INT", "WIS", "CHR")]
        tracos[nome] = {k: v for k, v in cru(olhos, base, minimo, maximo).items() if v and (k, v) != ("experiência", 100)}
        trecho = re.search(rf"if race == {n} then(.*?)\bend\b", lua, re.S)[1]
        for rotulo, sub in re.findall(r"\{(\d+), \d+, (\d+)\}", trecho):
            o, aj, so, so_aj = dict(olhos), list(base), {}, [0] * 6
            if int(sub) != 10:
                efs = list(aud.efeitos(leitor.ler(("sr_" if int(sub) < 12 else "uvs_") + aud.ARQ[int(sub)], "spl")))
                efs += [e for x in enxuga_pacotes.partes(jogo).get(("sr_" if int(sub) < 12 else "uvs_") + aud.ARQ[int(sub)], ()) for e in aud.efeitos(leitor.ler(x, "spl"))]  # P390: um pacote por traco
                aplicar(o, aj, efs)
                aplicar(so, so_aj, efs)
                tracos[f"{nome}: {leitor.txt(int(rotulo)).strip()}"] = so | {a: v for a, v in zip(ATR, so_aj) if v}
            elif linha == "HUMAN" and (b := leitor.ler("uvhumano", "spl")):  # o bonus do 2460, so de quem nao tem sub-raca
                aplicar(o, aj, aud.efeitos(b))
                tracos[nome]["experiência"] = o["experiência"]
            notas(o, minimo, maximo, aj, False)
            saida[f"{nome}: {leitor.txt(int(rotulo)).strip()}"] = (nome, o)
    novas = leitor.ler("m_uvracd", "lua") or next(p for p in (jogo / "override").iterdir() if p.name.lower() == "m_uvracd.lua").read_bytes()
    for bloco in blocos(novas.decode("utf-8", "replace")):
        num = lambda c: [int(x) for x in re.search(rf"{c} = \{{([^}}]*)\}}", bloco)[1].split(",")]
        nome = leitor.txt(int(re.search(r"nome = (\d+)", bloco)[1])).strip()
        t, o, aj = leitor.txt(int(re.search(r"desc = (\d+)", bloco)[1])), {"experiência": 100}, num("ajuste")
        for col, k in COL_LADRAO.items():
            o[f"ladrão: {k}"] = int(tab["skillrac"]["HUMAN"][col])
        for c in ("magia", "ladrao"):
            if (m := re.search(rf"{c} = '(\w+)'", bloco)):
                aplicar(o, aj, aud.efeitos(leitor.ler(m[1].lower(), "spl")))
        for x in re.findall(r"'(\w+)'", (re.search(r"tracos = \{([^}]*)\}", bloco) or ["", ""])[1]):  # P390: um pacote por traco
            aplicar(o, aj, aud.efeitos(leitor.ler(x.lower(), "spl")))
        if "a céu aberto durante o dia" in t:
            o["sob o sol"] = -1
        if (m := re.search(r"Poderes(?: de oni)?: (?:usa )?(.*)", t)):
            o |= {f"poder {x.strip()}": 1 for x in re.split(r"[;,] (?=[A-Z])", m[1])}
        if "leal = true" in bloco:
            o["tendência livre"] = -1
        tracos[nome] = {k: v for k, v in cru(o, aj, num("min"), num("max")).items() if v and (k, v) != ("experiência", 100)}
        o |= {f"classe {CLASSES[int(c)]}": 1 for c in re.findall(r"\[(\d+)\] = true", bloco)}
        notas(o, num("min"), num("max"), aj, True)
        saida[nome] = (nome, o)
    return saida


# numero de CLASS.IDS: nome na tabela
CLASSES = {1: "MAGE", 2: "FIGHTER", 3: "CLERIC", 4: "THIEF", 5: "BARD", 6: "PALADIN", 7: "FIGHTER_MAGE", 8: "FIGHTER_CLERIC", 9: "FIGHTER_THIEF", 10: "FIGHTER_MAGE_THIEF", 11: "DRUID", 12: "RANGER",
           13: "MAGE_THIEF", 14: "CLERIC_MAGE", 15: "CLERIC_THIEF", 16: "FIGHTER_DRUID", 17: "FIGHTER_MAGE_CLERIC", 18: "CLERIC_RANGER", 19: "SORCERER", 20: "MONK", 21: "SHAMAN"}


def resumo(olhos):
    """Junta as dezesseis notas de cada atributo numa palavra so"""
    return ", ".join(dict.fromkeys(re.sub(r" com \d+$", "", x) for x in olhos))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo", type=Path)
    p.add_argument("--sem-ladrao", action="store_true")
    p.add_argument("--md", type=Path)
    o = p.parse_args(argv)
    racas = ler_jogo(o.jogo)
    achados = julgar(racas, SO_LADRAO if o.sem_ladrao else ())
    linhas = [f"- {'NA PRÓPRIA RAÇA' if mesma else 'entre raças'}: **{b}** perde para **{a}** em {resumo(v)}, e não ganha em nada" for b, a, v, mesma in sorted(achados, key=lambda x: not x[3])]
    dentro = sum(x[3] for x in achados)
    fim = f"{len(racas)} escolhas de raça; {dentro} dominada(s) dentro da própria raça, {len(achados) - dentro} entre raças diferentes"
    print(*linhas, fim, sep="\n")
    if o.md:
        o.md.write_text("\n".join(["# Raças dominadas (P304)\n", f"Gerado por `juiz_racas.py`{' --sem-ladrao' if o.sem_ladrao else ''}. {fim}.\n", *linhas]) + "\n", encoding="utf-8")
    return int(dentro > 0)


if __name__ == "__main__":
    sys.exit(main())
