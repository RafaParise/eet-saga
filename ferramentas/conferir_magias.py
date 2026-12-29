#!/usr/bin/env python3
"""conferir_magias.py - P37: toda magia de mago e de sacerdote dos jogos da saga esta ao alcance das classes? (so le o jogo; 24/12/2026)

Mago: ha pergaminho que a ensina (efeito 147), e o universo.py --conferir garante o pergaminho a venda nos sete jogos. Sacerdote: esta na faixa que o
motor da sozinho a cada nivel (SPPRn01 a n50). Uma magia com o MESMO nome ja alcancavel conta. O resto precisa de motivo em MOTIVOS.
Uso: python3 ferramentas/conferir_magias.py JOGO [--tabela docs/MAGIAS-POR-CLASSE.md]     saida 1 = magia sem dono e sem motivo
"""
import argparse
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, res  # noqa: E402

MOTIVOS = [(r"spwi(124|222|723)", "magia selvagem: o mago selvagem ja a conhece pelo kit"), (r"spwi59\d", "sub-escolha da Imunidade a Magia"),
           (r"spwi298", "sub-escolha de contingencia"), (r"spwi9(2\d|31)|sppr7(2\d|51)", "poder epico, escolhido ao subir de nivel (HLA)"),
           (r"spwi9(89|38)", "poder de criatura, fora dos livros: o Raio do jogador e a magia de 3o nivel"),
           (r"sppr260", "so por dominio, como no Icewind Dale 2 (componente 980)"), (r"sppr76[0-2]", "o clerigo recebe no nivel 14, pela tabela da classe (componente 975): a faixa do 7o circulo lotou")]


def nomeados(l, pasta):
    """poder de criatura que ganhou nome no 2230 E esta escondido na hidespl (coluna IS_HIDDEN): o mago nao o ve ao subir de nivel. Nomeado e a vista continua sem motivo, que e defeito"""
    f = Path(pasta) / "univo_eet/poderes/textos.json"
    if not f.exists():
        return set()
    fora = {x[0].lower() for x in map(str.split, l.ler("hidespl", "2da").decode("latin1").splitlines()[3:]) if len(x) > 1 and x[1] == "1"}
    return {n for n, x in json.loads(f.read_text(encoding="utf-8")).items() if "nome" in x.get("muda", [])} & fora


def magias(l):
    """{arquivo: (tipo 1 mago | 2 sacerdote, nivel, nome, proibicoes)}"""
    out = {}
    for n in l.nomes("spl"):
        d = l.ler(n, "spl")
        if d[:4] == b"SPL " and len(d) >= 0x72 and re.fullmatch(r"sp(wi[1-9]|pr[1-7])\d\d", n):
            nome = l.txt(struct.unpack_from("<i", d, 8)[0])
            if nome:
                out[n] = (struct.unpack_from("<H", d, 0x1C)[0], struct.unpack_from("<I", d, 0x34)[0], nome, struct.unpack_from("<I", d, 0x1E)[0])
    return out


def ensinadas(l):
    out = set()
    for n in l.nomes("itm"):
        d = l.ler(n, "itm")
        if len(d) < 0x72 or struct.unpack_from("<H", d, 0x1C)[0] != 11:
            continue
        o, q, fx = struct.unpack_from("<IHI", d, 0x64)
        for k in range(q):
            c, i = struct.unpack_from("<HH", d, o + 56 * k + 0x1E)
            out |= {res(d[fx + 48 * z + 0x14:fx + 48 * z + 0x1C]) for z in range(i, i + c) if struct.unpack_from("<H", d, fx + 48 * z)[0] == 147}
    return out


def levantar(m, ens, poder=()):
    """({mago: {arquivos}, sacerdote: ...}, [(arquivo, nome, motivo|None)] dos que ninguem alcanca)"""
    tem = {1: {n for n, x in m.items() if x[0] == 1 and n in ens},
           2: {n for n, x in m.items() if x[0] == 2 and re.fullmatch(r"sppr[1-7](0[1-9]|[1-4]\d|50)", n)}}
    nomes = {t: {m[n][2].lower() for n in v} for t, v in tem.items()}
    fora = [(n, x[2], "poder de criatura com nome (2230), escondido da escolha" if n in poder else next((t for r, t in MOTIVOS if re.fullmatch(r, n)), None)) for n, x in sorted(m.items())
            if x[0] in tem and n not in tem[x[0]] and x[2].lower() not in nomes[x[0]]]
    return tem, fora


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--tabela", type=Path)
    a = ap.parse_args(argv)
    l = Leitor(a.jogo)
    m = magias(l)
    tem, fora = levantar(m, ensinadas(l), nomeados(l, a.jogo))
    sem = [x for x in fora if x[2] is None]
    print(f"mago {len(tem[1])}, sacerdote {len(tem[2])}; fora com motivo {len(fora) - len(sem)}; sem motivo {len(sem)}: {sem[:8]}")
    if a.tabela:
        t = ["# Magias por classe na versão final (P37)", "", "Gerado por `ferramentas/conferir_magias.py`; não editar à mão. Magias de todos os jogos da saga.",
             "Mago, feiticeiro e bardo usam a lista arcana (o bardo até o 6º nível). Clérigo, druida, paladino, patrulheiro e xamã usam a divina.", ""]
        for tipo, titulo in ((1, "Arcanas"), (2, "Divinas")):
            t += [f"## {titulo}: {len(tem[tipo])}", ""]
            for nv in range(1, 10):
                xs = sorted((m[n][2] + ("" if tipo == 1 else " (só druida)" if m[n][3] & 1 << 30 and not m[n][3] & 1 << 31 else " (só clérigo)" if m[n][3] & 1 << 31 and not m[n][3] & 1 << 30 else ""))
                            for n in tem[tipo] if int(n[4]) == nv)
                if xs:
                    t += [f"**Nível {nv}** ({len(xs)}): " + "; ".join(xs) + ".", ""]
        t += ["## Fora das listas, com motivo", ""] + [f"- {nome}: {mot}." for _n, nome, mot in fora if mot]
        a.tabela.write_text("\n".join(t) + "\n", encoding="utf-8")
    return int(bool(sem))


if __name__ == "__main__":
    sys.exit(main())
