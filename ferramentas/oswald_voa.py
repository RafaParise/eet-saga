#!/usr/bin/env python3
"""oswald_voa.py - P411, componente 2910: vencido o Icewind Dale 2, o Oswald oferece os voos certos, e antes disso nada muda? (so le; univo-core, 01/01/2027)

Le a 11oswald.dlg e escolhe a fala como o motor: a primeira condicao verdadeira, na ordem da tabela de condicoes. Cada caso e uma area e um ponto da historia.
Uso: python3 oswald_voa.py JOGO
Saida 0 = tudo certo; 1 = defeito (uma linha por defeito); 2 = falta arquivo.
"""
import re
import struct
import sys
from pathlib import Path

VENCEU, NOSSA = "IWDEET_IWD2_COMPLETE", "UVOSWALD"
VOOS = {"IW1100": "uvoswt1", "IW4001": "O_4001a", "IW6000": "53cKulda"}
FORA = ("IW5303", "IW6007")
HISTORIA = {"40OswaldAwake": 2, "60Talked_to_Oswald": 1, "53Talked_to_Oswald": 1, "Crossroads_Quest": 2, "Know_Oswald": 1}


def ler(d):
    """[(ordem da condicao ou None, condicao, [(condicao, acao, arquivo, fala ou None, numero do texto ou None)])]"""
    n, o, _, ot, og, _, oh, _, oa, _ = struct.unpack_from("<10I", d, 8)

    def txt(tab, i):
        a, t = struct.unpack_from("<II", d, tab + 8 * i)
        return d[a:a + t].decode("latin1")
    out = []
    for i in range(n):
        _, p, q, g = struct.unpack_from("<4i", d, o + 16 * i)
        rs = []
        for k in range(p, p + q):
            m, f, _, c, a, arq, vai = struct.unpack_from("<Iiiii8si", d, ot + 32 * k)
            rs.append((txt(oh, c) if m & 2 else "", txt(oa, a) if m & 4 else "", arq.split(b"\0")[0].decode("latin1").upper(), None if m & 8 else vai, f if m & 1 else None))
        out.append((g if g >= 0 else None, txt(og, g) if g >= 0 else "", rs))
    return out


def vale(cond, area, v, vezes=1):
    """a condicao e verdadeira? So os gatilhos que a 11oswald usa nas falas de entrada e nas nossas; outro e erro, nunca palpite"""
    res, grupo = [], []
    falta = 0
    for nao, nome, args in re.findall(r'(!?)(\w+)\(([^)]*)\)', cond):
        a = [x.strip().strip('"') for x in args.split(",")]
        if nome == "OR":
            falta = int(a[0])
            continue
        g = {k.lower(): x for k, x in v.items()}.get(a[0].lower(), 0)
        if nome == "AreaCheck":
            r = a[0].upper() == area
        elif nome in ("Global", "GlobalGT", "GlobalLT"):
            r = {"Global": g == int(a[2]), "GlobalGT": g > int(a[2]), "GlobalLT": g < int(a[2])}[nome]
        elif nome in ("NumTimesTalkedTo", "NumTimesTalkedToGT"):
            r = vezes == int(a[0]) if nome == "NumTimesTalkedTo" else vezes > int(a[0])
        else:
            raise ValueError(f"gatilho que nao sei ler: {nome}")
        r = r != bool(nao)
        if falta:
            grupo.append(r)
            falta -= 1
            if not falta:
                res.append(any(grupo))
                grupo = []
        else:
            res.append(r)
    return all(res)


def entra(fs, area, v):
    """o numero da fala que o motor escolhe, ou None"""
    return next((i for _, i in sorted((g, i) for i, (g, _, _) in enumerate(fs) if g is not None) if vale(fs[i][1], area, v)), None)


def alcanca(fs, i, area, v):
    """as acoes e as falas que o jogador alcanca a partir da fala i, na area. Dali em diante do que ja era do jogo, toda resposta conta"""
    acoes, visto, fila = [], set(), [i]
    while fila:
        i = fila.pop()
        if i in visto:
            continue
        visto.add(i)
        for c, a, arq, vai, _ in fs[i][2]:
            try:
                ok = vale(c, area, v)
            except ValueError:
                ok = True
            if ok:
                acoes.append(a)
                if vai is not None and arq == "11OSWALD":
                    fila.append(vai)
    return acoes, visto


def defeitos(d):
    fs, out = ler(d), []
    nossas = {i for i, (g, c, _) in enumerate(fs) if g is not None and VENCEU in c}
    if len(nossas) != 2:
        return [f"esperava 2 falas de entrada nossas, achei {len(nossas)}"]
    nossas |= {i for n in nossas for i in alcanca(fs, n, "", {})[1] if i >= min(nossas)}
    for area in (*VOOS, *FORA):
        for uma in (0, 1):
            v = dict(HISTORIA, **{NOSSA: uma})
            if entra(fs, area, v) in nossas:
                out.append(f"{area}: a fala aparece antes da vitoria")
            e = entra(fs, area, dict(v, **{VENCEU: 1}))
            if area in FORA:
                if e in nossas:
                    out.append(f"{area}: a fala aparece onde nao devia")
                continue
            if e not in nossas:
                out.append(f"{area}: vencida a campanha, a fala nao aparece")
                continue
            acoes, visto = alcanca(fs, e, area, v)
            so_nossas = [a for i in visto & nossas for c, a, *_ in fs[i][2] if vale(c, area, v)]
            voos = {n for n in VOOS.values() if any(f'"{n}"' in a for a in so_nossas)}
            if voos != {n for a, n in VOOS.items() if a != area}:
                out.append(f"{area}: voos errados: {sorted(voos)}")
            for loja in ("11Oswald", "w#oswald"):
                if not any(f'StartStore("{loja}"' in a for a in acoes):
                    out.append(f"{area}: a loja {loja} ficou inalcancavel")
            for muda in ({}, {"Oswald_Has_No_Pants": 1}, {"Crossroads_Quest": 1}):
                w = dict(v, **muda)
                antiga = entra(fs, area, w)
                if antiga is None or antiga not in alcanca(fs, e, area, w)[1]:
                    out.append(f"{area}: a conversa antiga ficou inalcancavel (fala {antiga})")
    for area, var in (("IW4001", "40OswaldAwake"), ("IW6000", "60Talked_to_Oswald")):
        if entra(fs, area, dict(HISTORIA, **{NOSSA: 1, VENCEU: 1, var: 0})) in nossas:
            out.append(f"{area}: a fala passa na frente do primeiro encontro dali")
    return out


def main():
    ov = Path(sys.argv[1]) / "override"
    arqs = {f.name.lower(): f for f in ov.iterdir()} if ov.is_dir() else {}
    falta = [n for n in ("11oswald.dlg", "uvoswt1.bcs", "uvoswt2.bcs", "o_4001a.bcs", "53ckulda.bcs", "iwa4001a.bcs", "iwa6000a.bcs") if n not in arqs]
    if falta:
        print("falta", *falta)
        return 2
    r = defeitos(arqs["11oswald.dlg"].read_bytes())
    print(*r or ["vencido o Icewind Dale 2, o Oswald leva aos outros dois lugares; antes, nada muda"], sep="\n")
    return int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
