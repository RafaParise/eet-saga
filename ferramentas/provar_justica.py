#!/usr/bin/env python3
"""provar_justica.py - P170, numa COPIA: a passagem secreta da Justica Palida (ZZ57PJ, area ID8009) abre a quem pisa no lugar certo?

A espada fica atras de uma parede (porta AR8009Trap1) que so o gatilho "Hulk Trap 1" abre. O roteiro da area o desliga enquanto Voice_Quest for menor que 2.
  sem     sem a missao da Voz: pisa e a parede fica fechada (e assim no IWD1 comprado)
  com     com a missao feita antes de entrar: a parede abre, a pessoa chega ao recipiente e pega a espada
  volta   entrou sem a missao, saiu, fez a missao, voltou: tem de abrir tambem
Uso: python3 ferramentas/provar_justica.py COPIA DESTINO --base SAVE --equipe SAVE [--casos sem,com,volta] [--so-comparar]     (~1,5 min)
Saida 0 = os tres como acima; 1 = algo diferente; 2 = alguma partida nao acabou.
"""
import argparse
import os
import shutil
import struct
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import porta_dimensional as pd  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_ocultos as po  # noqa: E402
import provar_volta as v  # noqa: E402

E, EU = pn.E, pn.LANCA
AREA, PORTA, ESPADA = "id8009", "AR8009Trap1", (919, 1390)
VAI = "game:SelectAll() C:MoveToArea('ID8009')"
VOZ = E('SetGlobal("Voice_Quest","GLOBAL",2)')


def anda(x, y):
    return E(f'ActionOverride("{EU}",MoveToPoint([{x}.{y}]))')


SALVA = E("SaveGame(1)")
SOME = E(f'ActionOverride(NearestEnemyOf("{EU}"),DestroySelf())') + " " + E("ActionOverride(NearestEnemyOf(Player1),DestroySelf())")  # com inimigo a vista o jogo nao salva
# o console solta a equipe no meio da area, que e DENTRO da sala fechada: os dois saem de la antes
PISA = [(500, E("ActionOverride(Player1,JumpToPoint([1330.1830]))")), (2500, E(f'ActionOverride("{EU}",JumpToPoint([1230.1800]))')), (2500, SALVA), (9000, anda(970, 1715)), (2500, SALVA), *[(400, SOME)] * 8, (9000, anda(*ESPADA)), *[(400, SOME)] * 6, (3000, anda(*ESPADA)),
        (1500, E("MoveViewPoint([919.1374],INSTANT)")), (12000, "uvLog('foto.')"), (2500, SALVA), (1500, "uvLog('salvo.')"), (500, "uvLog('fim')")]
CASOS = {
    "sem": [(800, E('SetGlobal("Voice_Quest","GLOBAL",0)')), (9000, VAI), *PISA],
    "com": [(800, VOZ), (9000, VAI), *PISA],
    "volta": [(800, E('SetGlobal("Voice_Quest","GLOBAL",0)')), (12000, VAI), (8000, "game:SelectAll() C:MoveToArea('ID8001')"), (800, VOZ), (9000, VAI), *PISA],
}
PASSOS = f"{'log:UVREF.foto[.] ' * 3}foto:espada clique:850,541 espera:0.7 clique:644,338 espera:4 foto:bau clique:360,616 espera:1.5 foto:pegou log:UVREF.salvo[.] saves:s0,0 {p.FIM}"


def sem_gente(are):
    """a area sem os moradores (os minotauros matavam a pessoa da prova antes do save); roteiro, gatilhos, portas e a emboscada ficam"""
    b = bytearray(are)
    struct.pack_into("<H", b, 0x58, 0)
    return bytes(b)


def resiste(cre):
    b = bytearray(cre)
    struct.pack_into("<HH", b, 0x24, 20000, 20000)
    return bytes(b)


def do_sav(sav, nome):
    """o arquivo `nome` dentro do BALDUR.SAV, ou None"""
    d, o = sav.read_bytes(), 8
    while o < len(d):
        n, = struct.unpack_from("<I", d, o)
        quem = d[o + 4:o + 4 + n].rstrip(b"\0").decode("latin-1").lower()
        _, tam = struct.unpack_from("<II", d, o + 4 + n)
        o += 12 + n
        if quem == nome:
            return zlib.decompress(d[o:o + tam])
        o += tam
    return None


def aberta(are, nome=PORTA):
    n, o = struct.unpack_from("<II", are, 0xA4)
    for i in range(o, o + 200 * n, 200):
        if are[i:i + 32].split(b"\0")[0].decode("latin-1") == nome:
            return bool(struct.unpack_from("<I", are, i + 40)[0] & 1)
    raise ValueError(f"sem a porta {nome}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if set(a.casos.split(",")) - set(CASOS):
        ap.error(f"caso que nao existe: {a.casos}. Existem: {','.join(CASOS)}")
    casos = {n: CASOS[n] for n in a.casos.split(",")}
    if not a.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        pasta = a.destino / "base"
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(a.base, pasta)
        gam = v.gam_de(pasta)
        gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, resiste(pn.ficha(molde, 2, (20, 0))))])))
        posto = next((x for x in (a.copia / "override").iterdir() if x.name.lower() == f"{AREA}.are"), a.copia / f"override/{AREA}.are")
        tinha, data = (posto.read_bytes(), posto.stat()) if posto.exists() else (None, None)
        try:
            posto.write_bytes(sem_gente(pd.Leitor(a.copia).ler(AREA, "are")))
            for n, x in p.rodar(a.copia, a.destino, casos, dict.fromkeys(casos, PASSOS), base=pasta).items():
                print(*(f"{n}: {y}" for y in x if y.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            if tinha is None:
                posto.unlink(missing_ok=True)
            else:
                posto.write_bytes(tinha)
                os.utime(posto, ns=(data.st_atime_ns, data.st_mtime_ns))
    ruim = falta = 0
    for n in casos:
        onde = [x[EU] for _, x in sorted(po.lugares(a.destino / n).items()) if EU in x]
        savs = sorted((a.destino / n).glob("s*/000000001-*"), key=lambda s: struct.unpack_from("<I", v.gam_de(s).read_bytes(), 8)[0])
        ares = [do_sav(next(x for x in s.iterdir() if x.name.lower() == "baldur.sav"), AREA + ".are") for s in savs]
        if len(onde) != 3 or None in ares:
            print(f"{n}: SEM PROVA ({len(onde)} saves de 3)")
            falta = 1
            continue
        portas = [aberta(d) for d in ares]
        perto = abs(onde[2][0] - ESPADA[0]) < 60 and abs(onde[2][1] - ESPADA[1]) < 60
        pegou = b"ZZ57PJ" in v.gam_de(savs[2]).read_bytes().upper()
        ok = not portas[0] and portas[2] == perto == pegou == (n != "sem")
        ruim |= not ok
        print(f"{'ok' if ok else 'ERRO':5} {n}: parede aberta antes, depois de pisar e no fim: {portas}; a pessoa em {onde}; chegou na espada: {perto}; espada na mochila: {pegou}")
    return 2 if falta else int(ruim)


if __name__ == "__main__":
    sys.exit(main())
