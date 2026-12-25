#!/usr/bin/env python3
"""itens_gigantes.py - P122: todo item visivel que parece grande demais tem decisao escrita? (so le o jogo)

Candidato = item que aparece no corpo e cujo nome ou texto fala em gigante, enorme, imenso, ettin, ogro..., ou que exige Forca 18 e tira algo de quem usa.
A decisao (sim com escala, ou nao com motivo) mora em docs/itens-gigantes.json; a tabela, em docs/ITENS-GIGANTES.md.
Uso: python3 ferramentas/itens_gigantes.py JOGO [--md docs/ITENS-GIGANTES.md]     saida 1 = candidato sem decisao, item decidido duas vezes ou que nao existe
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as a  # noqa: E402
import cobertura_bonecos as cob  # noqa: E402

DECISOES = Path(__file__).resolve().parent.parent / "docs/itens-gigantes.json"
PALAVRA = re.compile(r"\b(gigant\w*|enorme\w*|imens\w*|colossal|colossais|descomunal\w*|desproporciona\w*|ettin|ogro\w*|minotauro\w*|muito grande|grande demais|pesad[ao] demais"
                     r"|muito maior do que a maioria|tamanho de (?:um|uma))", re.I)
PIORA = {0: "CA", 1: "ataques", 54: "ataque", 15: "Destreza", 44: "Força", 278: "ataque", 73: "dano", 10: "Constituição", 176: "velocidade", 126: "velocidade", 190: "rapidez", 284: "ataque", 285: "mão esquerda"}


def candidatos(jogo):
    """{item: (nome, letras do boneco, Forca, peso, palavras, penalidades)}"""
    x, j, out = a.Auditoria(jogo), cob.Jogo(jogo, str(Path(__file__).resolve().parent)), {}
    for n in sorted(j.nomes(cob.ITM)):
        b = j.pega(n, cob.ITM)
        letras = b[0x22:0x24].decode("latin1").strip("\0 ") if b[:8] == b"ITM V1  " else ""
        if not letras or not struct.unpack_from("<I", b, 0x18)[0] & 4:
            continue
        t = lambda o: x.texto(struct.unpack_from("<I", b, o)[0]) or ""  # noqa: B023,E731
        nome = t(0xC) or t(8)
        o, (k, q) = struct.unpack_from("<I", b, 0x6A)[0], struct.unpack_from("<HH", b, 0x6E)
        pior = []
        for z in range(o + 48 * k, o + 48 * (k + q), 48):
            op, _, _, p1, _ = struct.unpack_from("<HBBiI", b, z)
            if op in PIORA and p1 < 0:
                pior.append(f"{PIORA[op]} {p1}")
        fala = sorted({y.lower() for y in PALAVRA.findall(nome + " " + t(0x54).split("ESTATÍSTICAS")[0])})
        if fala or pior and b[0x26] >= 18:
            out[n] = (nome, letras, b[0x26], struct.unpack_from("<I", b, 0x4C)[0], fala, sorted(set(pior)))
    return out


def problemas(cand, d):
    nao = [n for v in d["nao"].values() for n in v]
    todos = [*d["sim"], *nao]
    return ([f"sem decisao: {n} ({cand[n][0]}): {', '.join(cand[n][4] + cand[n][5])}" for n in cand if n not in todos]
            + [f"decidido duas vezes: {n}" for n in sorted({n for n in todos if todos.count(n) > 1})])


def tabela(cand, d, j):
    t = ["# Itens gigantes (P122)", "", "Gerado por `ferramentas/itens_gigantes.py --md`; as decisões moram em `docs/itens-gigantes.json`. Não editar à mão.",
         "A escala medida vem do peso do item contra o comum do tipo (raiz cúbica, de 1,15 a 1,6); onde o peso é comum, é escolha nossa, e a linha diz. As penalidades são as do jogo e não mudam.",
         "O ícone da mochila não cresce: o de 64 por 64 já enche a casa. Na figura do inventário o motor só pinta 128 por 160 pontos: a arma que passaria disso cresce até a borda e dali em diante engorda sem alongar, para a ponta aparecer inteira (25/12).", "",
         f"## Sim: {len(d['sim'])}", "", "| Item | Nome | Boneco | Escala | Por quê | Grupo |", "|---|---|---|---|---|---|"]
    t += [f"| {n} | {j[n][0]} | {j[n][1]} | {e} | {p} | {g} |" for n, (g, e, p) in sorted(d["sim"].items(), key=lambda z: (-z[1][1], z[0]))]
    t += ["", f"## Não: {sum(map(len, d['nao'].values()))}", "", "| Motivo | Itens |", "|---|---|"]
    t += [f"| {m} | {', '.join(f'{n} ({j[n][0]})' for n in v)} |" for m, v in d["nao"].items()]
    return "\n".join(t) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    o = ap.parse_args(argv)
    d, cand = json.loads(DECISOES.read_text(encoding="utf-8")), candidatos(o.jogo)
    x, dados = a.Auditoria(o.jogo), dict(cand)
    ruim = problemas(cand, d)
    for n in [*d["sim"], *(n for v in d["nao"].values() for n in v)]:
        if n not in dados:
            if not x.tem(n, a.ITM):
                ruim.append(f"nao existe no jogo: {n}")
                continue
            b = x.k.pega(n, a.ITM)
            nome = x.texto(struct.unpack_from("<I", b, 0xC)[0]) or x.texto(struct.unpack_from("<I", b, 8)[0]) or ""
            dados[n] = (nome, b[0x22:0x24].decode("latin1").strip("\0 "), b[0x26], 0, [], [])
    print(f"{len(cand)} candidatos: {len(d['sim'])} sim, {sum(map(len, d['nao'].values()))} nao; {len(ruim)} problema(s)", *ruim, sep="\n")
    if o.md and not any("nao existe" in r for r in ruim):
        o.md.write_text(tabela(cand, d, dados), encoding="utf-8")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
