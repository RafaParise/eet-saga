#!/usr/bin/env python3
"""provar_punga.py - P330, em partida, numa COPIA com o componente 2150: a punga em combate.

Cinco da equipe atacam, cada um a sua vitima parada; todo d100 da biblioteca sai 1 (UVPERICIAS_DADO). O que se espera, lido no save e no registro da biblioteca:
  uvt0 ladrao, adaga e mao livre   tira tudo o que pode sair, uma coisa por vez, e nada do que nao pode (chave, armadura, botas, anel, elmo, arma em uso)
  uvt1 bardo, mochila cheia        avisa uma vez e nao tira nada
  uvt2 ladrao de cajado (2 maos)   nem tenta
  uvt3 ladrao contra vitima de nivel 33 com mais Punga que ele   falha, e notado, e a vitima ganha um ataque (efeito da uvpunga no save)
  uvt4 ladrao que mata no golpe do furto   o item existe uma vez so no mundo: com ele ou com o corpo, nunca nos dois
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_punga.py COPIA DESTINO --equipe SAVE [--emprestar PASTA] [--so-comparar]     (~2 min)
--emprestar: pasta com uvsurpr*.spl, uvpunga.spl e uvhistor.txt, postos so durante a prova, para a copia ainda sem o 2150
Saida 0 = certo; 1 = a punga fez outra coisa; 2 = sem prova
"""
import argparse
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados  # noqa: E402
import pericias  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_arma_proibida as ap_  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_volta as v  # noqa: E402

E, M, ARMA = pn.E, ap_.MOCHILA, ap_.ARMA
SAEM = {6: "AMUL14", 7: "BELT01", 17: "CLCK01", M: "POTN08"}
FICAM = {0: "HELM01", 1: "LEAT01", 4: "RING06", 8: "BOOT03", ARMA: "SW1H01", M + 1: "KEY09"}
UNICO = "AMUL02"
GRAVA = (1, 2, 3, 4)  # o efeito da uvpunga dura 6 s e a falha volta a cada ~10: um save so caia no vao (29/12)
CHEIA = {ARMA: "DAGG01", **{M + i: "MISC16" for i in range(16)}}
# classe, Bater Carteiras, itens; e a vitima: itens, vida, nivel
CASOS = ((4, 200, {ARMA: "DAGG01"}, {**SAEM, **FICAM}, 400, 1), (5, 200, CHEIA, {6: "AMUL14"}, 400, 1), (4, 200, {ARMA: "STAF01"}, {6: "AMUL14"}, 400, 1),
         (4, 200, {ARMA: "DAGG01"}, {6: "AMUL14"}, 400, 33), (4, 200, {ARMA: "DAGG01"}, {6: UNICO}, 1, 1))
ONDE = ("1110.630", "1230.720", "1010.700", "1330.640", "1130.790")


def gente(molde, classe, punga, itens):
    b = bytearray(pn.ficha(molde, classe, (20, 0)))
    b[0x6A], b[0x52], b[0x53] = punga, 256 - 10, 2  # punga, TAC0, ataques
    b[0x238] = 9  # sem bonus de dano: a vitima dura a prova
    return ap_.com_itens(b, itens)


def chamado(reg, nome):
    return bytes(reg[:0xC0]) + nome.encode().ljust(32, b"\0") + bytes(reg[0xE0:])


def vitima(l, i, itens, vida, nivel):
    b = bytearray(pn.alvo(l, "a"))
    struct.pack_into("<HH", b, 0x24, vida, vida)
    b[0x234], b[0x6A] = nivel, 250 if nivel > 30 else 5  # com 1 de pericia o ladrao nem tentava: o amuleto pede 80 (29/12)
    b[0x280:0x2A0] = f"uvvit{i}".encode().ljust(32, b"\0")
    n = struct.unpack_from("<I", b, 0x2C8)[0]
    if n:
        struct.pack_into("<I", b, 0x2C8, 0)
    return ap_.com_itens(b, itens)


def fases(segundos):
    fs = [(800, "uvLog('comeca')")] + [(700, E(f'ActionOverride(Player1,CreateCreature("uvmp{i}",[{x}],0))')) for i, x in enumerate(ONDE)]
    fs += [(300, E(f'ActionOverride("uvt{i}",AttackReevaluate("uvvit{i}",3000))')) for i in range(len(CASOS))]
    return fs + [(1000 * segundos, "uvLog('lutando')"), *[(3500, E(f"SaveGame({n})")) for n in GRAVA], (500, "uvLog('fim')")]


def registro(texto):
    """{nome: [(o que, a, b)]}; o nome e o que a pessoa mostra, e pode ter espaco"""
    out = {}
    for x in texto.splitlines():
        c = x.split(None, 4)
        if len(c) >= 5 and c[0].startswith("punga"):
            out.setdefault(c[4].lower(), []).append((c[0], int(c[2]), int(c[3])))
    return out


