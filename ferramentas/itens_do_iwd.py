#!/usr/bin/env python3
"""itens_do_iwd.py - P138 e P96: numeros dos itens do Icewind Dale iguais aos do jogo original comprado (IWD:EE).

O mod iwd1_eet traz uns 180 itens com velocidade, acerto, dano, peso ou Forca minima diferentes do IWD:EE, sem dizer por que; o texto do jogo e o nome do
arquivo dao razao ao original (M5D4SLAS batia 2d4). Copia do original SO esses campos, golpe a golpe; efeitos, icones, textos e quem usa ficam como estao.
Trava: so muda o campo que ainda tem o valor trazido pelo iwd1_eet; valor posto por outro mod e avisado e fica.
As armas que a criatura NAO larga (golem, remorhaz, lagarto) voltam tambem, SEMPRE junto do criaturas_originais.py (vida, CA e experiencia delas): so o dano faria um golem mais
forte que nos dois jogos. Decisao do Rafael, 24/12/2026: "voltar ao original por favor" (P149).
Uso: python3 ferramentas/itens_do_iwd.py JOGO [--aplicar | --desfazer | --conferir] [--iwd PASTA_DO_ORIGINAL] [--md ARQUIVO]
Saidas: 0 certo; 1 (--conferir) ha numero diferente do original. O que foi trocado fica guardado em JOGO/univo_itens_iwd/ para desfazer.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kits_saga import ORIGINAIS, PROJETO  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

COPIAS = {"cdgloom": "cynicis", "cdmyr": "myrloch", "cdxbowbm": "lxbowbm"}  # iwd1_eet/iu_iwd/iu_iwd.tph faz estes a partir daqueles
SEM_TRAVA = {"zzg7ts"}  # o iwdfixpack, dentro do iwd1_eet, muda a velocidade para 2; original, ingles e portugues dizem 6
# decisao nossa depois do original, com fonte em docs/ITENS-EM-EQUILIBRIO.md: item -> {(campo, golpe): valor}. O 2420 baixa este acerto de 4 para 2, o mesmo 2 do iwd1_eet, e a trava nao o ve
DECIDIDOS = {"uhxbw3b": {("Acerto", 0): 2}}
CABECA = {"Forca minima": (0x26, "<H"), "Peso": (0x4C, "<I")}
GOLPE = {"Velocidade": (0x12, "<B"), "Acerto": (0x14, "<h"), "Lados do dado": (0x16, "<B"), "Dados": (0x18, "<B"), "Dano somado": (0x1A, "<h")}


def campos(b):
    """{(nome, golpe ou None): (posicao, formato)} de um item V1"""
    oh, nh = struct.unpack_from("<IH", b, 0x64)
    return {(n, None): x for n, x in CABECA.items()} | {(n, i): (oh + 56 * i + p, f) for i in range(nh) for n, (p, f) in GOLPE.items()}


def item(b):
    return b[:8] == b"ITM V1  " and len(b) >= 0x72


def acertar(b, original, do_mod, trava=True, nossos=None):
    """(item certo, [(campo, golpe, tinha, original)], [os que outro mod, ou decisao nossa, mudou])"""
    if not (item(b) and item(original)) or campos(b).keys() != campos(original).keys():
        return b, [], []
    certo, mudou, alheio, mod = bytearray(b), [], [], campos(do_mod) if item(do_mod) else {}
    for c, (p, f) in campos(b).items():
        tem, quer = struct.unpack_from(f, b, p)[0], struct.unpack_from(f, original, campos(original)[c][0])[0]
        if tem == quer:
            continue
        if (nossos or {}).get(c) == tem or trava and (c not in mod or struct.unpack_from(mod[c][1], do_mod, mod[c][0])[0] != tem):
            alheio.append((*c, tem, quer))
            continue
        struct.pack_into(f, certo, p, quer)
        mudou.append((*c, tem, quer))
    return bytes(certo), mudou, alheio


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    g = ap.add_mutually_exclusive_group()
    for o in ("--aplicar", "--desfazer", "--conferir"):
        g.add_argument(o, action="store_true")
    ap.add_argument("--iwd", type=Path, default=PROJETO / ORIGINAIS["IWD1"])
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    guarda, over = a.jogo / "univo_itens_iwd", a.jogo / "override"
    if a.desfazer:
        n = 0
        for p in sorted(guarda.glob("*.[iI][tT][mM]")):
            shutil.copy2(p, over / p.name)
            p.unlink()
            n += 1
        for x in (guarda / "novos.txt").read_text().split() if (guarda / "novos.txt").is_file() else []:
            (over / x).unlink(missing_ok=True)
            n += 1
        shutil.rmtree(guarda, ignore_errors=True)
        print(f"{n} item(ns) de volta")
        return 0
    l, o = Leitor(a.jogo), Leitor(a.iwd)
    do_mod = {p.stem.lower(): p for p in (a.jogo / "iwd1_eet/items").rglob("*") if p.suffix.lower() == ".itm"}
    do_mod |= {n: do_mod[x] for n, x in COPIAS.items() if x in do_mod}
    linhas, outros, sem_golpe = [], [], []
    for nome in o.nomes("itm"):
        if nome not in do_mod:  # nao veio do Icewind Dale: o nome e de um item do Baldur's Gate
            continue
        b, q = l.ler(nome, "itm"), o.ler(nome, "itm")
        certo, mudou, alheio = acertar(b, q, do_mod[nome].read_bytes(), nome not in SEM_TRAVA, DECIDIDOS.get(nome))
        if item(b) and item(q) and campos(b).keys() != campos(q).keys():
            sem_golpe.append(nome)
        titulo = l.txt(struct.unpack_from("<i", b, 0xC)[0]) if item(b) else ""
        outros += [f"- {nome.upper()} {titulo}: {c}{'' if g is None else f' (golpe {g + 1})'}: {t}, original {v}" for c, g, t, v in alheio]
        if not mudou:
            continue
        linhas.append(f"| {nome.upper()} | {titulo} | " + "; ".join(f"{c}{'' if g is None else f' (golpe {g + 1})'} {t} -> {v}" for c, g, t, v in mudou) + " |")
        if a.aplicar:
            guarda.mkdir(exist_ok=True)
            p = l.over.get(f"{nome}.itm")
            if p:
                if not (guarda / p.name).exists():
                    shutil.copy2(p, guarda / p.name)
            else:
                p = over / f"{nome.upper()}.ITM"
                with (guarda / "novos.txt").open("a") as f:
                    f.write(p.name + "\n")
            p.write_bytes(certo)
    resumo = f"{len(linhas)} item(ns) do Icewind Dale {'acertados' if a.aplicar else 'com numero diferente do original'}; {len(outros)} campo(s) mudados por outro mod; {len(sem_golpe)} com outro numero de golpes (papel, gema e nota)"
    if a.md:
        a.md.write_text("# Itens do Icewind Dale contra o original (P138, P96)\n\nGerado por `ferramentas/itens_do_iwd.py`. Nao editar a mao.\n\n" + resumo +
                        "\n\n| item | nome | tinha -> original |\n|---|---|---|\n" + "\n".join(linhas) + "\n\n## Mudados por outro mod (ficam)\n" + "\n".join(outros or ["- nenhum"]) + "\n", encoding="utf-8")
    print(*(linhas if a.conferir or not a.md else []), *outros, resumo, sep="\n")
    return int(a.conferir and bool(linhas))


if __name__ == "__main__":
    sys.exit(main())
