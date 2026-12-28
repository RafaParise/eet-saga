#!/usr/bin/env python3
"""provar_desarme_jogos.py - P275, em partida, numa COPIA com o componente 1800: o desarme sem ladrao em Dragonspear, BG2 e nos dois Icewind Dale, e as falas em foto

Uma area por jogo, com o clerigo da equipe (nivel 8, sem pericia de ladrao): sem revelar, a tentativa diz que nao ha nada; revelada, a mecanica se desarma com o dado em 10;
a magica recusa a tentativa; Dissipar Magia a desfaz. Torre de Durlag (BG1) e os numeros do dado: provar_desarme_magia.py.
Uso: python3 provar_desarme_jogos.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--areas ar2207,id3401] [--so-comparar]     ~90 s por area, tudo numa partida
Saida 0 = todas; 1 = alguma nao; 2 = sem prova
"""
import argparse
import os
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import convidados  # noqa: E402
import desarme  # noqa: E402
import provar_desarme as d  # noqa: E402

QUEM = d.QUEM
# lugares calmos por areas_calmas.py: em ar0317 mora o Rayic Gethras, que matou o protagonista e parou a partida em 27/12
AREAS = {"bg0504": ("Container 2", "Container 7"), "ar2207": ("Shelf 1", "Shelf 3"), "bd4100": ("Chest02", "Chest01"), "id6006": ("Container 1", "Container 12"), "iw2002": ("Trap 4", "Trap 3")}  # mecanica, magica; id3401 saiu: 19 esqueletos cercam quem desarma
JOGO = {"bg": "Baldur's Gate 1", "ar": "Baldur's Gate 2", "bd": "Dragonspear", "id": "Icewind Dale 1", "iw": "Icewind Dale 2"}
DISSIPA, POR_AREA = 12, 24  # nivel 8 contra 12 pede 15 no dado: seis tentativas falharam duas vezes seguidas em 27/12
# nos Icewind Dale nao ha area calma com os dois tipos: vida minima 1 e nada que mate, prenda ou vire a equipe (efeito 101 contra cada um)
PRENDE = (3, 5, 13, 24, 39, 45, 128, 134, 175, 185, 209, 210, 211, 238, 241)


def escudo():
    """SPL da provar_desarme com um efeito por protecao"""
    s = d.magia(208, 1)
    cab = bytearray(s[:0x9A])
    struct.pack_into("<H", cab, 0x72 + 0x1E, 2 + len(PRENDE))
    # a SPPR205 da area anterior revela por 180 s e a tentativa "sem revelar" ja achava a armadilha: o 321 tira o que sobrou dela
    tira = bytearray(d.magia(321, 0)[0x9A:])
    tira[0x14:0x1C] = b"SPPR205\0"
    return bytes(cab) + s[0x9A:] + bytes(tira) + b"".join(d.magia(101, 0, op)[0x9A:] for op in PRENDE)


def caixas(are):
    """{nome: (esquerda, topo, direita, baixo)} do chao e dos baus"""
    c = {}
    for (ot, nt, f, tam, _), q in zip(d.TABELAS[:2], (0x22, 0x38)):
        o, n = struct.unpack_from("<I", are, ot)[0], struct.unpack_from("<" + f, are, nt)[0]
        for e in range(o, o + tam * n, tam):
            c.setdefault(are[e:e + 32].split(b"\0")[0].decode("latin-1"), struct.unpack_from("<4h", are, e + q))
    return c


def fases(area, mec, mag):
    ev = d.r.eval_
    mata = " ".join([ev("Kill(NearestEnemyOf(Player1))"), ev(f'ActionOverride("{QUEM}",Kill(NearestEnemyOf(Myself)))')] * 10)
    imune = " ".join(ev(f'ActionOverride(Player{i},ApplySpellRES("{d.MINIMA}",Myself))') for i in range(1, 7))

    def meio(c):
        return (c[0] + c[2]) // 2, (c[1] + c[3]) // 2

    def vai(c):
        x, y = meio(c)[0], c[3] + 40
        return (3000, True, ev(f'ActionOverride("{QUEM}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{QUEM}",JumpToPoint([{x}.{y}]))') + " " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)") + " " + mata)

    def lanca(spl, c, ms):
        return (ms, True, ev(f'ActionOverride("{QUEM}",ReallyForceSpellPointRES("{spl}",[{meio(c)[0]}.{meio(c)[1]}]))'))
    acha = (8000, True, ev(f'ActionOverride("{QUEM}",ApplySpellRES("SPPR205",Myself))'))
    f = [(3000, True, imune), (12000, True, f"game:SelectAll() uvC:MoveToArea('{area.upper()}')"), (5000, True, mata), vai(mec),  # 1 a 4
         lanca("UVDESAR", mec, 5000), acha, lanca("UVDESAR", mec, 7000), vai(mag), acha, lanca("UVDESAR", mag, 5000),  # 5 a 10
         *[lanca("SPPR303", mag, 4000)] * DISSIPA, (3000, True, mata), (6000, True, ev("SaveGame(1)"))]  # 11 a 24
    assert len(f) == POR_AREA
    return f


