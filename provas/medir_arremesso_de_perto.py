#!/usr/bin/env python3
"""medir_arremesso_de_perto.py - P340 (EET): a arma de arremesso usada de perto leva os 2 ataques do arremesso? Em partida, numa COPIA _prova-*. (parise-linux, 29/12/2026)

O efeito "2 ataques" mora no vestir, que vale para as duas habilidades da arma. Doze herois iguais, cada um com uma arma e uma habilidade (1 = perto, a segunda do arquivo), batem num alvo que nao morre.
Mede o que o motor diz na ficha (NUMBEROFATTACKS) e conta no registro cada rolagem de ataque, pelo tempo de jogo entre dois saves.
Uso: ~/.cache/eet-vaga.sh python3 medir_arremesso_de_perto.py COPIA DESTINO [--so-comparar]      ~2 min
Saida 0 = tudo medido e as adagas e martelos de controle (sem o efeito) no certo; 1 = controle diferente; 2 = falta medida
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import medir_arma_vigiada as g
import medir_ataques_arco as m
import provar_poderes_lancados as t
from provar_chamados import fases as cena_de, salva

# (o que e, arma, habilidade, nivel, pontos, ataques certos do controle; None = e o que se quer saber)
CASOS = (("adaga comum", "DAGG01", 0, 1, 1, 1), ("adaga de arremesso +2, perto", "UVDAGG2", 1, 1, 1, None), ("adaga de arremesso +2, longe", "UVDAGG2", 0, 1, 1, 2), ("adaga de arremesso +2 (outra), perto", "UVRA2A", 1, 1, 1, None),
         ("adaga que volta, perto", "DAGG11", 1, 1, 1, None), ("martelo comum", "HAMM01", 0, 1, 1, 1), ("martelo de arremesso +3, perto", "Z0HAMT05", 1, 1, 1, None), ("martelo de arremesso +3, longe", "Z0HAMT05", 0, 1, 1, 2),
         ("machadinha, perto, sem o efeito", "AX1H04", 1, 1, 1, 1), ("machadinha, longe, sem o efeito", "AX1H04", 0, 1, 1, 1), ("adaga comum", "DAGG01", 0, 13, 2, 2.5), ("adaga de arremesso +2, perto", "UVDAGG2", 1, 13, 2, None))
PONTOS = (96, 97, 92)  # adaga, martelo, machado
FOLGA = .2


def fases(E, cria):
    n = len(CASOS)
    junto = lambda xs: [(100, " ".join(E(x) for x in xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    le = lambda k: [(100, f"uvLog('le{k} '" + "".join(f"..Infinity_GetScriptVarInt('UVNA{i:02}')..' '" for i in range(n)) + ")")]  # noqa: E731
    guarda = lambda k: [(ms, x or E("SaveGame(1)")) for ms, x in salva(k)]  # noqa: E731
    *antes, fim = cena_de(E, cria, [])
    return [*antes, *junto([f'ActionOverride("uvza{i:02}",SelectWeaponAbility(SLOT_WEAPON0,{c[2]}))' for i, c in enumerate(CASOS)]), (4000, "uvLog('armados')"), *le(1),
            *junto([f'ActionOverride("uvza{i:02}",Attack("uvzc{i:02}"))' for i in range(n)]), (7000, "uvLog('atiram')"), *guarda(1), *((16000, f"uvLog('espera{k}.')") for k in range(m.LUTA)), *guarda(2), *le(2), fim]


def rolagens(log, quem):
    """{nome: quantas rolagens de ataque} entre os dois saves"""
    out = dict.fromkeys(quem, 0)
    for x in log.partition("UVREF salvo1.")[2].partition("UVREF salvo2.")[0].splitlines():
        if z := re.search(r"UVREF REG (.*)", x):
            for y in re.sub(r"\^0x[0-9A-Fa-f]{8}|\^-", "", z[1]).split("//"):
                nome, _, resto = y.strip().partition(": ")
                if nome in out and re.match(r"Roll: ?\d+ \+Luck", resto):
                    out[nome] += 1
    return out


def relata(ficha, rolou, segundos):
    """(linhas, falta, erro); ficha = [[ataques na ficha, antes e depois]]; rolou = [quantas rolagens]"""
    out, falta, erro = [], 0, 0
    for (que, arma, _, nivel, pontos, certo), a, n in zip(CASOS, ficha, rolou):
        r = round(n * m.RODADA / segundos, 2) if segundos > 0 else None
        sem = None in a or not r
        bom = certo is None or (set(a) == {certo} and abs(r - certo) <= certo * FOLGA) if not sem else False
        falta, erro = falta + sem, erro + (not sem and not bom)
        out.append(f"{'SEM MEDIDA' if sem else 'medido    ' if certo is None else 'certo     ' if bom else 'DIFERENTE '} {que} ({arma.lower()}), nivel {nivel}, {pontos} pontos: na ficha {a}, {r} golpes por rodada ({n} rolagens)" + (f", certo {certo}" if certo else ""))
    return out, falta, erro


def pessoas(d, l, bcs):
    arq, cria, molde = {}, [], d.mm.alvo(l, "a")
    for i, (_, arma, _, nivel, pontos, _) in enumerate(CASOS):
        x, y = m.LUGARES[i]
        ficha = {**d.FICHA, 0x234: nivel, 0x235: 0, 0x236: 0, 0x238: 16, 0x239: 0, 0x23C: 10, 0x271: 1, 0x272: 1, 0x273: 2, 0x275: 1}
        f = bytearray(g.com_pilha(d.pt.bicho(molde, f"uvza{i:02}", [(233, pontos, p) for p in PONTOS], ficha=ficha, itens=[(d.pt.ARMA1, arma)]), arma, 40 if arma not in ("DAGG01", "HAMM01", "DAGG11") else 0))
        f[0x248:0x250] = f"UVNA{i:02}".encode().ljust(8, b"\0")
        struct.pack_into("<II", f, 8, *[g.NOMES[i]] * 2)
        arq |= {f"uvza{i:02}.cre": bytes(f), f"uvzc{i:02}.cre": d.pt.bicho(molde, f"uvzc{i:02}", d.pt.IMORTAL), f"uvna{i:02}.bcs": bcs.replace(b"UVNAXX", f"UVNA{i:02}".encode())}
        cria += [(f"uvza{i:02}", (x, y)), (f"uvzc{i:02}", (x, y + 45))]
    return arq, cria


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    import medir_regras_combate as mc
    import provar_talentos_dados as d
    aqui, over = a.destino / "perto", a.copia / "override"
    if not a.so_comparar:
        a.destino.mkdir(parents=True, exist_ok=True)
        l = d.mm.gm.Leitor(a.copia)
        arq, cria = pessoas(d, l, d.compilar(a.copia, m.roteiro))
        base = a.destino / "base"
        t.por_base(d, base)
        existe = {z.name.lower(): z for z in over.iterdir()}
        guarda = {existe.get(n, over / n): existe[n].read_bytes() if n in existe else None for n in arq}
        try:
            for n, z in arq.items():
                existe.get(n, over / n).write_bytes(z)
            linhas = d.p.rodar(a.copia, a.destino, {"perto": fases(d.E, cria)}, {"perto": m.PASSOS}, base=base, juntos=1, extra=mc.OUVE)["perto"]
        finally:
            for z, b in guarda.items():
                z.write_bytes(b) if b is not None else z.unlink(missing_ok=True)
        (aqui / "linhas.txt").write_text("\n".join(linhas), encoding="utf-8")
    ditas = (aqui / "linhas.txt").read_text(encoding="utf-8").splitlines()
    por = {x.split()[0]: x.split()[1:] for x in ditas if re.match(r"le\d ", x)}
    ficha = [[m.ATAQUES.get(int(float(por[f"le{k}"][i])) - 50) if len(por.get(f"le{k}", ())) == len(CASOS) else None for k in (1, 2)] for i in range(len(CASOS))]
    horas = sorted({struct.unpack_from("<I", d.v.gam_de(s).read_bytes(), 8)[0] for s in aqui.glob("s*/000000001-*")})  # s2 traz tambem o save de s1
    nomes = [g.nome_na_tela(a.copia, z) for z in g.NOMES[:len(CASOS)]]
    conta = rolagens((aqui / "jogo.log").read_text(encoding="utf-8", errors="replace"), nomes)
    linhas, falta, erro = relata(ficha, [conta[n] for n in nomes], horas[-1] - horas[0] if len(horas) == 2 else 0)
    print(f"{horas[-1] - horas[0] if len(horas) == 2 else 0} segundos de jogo", *linhas, sep="\n")
    return 2 if falta else 1 if erro else 0


if __name__ == "__main__":
    sys.exit(main())
