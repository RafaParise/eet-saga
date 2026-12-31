#!/usr/bin/env python3
"""medir_chance_na_ficha.py - P391, numa COPIA: efeito preso na ficha (.cre) com chance 0 a 0 age sempre, 1 vez em 100 ou nunca? E com nivel minimo ou maximo impossivel?

Cada bicho traz na ficha N efeitos iguais de +1 na vida maxima (tempo 9, alvo 1, como os 1.687 do caso real): a vida que o MOTOR diz conta quantos agiram.
  0 a 100 = todos (controle); 0 a 49 = metade se a chance e sorteada efeito por efeito, tudo ou nada se e por bicho, todos se o motor nao olha a chance; 0 a 0 = a pergunta
  nivel: campos 0x38 (maximo) e 0x3C (minimo) do .eff impossiveis para um ogro de nivel 4
  os tres da EET: Forca +5, e o proprio efeito 292 (imune a punhalada), com 0 a 0, 0 a 100 e sem nada
Le duas vezes: ao nascer, e de novo na partida salva e recarregada. Do save sai tambem quantos efeitos ficaram na ficha.
Uso: python3 medir_chance_na_ficha.py COPIA DESTINO [--so-comparar]      ~3 min
Saida 0 = tudo medido e os controles certos; 1 = controle errado, nada vale; 2 = faltou medida.
"""
import argparse
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import provar_escolha as pe
import provar_talentos as pt

p, v, mm, r, E, pr = pt.p, pt.v, pt.mm, pt.r, pt.E, pt.pr
N, VIDA = 100, 400
VIDA_MAX, FORCA, PUNHALADA = "MAXHITPOINTS", "STR", "IMMUNITY_TO_BACKSTAB"
FAIXA = {VIDA_MAX: range(VIDA - 5, VIDA + N + 6), FORCA: range(10, 26), PUNHALADA: range(0, 3)}
NIVEIS = {"maximo 1": (1, 0), "minimo 50": (0, 50), "maximo 1 e minimo 50": (1, 50)}  # nao na vida: no efeito 18 o motor usa os dois campos como DADO (31/12/2026: 1 e 50 deram 1d50+1 por efeito)
CASOS = ("nasce", "recarrega")


def efeito(op, p1, p2, chance, niveis=(0, 0)):
    """efeito de ficha, permanente (9), em quem o tem (1). chance = (de, ate); niveis = (maximo, minimo), 0x38 e 0x3C do .eff"""
    e = bytearray(pt.efeito(op, p1, p2))
    struct.pack_into("<HH", e, 0x24, chance[1], chance[0])
    struct.pack_into("<II", e, 0x30, *niveis)
    return bytes(e)


def grupos():
    """{nome do bicho: (grupo, atributo, quantos efeitos, efeito)}"""
    vida = lambda chance: (VIDA_MAX, N, efeito(18, 1, 0, chance))  # noqa: E731
    lista = [("sem efeito", VIDA_MAX, 0, b""), ("0 a 100", *vida((0, 100))), *[("0 a 49", *vida((0, 49)))] * 6, *[("0 a 0", *vida((0, 0)))] * 6, ("100 a 0 (trocada)", *vida((100, 0)))]
    for rotulo, atr, ef in (("Forca", FORCA, (44, 5, 0)), ("292", PUNHALADA, (292, 0, 1))):
        lista += [(f"{rotulo}, sem efeito", atr, 0, b""), (f"{rotulo}, 0 a 100", atr, 1, efeito(*ef, (0, 100))), (f"{rotulo}, 0 a 0", atr, 1, efeito(*ef, (0, 0)))]
        lista += [(f"{rotulo}, nivel {diz}", atr, 1, efeito(*ef, (0, 100), z)) for diz, z in NIVEIS.items()]
    return {f"uvj{i:02d}": z for i, z in enumerate(lista)}


def bicho(molde, nome, n=0, ef=b"", ficha=None):
    b = bytearray(pt.bicho(molde, nome, ficha=ficha, vida=(VIDA, VIDA)))
    onde, = struct.unpack_from("<I", b, 0x2C4)
    if onde != len(b):  # pt.bicho poe a lista de itens, vazia, no mesmo lugar: os efeitos vao no fim
        raise ValueError("o molde mudou: os efeitos nao ficam no fim da ficha")
    struct.pack_into("<I", b, 0x2C8, n)
    return bytes(b) + ef * n


def globais_de():
    return {nome: f"UVJM{nome[3:]}" for nome in grupos()}


def roteiro():
    """um bloco por valor possivel: a global recebe o valor lido + 1000 (0 = nenhum serviu)"""
    gl = globais_de()
    return "".join(f'IF\n  GlobalGT("UVJPRON","GLOBAL",0)\n  Global("{gl[n]}","GLOBAL",0)\n  CheckStat("{n}",{x},{atr})\nTHEN\n  RESPONSE #100\n    SetGlobal("{gl[n]}","GLOBAL",{x + 1000})\n    Continue()\nEND\n'
                   for n, (_, atr, _, _) in grupos().items() for x in FAIXA[atr])


def compilar(copia):
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        (Path(t) / "uvjler.baf").write_text(roteiro())
        s = subprocess.run(["weidu", "--no-exit-pause", "--log", f"{t}/w.log", "--out", t, f"{t}/uvjler.baf"], cwd=copia, capture_output=True, text=True, timeout=300)
        feito = Path(t) / "uvjler.bcs"
        if not feito.is_file():
            sys.exit("o leitor nao compilou:\n" + s.stdout[-600:])
        return feito.read_bytes()


