#!/usr/bin/env python3
"""provar_arremesso_luta.py - P300, em partida, numa COPIA com o componente 2000: cada tipo de arremesso e de municao fere quem a comum nao fere, e o elemento da fogo, gelo, acido ou raio de verdade.

Um guerreiro atira em 32 alvos parados, um de cada vez, quatro por tipo; a vida de todos sai do save:
  comum:    a arma comum no alvo comum (tem de ferir: prova que ela saiu da mao)       imune:    a comum em quem exige +3 (tem de dar ZERO)
  variante: a +3 de elemento em quem exige +3 (tem de ferir)                          elemento: a mesma em quem resiste a 100% de tudo, menos ao elemento dela (tem de ferir)
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_arremesso_luta.py COPIA DESTINO --base SAVE --equipe SAVE [--tipos bf] [--ms 24000] [--so-comparar]     (~7 min os oito tipos; --tipos repete so um, ~1 min) Fotos em DESTINO/folha.png: uma linha por tipo, da variante.
Saida 0 = tudo como a regra; 1 = diferente; 2 = a partida nao acabou.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_magias_iwd2 as gm  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_volta as v  # noqa: E402

E, EU, CAMPO, FOTOS = pn.E, pn.LANCA, (1250, 600), 6
# tipo: (nome, comum, variante, lancador)
TIPOS = {"a": ("adaga", "dagg05", "uvra3f", None), "x": ("machado", "ax1h04", "uvrx3g", None), "m": ("martelo", "bdhamm03", "uvrm3a", None), "l": ("azagaia", "sper04", "uvrl3e", None),
         "d": ("dardo", "dart01", "uvrd3f", None), "b": ("bala", "bull01", "uvrb3g", "slng01"), "f": ("flecha", "arow01", "uvrf3a", "bow01"), "v": ("virote", "bolt01", "uvrv3e", "xbow01")}
RESISTE = {"f": (0x59, 0x5E), "g": (0x5A, 0x5F), "e": (0x5B,), "a": (0x5C,)}  # fogo, gelo, eletricidade e acido na ficha V1
CASOS = ("comum", "imune", "variante", "elemento")


def alvos(tipos="".join(TIPOS)):
    """[(arquivo do alvo, tipo, caso, item atirado)], na ordem da partida; tipos = as letras a jogar"""
    return [(f"uvmt{i * 4 + k:02d}", t, c, TIPOS[t][1 if k < 2 else 2]) for i, t in enumerate(TIPOS) for k, c in enumerate(CASOS) if t in tipos]


def ficha_alvo(l, nome, caso, elemento):
    """o ogro de 400 de vida do provar_magias_novas.py, sem efeitos proprios; imune/variante = exige +3; elemento = so aquele elemento fere"""
    b = bytearray(pn.alvo(l, "a"))
    b[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
    b[0x33] = 0  # efeitos no formato curto, de 48 bytes
    struct.pack_into("<II", b, 0x2C4, len(b), 0)
    if caso in ("imune", "variante"):  # efeito 120: nao e ferido por arma de encantamento ate 2
        struct.pack_into("<I", b, 0x2C8, 1)
        b += struct.pack("<HBBIIBBIBB8sIIIII", 120, 1, 0, 2, 0, 9, 0, 0, 100, 0, b"", 0, 0, 0, 0, 0)
    elif caso == "elemento":
        for o in {o for e, os in RESISTE.items() if e != elemento for o in os} | set(range(0x60, 0x64)) | {0x5D}:
            b[o] = 100
    return bytes(b)


def fases(lista, ms=0):  # a funda erra mais: em 9 s nao acertou nenhuma (27/12)
    x, y = CAMPO
    da = lambda i, onde, q: [(500, E(f'ActionOverride("{EU}",GiveItemCreate("{i}",Myself,{q},0,0))')), (700, E(f'ActionOverride("{EU}",XEquipItem("{i}",Myself,{onde},EQUIP))'))]  # noqa: E731
    tira = lambda i: [(400, E(f'ActionOverride("{EU}",XEquipItem("{i}",Myself,-1,UNEQUIP))')), (400, E(f'ActionOverride("{EU}",DestroyItem("{i}"))'))]  # noqa: E731
    out = [(800, "uvLog('comeca')"), (900, E(f'ActionOverride("{EU}",JumpToPoint([{x}.{y}]))') + " game:SelectAll()")]
    na_mao = lancador = None
    for i, (alvo, t, _caso, item) in enumerate(lista):
        if TIPOS[t][3] != lancador:
            out += (tira(na_mao) if na_mao else []) + (tira(lancador) if lancador else [])
            na_mao, lancador = None, TIPOS[t][3]
            out += da(lancador, "SLOT_WEAPON", 1) if lancador else []
        if item != na_mao:
            out += (tira(na_mao) if na_mao else []) + da(item, "SLOT_AMMO" if lancador else "SLOT_WEAPON", 40)
            na_mao = item
        out += [(800, E(f'ActionOverride(Player1,CreateCreature("{alvo}",[{x + 90}.{y}],0))')), (500, E(f'ActionOverride("{EU}",AttackReevaluate("{alvo}",3000))')), (400, E(f"MoveViewPoint([{x}.{y}],INSTANT)")),
                (ms or (24000 if t == "b" else 18000 if _caso == "comum" else 9000), f"uvLog('luta {i}.')"), (300, E(f'ActionOverride("{EU}",ClearActions(Myself))')), (700, E(f'ActionOverride("{alvo}",JumpToPoint([{pn.LONGE}]))'))]
    return out + [(3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def passos(lista):
    return "".join(f"log:UVREF.luta.{i}[.] " + ("".join(f"foto:{t}{k} espera:0.3 " for k in range(FOTOS)) if c == "variante" else "") for i, (_a, t, c, _i) in enumerate(lista)) + "log:UVREF.fim saves:s0,0"


def comparar(vida, lista):
    """(linhas da tabela, falhas); vida = {alvo: pontos que sobraram}"""
    tabela, ruim = [], []
    for alvo, t, caso, item in lista:
        if alvo not in vida:
            ruim.append(f"SEM PROVA: {alvo} ({TIPOS[t][0]}, {caso}) nao esta no save")
            continue
        dano = pn.VIDA - vida[alvo]
        tabela.append(f"{TIPOS[t][0]:8} {caso:9} {item:9} tirou {dano}")
        if (dano > 0) == (caso == "imune"):
            ruim.append(f"{TIPOS[t][0]}, {caso}: {item} tirou {dano}")
    return tabela, ruim


def folha(pasta, destino):
    from PIL import Image, ImageDraw  # noqa: PLC0415
    o = Image.new("RGB", (330 * FOTOS, 230 * len(TIPOS)))
    for i, (t, dados) in enumerate(TIPOS.items()):
        for k in range(FOTOS):
            if (f := pasta / f"{t}{k}.png").is_file():
                o.paste(Image.open(f).convert("RGB").crop((495, 230, 825, 460)), (330 * k, 230 * i))
        ImageDraw.Draw(o).text((4, 230 * i + 2), f"{dados[0]} {dados[2]}", fill="yellow")
    o.save(destino)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--tipos", default="".join(TIPOS), help="letras dos tipos a jogar (a x m l d b f v)")
    ap.add_argument("--ms", type=int, default=0, help="tempo de tiro em cada alvo (de fabrica 9000; a comum, 18000: em 9 s da para dois ou tres tiros, e em 28/12 a azagaia errou todos; a funda, 24000)")
    a = ap.parse_args(argv)
    a.copia, lista = a.copia.resolve(), alvos(a.tipos)
    if not a.so_comparar:
        l = gm.Leitor(a.copia)
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        base = a.destino / "base"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(a.base, base)
        gam, lutador = v.gam_de(base), bytearray(pn.ficha(molde, 2, (20, 0)))
        lutador[0x53] = 5  # ataques por rodada
        gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, lutador)])))
        postos = {a.copia / f"override/{n}.cre": ficha_alvo(l, n, c, i[5:]) for n, _t, c, i in lista}
        try:
            for f, b in postos.items():
                f.write_bytes(b)
            for x in p.rodar(a.copia, a.destino, {"luta": fases(lista, a.ms)}, {"luta": passos(lista)}, base=base, prazo=900)["luta"]:
                if x.startswith(("ERRO", "nao")):
                    print(x)
        finally:
            for f in postos:
                f.unlink(missing_ok=True)
        folha(a.destino / "luta", a.destino / "folha.png")
    ss = pn.lidos(a.destino / "luta")
    if not ss:
        print("SEM PROVA: a partida nao acabou")
        return 2
    tabela, ruim = comparar({n: struct.unpack_from("<H", f, 0x24)[0] for n, f in ss[-1][2]}, lista)
    print(*tabela, *(ruim or ["cada tipo fere quem a comum nao fere, e o elemento fere sozinho"]), sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
