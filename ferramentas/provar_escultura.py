#!/usr/bin/env python3
"""provar_escultura.py - P322 e P336, em partida, numa COPIA com o 2190 e o 2290: a Escultura de Feitico alcanca o que a magia faz por um subfeitico (efeitos 326 e 146).

Dez magos 12, cada um com UMA magia esculpida (o dobro da duracao, ou 2 dados a mais). No grupo "certa" cada um lanca a sua; no "outra", a do vizinho, e a biblioteca nao pode mudar nada.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_escultura.py COPIA DESTINO --equipe SAVE [--so-comparar]     (~3 min)
Saida 0 = todo efeito esperado mudou, e nenhum na magia nao escolhida; 1 = nao; 2 = sem prova
"""
import argparse
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import classes_do_livro as c  # noqa: E402
import convidados  # noqa: E402
import pericias  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_punga as pp  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = pn.E
DADO, TEMPO, SEM_KIT = 222, 223, 0x4000
# mago: (magia, estado, em quem, efeitos que tem de mudar). Com o dano, o efeito e sempre o 12
CASOS = {"um": {"MENOR": ("SPWI232", TEMPO, "Myself", {28, 30, 84, 85}), "BARREIRA": ("SPWI731", TEMPO, "Myself", {27, 28, 29, 30, 84, 85}), "FOGO": ("SPWI319", TEMPO, "Myself", {30, 84}),
                "FRIO": ("SPWI320", TEMPO, "Myself", {28, 85}), "SONO": ("SPWI116", TEMPO, "ALVO", {39})},
         "dois": {"ESFERA": ("SPWI413", TEMPO, "Myself", {166, 185}), "VAMPIRO": ("SPWI314", DADO, "ALVO", {12}), "ALMAS": ("SPWI628", TEMPO, "ALVO", {10, 15, 44}),
                  "NEVE": ("SPWI204", DADO, "ALVO", {12}), "ESCUDO": ("SPWI114", TEMPO, "Myself", {0})}}
MAGOS = {n: x for g in CASOS.values() for n, x in g.items()}


def pessoa(reg, molde, nome):
    b, r = bytearray(pn.ficha(molde, 1, (12, 0))), bytearray(reg)
    struct.pack_into("<I", b, 0x244, SEM_KIT << 16)
    r[0xC0:0xE0] = nome.encode().ljust(32, b"\0")
    return bytes(r), bytes(b)


def escolha(l, magia, estado):
    """a escolha instalada para o Escudo (SPWI114), com outra magia e outro estado"""
    m = c.montar(l)
    molde = next(b for n, (b, _) in m.spl.items() if n.startswith("uvmg") and any(e[:2] == b"\x48\x01" and struct.unpack_from("<i", e, 8)[0] == TEMPO and e[20:28].split(b"\0")[0] == b"SPWI114" for e in c.so_efeitos(b)))
    return {(ma, es): trocada(molde, ma, es) for ma, es in zip(magia, estado)}


def trocada(b, magia, estado):
    b, e = bytearray(b), struct.unpack_from("<I", b, 0x6A)[0]
    for i in range(e, len(b) - 47, 48):
        if b[i:i + 2] == b"\x48\x01" and struct.unpack_from("<i", b, i + 8)[0] in (DADO, TEMPO):
            struct.pack_into("<i", b, i + 8, estado)
            b[i + 20:i + 28] = magia.encode().ljust(8, b"\0")
    return bytes(b)


def fases(nomes, outra):
    nomes = list(nomes)
    fs = [(800, "uvLog('comeca')"), (1500, " ".join(E(f'ActionOverride(Player1,CreateCreature("uvmp{i}",[{x}],0))') for i, x in enumerate(pp.ONDE[:len(nomes)]))),
          (1500, " ".join(E(f'ActionOverride("uvt{i}",ApplySpellRES("uvesc{list(MAGOS).index(n)}",Myself))') for i, n in enumerate(nomes)))]
    magia = {i: MAGOS[nomes[(i + outra) % len(nomes)]] for i in range(len(nomes))}
    fs += [(3500, E(f'ActionOverride("uvt{i}",ForceSpellRES("{m}",{q if q == "Myself" else chr(34) + f"uvvit{i}" + chr(34)}))')) for i, (m, _, q, _) in magia.items()]
    return fs + [(2500, "uvLog('meio')"), (500, "uvLog('fim')")]


def comparar(texto):
    """{grupo: registro da biblioteca} -> (saida, linhas)"""
    linhas, s = [], 0
    if not all(texto.get(g, "").strip() for g in ("um", "dois")):
        return 2, ["SEM PROVA: a biblioteca nao anotou nada"]
    for g, nomes in CASOS.items():
        for sufixo in ("", "-outra"):
            vistos = {}
            for x in texto.get(g + sufixo, "").splitlines():
                w = x.split(None, 4)
                if len(w) == 5 and w[0] in ("esculpe-dado", "esculpe-tempo"):
                    vistos.setdefault((w[4].strip(), w[0]), set()).add(12 if w[0] == "esculpe-dado" else int(w[2]))
            for nome, (magia, estado, _, quer) in nomes.items():
                tem = set().union(*(x for (n, _), x in vistos.items() if n == nome))
                certo = not tem if sufixo else quer <= tem
                s = s if certo else 1
                linhas.append(f"{'certo ' if certo else 'ERRADO'} {nome}{sufixo} ({magia}): mudou {sorted(tem)}, esperado {'nada' if sufixo else sorted(quer)}")
    return s, linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so", choices=list(CASOS), help="refaz so este grupo; o outro fica com o registro da vez anterior")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    a.destino.mkdir(parents=True, exist_ok=True)
    registros = {g + s: a.destino / f"registro-{g}{s}.txt" for g in CASOS for s in ("", "-outra")}
    if not a.so_comparar:
        l = Leitor(a.copia)
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        feitos = escolha(l, [x[0] for x in MAGOS.values()], [x[1] for x in MAGOS.values()])
        postos = {a.copia / f"override/uvesc{i}.spl": feitos[x[0], x[1]] for i, x in enumerate(MAGOS.values())}
        for i in range(5):
            postos[a.copia / f"override/uvmp{i}.cre"] = bytes(pp.vitima(l, i, {}, 3 if i == 2 else 60, 1))  # a do Devorador de Almas morre: so ai ele age
        if any(f.exists() for f in postos):
            sys.exit("outra prova esta com a copia")
        so = f"{convidados.compilar()} {pericias.compilar()}"
        try:
            for f, b in postos.items():
                f.write_bytes(b)
            for g, log in registros.items():
                if a.so and g.split("-")[0] != a.so:
                    continue
                log.unlink(missing_ok=True)
                nomes, outra = CASOS[g.split("-")[0]], int("-" in g)
                base = a.destino / f"base-{g}"
                shutil.rmtree(base, ignore_errors=True)
                shutil.copytree(p.BASE, base)
                gam = v.gam_de(base)
                gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [pessoa(reg, molde, n) for n in nomes])))
                os.environ.update(UVABRIU_SO=so, UVPERICIAS_LOG=str(log))
                res = p.rodar(a.copia, a.destino, {g: fases(nomes, outra)}, {g: "log:UVREF.comeca log:UVREF.meio foto:escultura log:UVREF.fim"}, base={g: base}, juntos=1)
                print(*(f"{g}: {x}" for x in res[g] if x.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for f in postos:
                f.unlink(missing_ok=True)
    s, linhas = comparar({g: f.read_text(errors="replace") if f.is_file() else "" for g, f in registros.items()})
    print(*linhas, sep="\n")
    return s


if __name__ == "__main__":
    sys.exit(main())