def arquivos(molde):
    arq = {f"{n}.cre": bicho(molde, n, k, ef) for n, (_, _, k, ef) in grupos().items()}
    return {**arq, "uvjleit.cre": bicho(molde, "uvjleit", ficha=dict(zip(range(0x248, 0x24E), b"UVJLER")))}


def fases(caso):
    nomes = [*grupos(), "uvjleit"]
    if caso == "nasce":
        cria = [E(f'ActionOverride(Player1,CreateCreature("{n}",[{700 + 50 * (i % 12)}.{420 + 60 * (i // 12)}],0))') for i, n in enumerate(nomes)]
        antes = [(250, " ".join(cria[i:i + 6])) for i in range(0, len(cria), 6)]
    else:  # a partida salva ja traz as respostas de antes: zera, para o motor responder de novo
        antes = [(500, " ".join(E(f'SetGlobal("{g}","GLOBAL",0)') for g in ("UVJPRON", *globais_de().values()))), (1500, "uvLog('zerado ' .. " + " + ".join(f"uvLe('{g}')" for g in globais_de().values()) + ")")]
    return [(800, "uvLog('comeca')"), *antes, (6000, "uvLog('criados')"), (500, E('SetGlobal("UVJPRON","GLOBAL",1)')), (10000, "uvLog('dados')"), (3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def na_ficha(f):
    """quantos dos nossos efeitos ficaram na ficha salva"""
    o, n = struct.unpack_from("<II", f, 0x2C4)
    return sum(struct.unpack_from("<I", f, z + 8)[0] in (18, 44, 292) for z in range(o, o + 264 * n, 264))


def ler(pasta):
    """{bicho: (valor que o motor deu ou None, efeitos que ficaram na ficha ou None)}"""
    gam, ss = pe.ultimo(pasta / "s0"), pr.dos_saves(pasta)
    gl, fichas = pe.globais(gam) if gam else {}, ss[-1] if ss else {}
    return {n: (gl[g] - 1000 if gl.get(g) else None, na_ficha(fichas[n]) if n in fichas else None) for n, g in globais_de().items()}


def veredito(valores, base, quantos):
    """o que `valores` (um por bicho com `quantos` efeitos de +1) diz: sempre, nunca, ou a conta"""
    agiram = [x - base for x in valores]
    if all(x == quantos for x in agiram):
        return "SEMPRE"
    if not any(agiram):
        return "NUNCA"
    return ("POR BICHO: tudo ou nada" if set(agiram) <= {0, quantos} else "SORTEADO") + f", {sum(agiram)} de {quantos * len(agiram)}"


def julgar(lido):
    """(saida, linhas) de uma leitura {bicho: (valor, na ficha)}"""
    por, linhas = {}, []
    for n, (grupo, atr, k, _) in grupos().items():
        por.setdefault(grupo, (atr, k, []))[2].append(lido.get(n, (None, None)))
    falta = [g for g, (_, _, xs) in por.items() if any(x is None for x, _ in xs)]
    for g in falta:
        linhas.append(f"SEM MEDIDA  {g}: {por[g][2]}")
    zero = {atr: por[g][2][0][0] for g, atr in (("sem efeito", VIDA_MAX), ("Forca, sem efeito", FORCA), ("292, sem efeito", PUNHALADA))}
    um = {VIDA_MAX: 1, FORCA: 5, PUNHALADA: 1}
    ruim = False
    for g, (atr, k, xs) in por.items():
        if g in falta or not k or zero[atr] is None:
            continue
        if atr == VIDA_MAX:
            diz = veredito([x for x, _ in xs], zero[atr], k)
        else:
            mudou = xs[0][0] - zero[atr]
            diz = "AGE" if mudou == um[atr] else "NAO AGE" if not mudou else f"OUTRO NUMERO ({mudou:+d})"
        if g.endswith("0 a 100") and diz not in ("SEMPRE", "AGE"):
            ruim, diz = True, diz + "  <- CONTROLE ERRADO"
        linhas.append(f"{g:24} {diz}   (motor: {' '.join(str(x) for x, _ in xs)}; sem efeito {zero[atr]}; efeitos na ficha salva: {' '.join(str(y) for _, y in xs)} de {k})")
    return (1 if ruim else 2 if falta else 0), linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    copia, destino = o.copia.resolve(), o.destino.resolve()
    if not copia.name.startswith("_prova"):
        ap.error("so em copia _prova-*")
    if not o.so_comparar:
        over = copia / "override"
        if [f.name for f in over.iterdir() if f.name.lower().startswith("uvj")]:
            sys.exit("a copia ja tem arquivo UVJ*: tirar antes")
        arq = {over / n: b for n, b in {**arquivos(mm.alvo(mm.gm.Leitor(copia), "a")), "uvjler.bcs": compilar(copia)}.items()}
        base = destino / "base"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(p.BASE, base)
        gam = v.gam_de(base)
        gam.write_bytes(mm.forte(gam.read_bytes()))
        for caso in CASOS:
            if caso == "recarrega":
                saves = sorted((destino / "nasce/s0").glob("000000001-*"))
                if not saves:
                    print("SEM PROVA: a primeira partida nao salvou")
                    return 2
                base = saves[-1]
            for y in p.rodar(copia, destino, {caso: fases(caso)}, {caso: "log:UVREF.dados foto:meio log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"}, postos=arq, base=base, juntos=1)[caso]:
                if y.startswith(("ERRO", "nao", "zerado")):
                    print(f"{caso}: {y}")
    saida = 0
    for caso in CASOS:
        s, linhas = julgar(ler(destino / caso))
        print(f"== {'ao nascer' if caso == 'nasce' else 'depois de recarregar'}", *linhas, sep="\n")
        saida = 1 if 1 in (s, saida) else max(s, saida)
    return saida


if __name__ == "__main__":
    sys.exit(main())
