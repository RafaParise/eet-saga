#!/usr/bin/env python3
"""provar_modelos.py - P393, componente 2760, em partida numa COPIA: o corpo de numero 0x5000 contra o de numero 0x6000 da mesma ficha, e os dois svirfneblin escuros, que vieram sem desenho.

  gente, bichos   pares lado a lado, o velho a esquerda e o novo a direita: parados, os mesmos gestos no mesmo instante, um batendo no outro, morrendo e mortos. Fotos: quem julga e o olho
  anda-VELHO-NOVO os dois na mesma reta, com um homem de regua: o passo sai em numero
  save-5100, save-6100   a mesma gravacao com o protagonista em cada numero, escolhido (circulo) e no inventario; e a gravacao com o numero velho abrindo sem o nome dele no animate.ids
Em todas, o animate.ids da prova ja vem sem os nomes _LOW: o .ini do numero velho fica. Nada disto fica na copia.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_modelos.py COPIA DESTINO [--so CASO,CASO] [--so-comparar]     8 partidas, ~1 min cada
Saida 0 = passos iguais e nenhuma linha de erro; 1 = algum passo fora; 2 = sem prova.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_corpos_restantes as pc  # noqa: E402
import provar_mesmo_corpo as pm  # noqa: E402
import provar_passo as pp  # noqa: E402
from chave_jogo import K  # noqa: E402
from modelos_unidos import IWD, desenhos, sem_nomes  # noqa: E402

E = pp.E
# (ficha do jogo, corpo velho, corpo novo)
GENTE = [("alar", 0x5100, 0x6100), ("bruenor", 0x5102, 0x6102), ("c6regis", 0x5303, 0x6303), ("magcle20", 0x5210, 0x6210), ("chalpc10", 0x5110, 0x6110), ("vara", 0x5013, 0x6013)]
BICHOS = [("deepgnun", 0xE259, 0xE263), ("callard", 0xE25A, 0xE264)]
ANDAM = [GENTE[0], GENTE[2], GENTE[3], BICHOS[1]]
GESTOS = [("parado", 7), ("talho", 11), ("reves", 12), ("estocada", 13), ("tiro", 8), ("conjura", 3), ("lanca", 2), ("dano", 4), ("dorme", 16)]
COLUNAS, FILAS = (70, 330), (0, 2, 4)  # dois pares por fila


def lutador(b, num, nome):
    """a ficha com o corpo pedido, neutra, sem roteiro, viva e com vida para apanhar"""
    b = bytearray(pm.andarilho(pc.vivo(b), num, nome))
    struct.pack_into("<HH", b, 0x24, 200, 200)
    return bytes(b)


def lugares(retas, n):
    return [(retas[f][0] + c, retas[f][1]) for f in FILAS for c in COLUNAS][:n]


def fases_pares(retas, n):
    lug = lugares(retas, n)
    todos = [f"uvpas{i:02}" for i in range(2 * n)]
    x, y = retas[0]
    meio = retas[len(retas) // 2]
    out = [(800, "uvLog('comeca')"), (900, E(f"ActionOverride(Player1,JumpToPoint([{x + 210}.{meio[1]}]))"))]
    for i, (a, b) in enumerate(lug):
        out += [(200, E(f'ActionOverride(Player1,CreateCreature("uvpas{2 * i + j:02}",[{a + 56 * j}.{b}],0))')) for j in (0, 1)]
    out += [(2500, E(f"MoveViewPoint([{x + 240}.{(y + retas[-1][1]) // 2 + 90}],INSTANT)"))]
    for nome, seq in GESTOS:
        out += [(350, " ".join(E(f'ActionOverride("{t}",SetSequence({seq}))') for t in todos)), (1900, f"uvLog('g-{nome}')")]
    out += [(1500, " ".join(E(f'ActionOverride("{todos[i]}",Attack("{todos[i ^ 1]}"))') for i in range(2 * n)))]
    out += [(1700, f"uvLog('duelo-{i}')") for i in range(1, 6)]
    out += [(450, " ".join(E(f'ActionOverride("{t}",Kill(Myself))') for t in todos)), (3000, "uvLog('morrendo')"), (2500, "uvLog('mortos')")]
    return out + [(500, "uvLog('fim')")]


PASSOS_PARES = " ".join([f"log:UVREF.g-{n} foto:g-{n}" for n, _ in GESTOS] + [f"log:UVREF.duelo-{i} foto:duelo-{i}" for i in range(1, 6)] + ["log:UVREF.morrendo foto:morrendo log:UVREF.mortos foto:mortos log:UVREF.fim"])


def do_heroi(gam, num):
    """a gravacao com o protagonista no corpo `num`"""
    b = bytearray(gam)
    o = struct.unpack_from("<I", b, 0x20)[0]
    cre = struct.unpack_from("<I", b, o + 4)[0]
    if b[cre:cre + 4] != b"CRE ":
        raise ValueError("ficha do protagonista fora do lugar")
    struct.pack_into("<I", b, cre + 0x28, num)
    return bytes(b)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", default="")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    q, l = pp.q, pp.Leitor(a.copia.resolve())
    over = a.copia.resolve() / "override"
    anda = {f"anda-{v:04x}-{n:04x}": (f, v, n) for f, v, n in ANDAM}
    casos = ["gente", "bichos", *anda, "save-5100", "save-6100"]
    pede = a.so.split(",") if a.so else casos
    if fora := set(pede) - set(casos):
        ap.error(f"caso {fora}: ha {casos}")
    a.destino.mkdir(parents=True, exist_ok=True)
    if not a.so_comparar:
        comuns = {over / "animate.ids": sem_nomes(l.ler("animate", "ids")), **{over / n: b for n, b in desenhos(K(IWD)).items()}}
        base = a.destino / "base"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        area = q.v.c.txt((g := gam.read_bytes())[struct.unpack_from("<I", g, 0x20)[0] + 0x18:][:8]).lower()
        g = q.mm.forte(g)
        d = l.ler(area, "are")
        o, k = struct.unpack_from("<IH", d, 0x54)
        retas = pp.pistas(pp.pl.ler_busca(l.ler(area + "sr", "bmp")), [struct.unpack_from("<HH", d, o + 272 * i + 0x20) for i in range(k)], 5)
        molde, homem = q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"), struct.pack("<I", pm.HOMEM)
        for caso in pede:
            postos = dict(comuns)
            gam.write_bytes(g)
            if caso.startswith("save-"):
                gam.write_bytes(do_heroi(g, int(caso[5:], 16)))
                fs = [(1500, "uvLog('comeca')"), (2500, "game:SelectAll() game:CenterOnGroupLeader()"), (6000, "uvLog('escolhido')"), (500, "uvLog('fim')")]
                passos = "log:UVREF.escolhido espera:1 foto:escolhido tecla:i espera:2 foto:inventario tecla:i log:UVREF.fim"
            elif caso in anda:
                f, v, n = anda[caso]
                for i in (0, 3):
                    postos[over / f"uvpas{i:02}.cre"] = q.bicho(molde, f"uvpas{i:02}", ficha={0x28 + j: z for j, z in enumerate(homem)})
                for i, c in ((1, v), (2, n)):
                    postos[over / f"uvpas{i:02}.cre"] = pm.andarilho(pc.vivo(l.ler(f, "cre")), c, f"uvpas{i:02}")
                fs, passos = pp.fases(retas[:4]), "log:UVREF.andando espera:1 foto:anda1 espera:2 foto:anda2 log:UVREF.fim"
            else:
                trios = GENTE if caso == "gente" else BICHOS
                for i, (f, *corpos) in enumerate(trios):
                    for j, c in enumerate(corpos):
                        postos[over / f"uvpas{2 * i + j:02}.cre"] = lutador(l.ler(f, "cre"), c, f"uvpas{2 * i + j:02}")
                fs, passos = fases_pares(retas, len(trios)), PASSOS_PARES
            ls = q.p.rodar(a.copia, a.destino, {caso: fs}, {caso: passos}, base=base, juntos=1, postos=postos)[caso]
            (a.destino / f"linhas-{caso}.txt").write_text("\n".join(ls))
    pior = 0
    tempos = {}
    for caso in pede:
        f = a.destino / f"linhas-{caso}.txt"
        ls = f.read_text().splitlines() if f.exists() else ["ERRO sem partida"]
        ruins = [y for y in ls if y.startswith(("ERRO", "nao"))]
        acabou = "fim" in ls and not ruins
        print(f"{'certo' if acabou else 'SEM PROVA':9} {caso}: a partida {'acabou' if acabou else 'nao acabou'}", *ruins, sep="\n   " if ruins else "")
        pior = max(pior, 0 if acabou else 2)
        tempos[caso] = pp.chegadas(ls)
    for ok, texto in pc.julgar(tempos, {f: (v, n) for f, v, n in ANDAM}, {c: anda[c][0] for c in pede if c in anda}):
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'FORA':9} {texto}")
        pior = max(pior, 2 if ok is None else int(not ok))
    return pior


if __name__ == "__main__":
    sys.exit(main())