def comparar(reg, meus, dela, efeito, unicos):
    """reg = registro(); meus e dela = {caso: [itens]} da equipe e das vitimas vivas no save; efeito = a uvpunga esta na vitima 3?; unicos = quantos UNICO ha no mundo. Devolve (saida, linhas)"""
    fez = {i: [x[0] for x in reg.get(f"uvt{i}", [])] for i in range(len(CASOS))}
    if not fez[0] or 0 not in dela:
        return 2, ["SEM PROVA: uvt0 nao tentou nada ou a vitima dele sumiu"]
    ruim, tem = [], set(meus[0])
    ruim += [f"{x} nao foi tirado" for x in SAEM.values() if x not in tem or x in dela[0]]
    ruim += [f"{x} saiu da vitima" for x in FICAM.values() if x in tem or x not in dela[0]]
    ruim += [f"{x} em dobro" for x in SAEM.values() if meus[0].count(x) + dela[0].count(x) > 1]
    if fez[1] != ["punga-cheia"]:
        ruim.append(f"mochila cheia: {fez[1]}, esperado um aviso so")
    if "AMUL14" in meus[1] or "AMUL14" not in dela.get(1, ()):
        ruim.append("mochila cheia: o amuleto sumiu ou entrou")
    if fez[2]:
        ruim.append(f"de cajado, tentou: {fez[2]}")
    if not fez[3] or set(fez[3]) != {"punga-notada"}:
        ruim.append(f"contra nivel 33: {fez[3]}, esperado so falha notada")
    if not efeito:
        ruim.append("a vitima que notou esta sem o efeito da uvpunga no save")
    if "punga-tirou" not in fez[4]:
        return (1 if ruim else 2), ruim + [f"SEM PROVA do golpe que mata: {fez[4]}"]
    if unicos != 1:
        ruim.append(f"{UNICO}: {unicos} no mundo depois do golpe que mata, esperado 1")
    return int(bool(ruim)), ruim or [f"uvt0 tirou {sorted(SAEM.values())} em {len(fez[0])} tentativas e deixou {sorted(FICAM.values())}; mochila cheia avisou uma vez; cajado nao tenta; falha notada {len(fez[3])} vezes, com a uvpunga; no golpe que mata o item ficou um so"]


def jogar(a, log):
    l, over = pn.gm.Leitor(a.copia), a.copia / "override"
    reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
    base = a.destino / "base"
    shutil.rmtree(base, ignore_errors=True)
    shutil.copytree(p.BASE, base)
    gam = v.gam_de(base)
    gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(chamado(reg, f"uvt{k}"), gente(molde, c, x, i)) for k, (c, x, i, *_) in enumerate(CASOS)])))
    postos = {over / f"uvmp{i}.cre": vitima(l, i, *c[3:]) for i, c in enumerate(CASOS)}
    if a.emprestar:
        postos |= {over / f.name: f.read_bytes() for f in sorted(a.emprestar.glob("uv*")) if not (over / f.name).exists()}
    log.unlink(missing_ok=True)
    os.environ.update(UVABRIU_SO=f"{convidados.compilar()} {pericias.compilar()}", UVPERICIAS_LOG=str(log), UVPERICIAS_DADO="1")
    try:
        for f, b in postos.items():
            f.write_bytes(b)
        for x in p.rodar(a.copia, a.destino, {"punga": fases(a.segundos)}, {"punga": f"log:UVREF.lutando espera:4 foto:cedo espera:{a.segundos - 10} foto:tarde log:UVREF.fim saves:s0,0"}, base=base, juntos=1, postos=p.quieto(a.copia))["punga"]:
            if x.startswith(("ERRO", "nao")):
                print(x)
    finally:
        for f in postos:
            f.unlink(missing_ok=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--emprestar", type=Path)
    ap.add_argument("--segundos", type=int, default=60)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    a.destino.mkdir(parents=True, exist_ok=True)
    log = a.destino / "registro.txt"
    if not a.so_comparar:
        jogar(a, log)
    save = next(iter((a.destino / "punga/s0").glob("000000001-*")), None)
    if not save or not log.is_file():
        print("SEM PROVA: a partida nao acabou ou a biblioteca nao entrou")
        return 2
    eles = {v.c.txt(f[0x280:0x2A0]).lower(): f for _, f in v.criados(v.gam_de(save).read_bytes())}
    vit = {int(n[4]): f for n, f in pn.bichos(save) if n.startswith("uvmp")}
    itens = lambda f: list(ap_.ler_itens(f).values())  # noqa: E731
    meus, dela = {i: itens(eles[f"uvt{i}"]) for i in range(len(CASOS)) if f"uvt{i}" in eles}, {i: itens(f) for i, f in vit.items()}
    unicos = sum(x.count(UNICO) for x in (*meus.values(), *dela.values())) + bool(ap_.no_chao(save, UNICO))
    notou = any(True for k in GRAVA for g in (a.destino / "punga/s0").glob(f"00000000{k}-*") for n, f in pn.bichos(g) if pn.efeitos(f, "uvpunga") and n.startswith("uvmp3"))
    s, linhas = comparar(registro(log.read_text(errors="replace")), meus, dela, notou, unicos)
    print(*linhas, sep="\n")
    return s


if __name__ == "__main__":
    sys.exit(main())