def passos(areas):
    out = d.v.ABRE.split()
    for k, a in enumerate(areas):
        fotos = {4: "chegou", 6: "nada", 8: "mecanica", 11: "recusou", 12: "dissipa1", 13: "dissipa2", 14: "dissipa3"}
        for f in range(1, POR_AREA + 1):
            if k or f > 1:
                out.append(f"log:UVREF.fase.{k * POR_AREA + f}[.]")
            if f in fotos:
                out.append(f"foto:{a}-{fotos[f]}")
        out += [f"log:UVREF.fase.{(k + 1) * POR_AREA + 1}[.]", f"saves:{a},{k + 1}"]
    return out


def cortar(areas, log):
    """as linhas de cada area: comeca na tentativa sem revelar ("nada - ") ou, se a armadilha vem revelada de fabrica (id6006), direto no "acerta" da mecanica dela"""
    cortes, i = [], 0
    for a in areas:
        i = next((k for k in range(i, len(log)) if re.match(rf"nada - |acerta {re.escape(AREAS[a][0])} ", log[k])), len(log))
        cortes.append(i)
        i = next((k for k in range(i, len(log)) if log[k].startswith(f"fim {AREAS[a][0]} ")), i) + 1
        i += i < len(log) and log[i].startswith("nada - ") and log[cortes[-1]].startswith("acerta")  # a 2a tentativa, na mecanica ja desfeita
    return [log[x:y] for x, y in zip(cortes, cortes[1:] + [len(log)])]


def comparar(area, armada, log):
    """[defeito] de uma area; armada = {nome: 0 ou 1} do save, log = anotacoes da biblioteca"""
    mec, mag = AREAS[area]
    if armada.get(mec) is None or armada.get(mag) is None:
        return [f"SEM PROVA: a equipe nao estava em {area} quando gravou"]

    def tem(padrao):
        return any(re.match(padrao, x) for x in log)
    return [t for certo, t in ((tem("nada - "), "sem revelar, a tentativa devia dizer que nao ha nada"),
                               (tem(rf"acerta {re.escape(mec)} \d+ 10") and not armada[mec], f"{mec}: a mecanica nao se desarmou"),
                               (tem(rf"nada {re.escape(mag)} "), f"{mag}: a magica devia recusar a tentativa"),
                               (tem(rf"desfez {re.escape(mag)} ") and not armada[mag], f"{mag}: Dissipar Magia nao a desfez")) if not certo]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--areas", default=",".join(AREAS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    areas, anot = a.areas.lower().split(","), a.destino.parent / (a.destino.name + "-biblioteca.txt")
    if not a.so_comparar:
        from lojas_itens import Leitor
        jogo, fs = Leitor(a.copia), []
        for x in areas:
            c = caixas(jogo.ler(x, "are"))
            fs += fases(x, *(c[n] for n in AREAS[x]))
        spl = a.copia / "override" / f"{d.MINIMA}.SPL"
        if spl.exists() or not a.copia.resolve().name.startswith("_prova"):
            print("SEM PROVA: so numa copia _prova-*, e sem outra prova destas em curso")
            return 2
        anot.unlink(missing_ok=True)
        os.environ["UVABRIU_SO"] = f"{convidados.compilar()} {desarme.compilar()}"
        os.environ.update(UVDESARME_LOG=str(anot), UVDESARME_DADO="10")
        lua = d.r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {d.p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in [*fs, (1000, False, "uvLog('fim')")]) + "}\n"
        try:
            spl.write_bytes(escudo())
            d.p.jogar(a, lua, passos(areas), 5)
        finally:
            spl.unlink(missing_ok=True)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    print(*re.findall(r"UVREF ERRO.*", (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")), sep="\n")
    log = anot.read_text(encoding="utf-8", errors="replace").splitlines() if anot.is_file() else []
    print("biblioteca:", *log, sep="\n  ")
    ruim = {}
    for x, linhas in zip(areas, cortar(areas, log)):
        s = d.v.ultimo(a.destino / "partida" / x)
        if not s:
            ruim[x] = ["SEM PROVA: a partida nao chegou ate aqui"]
        else:
            d.AREA = x.upper()
            ruim[x] = comparar(x, d.ler(s)["armada"], linhas)
        print(f"{JOGO[x[:2]]} ({x}):", "; ".join(ruim[x]) or "certo")
    return 0 if not any(ruim.values()) else 2 if any(t.startswith("SEM PROVA") for r in ruim.values() for t in r) else 1


if __name__ == "__main__":
    sys.exit(main())
