#!/usr/bin/env python3
"""save_na_versao_2.py VERSAO1 VERSAO2 - P423: um save feito na 1 pode abrir na 2? So le, ~30 s. Saida 1 = algo que o save guarda mudou de lugar ou sumiu.

O save guarda NUMERO de texto, kit, pericia, raca, animacao e estado, e NOME de item, magia, criatura, area, conversa e roteiro
(entrada-duet/FONTES-SAVE-ENTRE-VERSOES-DO-MOD.md, A e C). O conversor do EET_end nao serve: recusa jogo com TRA_EXPORTED no EET.flag
(EET_end.tp2, linha 922), e a nossa base tem a marca. Por isso a versao 2 so pode ACRESCENTAR.
Avisa, sem reprovar, o que muda mas nao chega a quem ja passou por la (area vista, loja aberta, mapa-mundi): isso so entra no save por roteiro.
Passar aqui nao prova o save: falta a partida.
"""
import os
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_tlk_eet as C  # noqa: E402

GUARDA_NOME = {"itm", "spl", "cre", "are", "dlg", "bcs", "sto", "eff", "bam", "bmp", "wav", "vvc", "pro"}  # o save cita pelo nome
SO_ONDE_NAO_FOI = {"are", "sto", "cre", "wmp"}  # o save leva a copia dele
IDS = ("animate", "class", "race", "kit", "align", "gender", "general", "specific", "ea", "splstate", "stats", "slots")


def arquivos(j):
    return {x.name.lower(): Path(x.path) for x in os.scandir(j / "override") if x.is_file()}


def texto(p):
    return p.read_text(encoding="latin1") if p else ""


def ids(t):
    """{numero: {nomes}}; um numero pode ter mais de um nome"""
    out = {}
    for l in t.splitlines():
        m = re.match(r"\s*(0x[0-9a-f]+|-?\d+)\s+(\S+)", l, re.I)
        if m:
            out.setdefault(int(m[1], 0), set()).add(m[2].upper())
    return out


def tabela(t):
    """(colunas, {linha: {coluna: valor}}) de uma 2DA aberta"""
    ls = [l.split() for l in t.splitlines() if l.strip()]
    if len(ls) < 3:
        return [], {}
    return ls[2], {l[0]: dict(zip(ls[2], l[1:])) for l in ls[3:]}


def textos(a, b):
    """(faltas, corrigidos): numero que mudou de dono reprova; texto corrigido no mesmo numero passa.
    Mudou de dono = o texto velho, que nao se repetia, foi parar em outro numero."""
    if len(b) < len(a):
        return [f"textos: a 2 tem {len(b)}, a 1 tem {len(a)}"], 0
    difere = [i for i, t in enumerate(a) if t != b[i]]
    antes, lugar = Counter(a), {}
    for i, t in enumerate(b):
        lugar.setdefault(t, i)
    andou = [i for i in difere if len(a[i]) > 12 and antes[a[i]] == 1 and a[i] in lugar]
    return [f"texto {i} foi para o {lugar[a[i]]}: {a[i][:60].decode('utf-8', 'replace')}" for i in andou], len(difere) - len(andou)


def numeros(nome, a, b):
    """numero que sumiu ou ganhou outro sentido"""
    return [f"{nome} {n}: {'/'.join(sorted(v))} -> {'/'.join(sorted(b[n])) if n in b else 'sumiu'}" for n, v in sorted(a.items()) if not v & b.get(n, set())]


def linhas(nome, a, b, colunas):
    """linha da tabela que sumiu, ou cuja coluna guardada no save mudou"""
    out = []
    for l, v in a.items():
        if l not in b:
            out.append(f"{nome}: a linha {l} sumiu")
        else:
            out += [f"{nome} {l}: {c} {v.get(c)} -> {b[l].get(c)}" for c in colunas if c in v and v[c] != b[l].get(c)]
    return out


def sumidos(a, b, na_chave=()):
    """recurso do override que sumiu e que o jogo tambem nao tem na chave"""
    return sorted(n for n in a if n not in b and n.rpartition(".")[2] in GUARDA_NOME and n not in na_chave)


def chave(j):
    from lojas_itens import TIPOS, Jogo
    ext = {v: k for k, v in TIPOS.items()}
    return {f"{n.lower()}.{ext[t]}" for n, t in Jogo(j).recursos if t in ext}


def comparar(v1, v2):
    fa, fb = arquivos(v1), arquivos(v2)
    ruim, aviso = [], []
    ta, tb = ([t for _, t in C.ler(j / "lang/pt_BR/dialog.tlk")[1]] for j in (v1, v2))
    r, corrigidos = textos(ta, tb)
    ruim += r
    for n in IDS:
        ruim += numeros(f"{n}.ids", ids(texto(fa.get(f"{n}.ids"))), ids(texto(fb.get(f"{n}.ids"))))
    for n, cols in (("kitlist", ("ROWNAME", "KITIDS")), ("weapprof", ("ID",)), ("campaign", ("SAVE_DIR",))):
        a = tabela(texto(fa.get(f"{n}.2da")))[1]
        ruim += linhas(f"{n}.2da", a, tabela(texto(fb.get(f"{n}.2da")))[1], cols) if a else [f"{n}.2da: nao li na versao 1"]
    ruim += [f"sumiu {n}" for n in sumidos(fa, fb, chave(v2))]
    if (v1 / "chitin.key").read_bytes() != (v2 / "chitin.key").read_bytes():
        ruim += [f"sumiu {n} (da chave)" for n in sorted(chave(v1) - chave(v2)) if n not in fb and n.rpartition(".")[2] in GUARDA_NOME]
    for e in sorted(SO_ONDE_NAO_FOI):
        m = [n for n in fa if n.endswith("." + e) and n in fb and fa[n].read_bytes() != fb[n].read_bytes()]
        if m:
            aviso.append(f"{len(m)} .{e} mudado(s), fica(m) como estava(m) no save de quem ja passou: {' '.join(sorted(m)[:8])}")
    return ruim, aviso, corrigidos, len(ta), len(tb)


def main(argv):
    if len(argv) != 2 or not all((Path(x) / "override").is_dir() for x in argv):
        print(__doc__)
        return 2
    ruim, aviso, corrigidos, na, nb = comparar(Path(argv[0]), Path(argv[1]))
    print(*[f"RUIM {x}" for x in ruim[:30]], sep="\n")
    print(*[f"aviso: {x}" for x in aviso], sep="\n")
    print(f"textos: {na} na 1, {nb} na 2, {corrigidos} corrigido(s) no mesmo numero; {len(ruim)} coisa(s) que quebra(m) o save")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
