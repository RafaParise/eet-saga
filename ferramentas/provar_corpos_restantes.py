#!/usr/bin/env python3
"""provar_corpos_restantes.py - P377, o que faltava depois do 2650, em partida numa COPIA: cada corpo novo aparece na tela e anda como o corpo que a ficha tinha.

O passo se mede em todo par de corpos da lista, o velho e o novo na mesma partida, ao lado de um homem.
A aparencia se ve em foto: os corpos de numero proprio, 9 por partida, cada um na ficha do jogo, com os itens dela. Quem esta em cada lugar sai na tela e em DESTINO/quem.txt.
O cronometro sozinho NAO basta: em 31/12/2026 os 4 passos deram certo com o corpo invisivel. Olhar as fotos, e na duvida por a ficha no corpo nativo ao lado: --so ver:FICHA=NOVO+FICHA=NATIVO.
Sombra (0x7703 e os dela) e quase transparente tambem no corpo nativo; o vermelho do esqueleto guerreiro e o azul do planetario sao do desenho nativo.
A copia nao precisa ter o componente: os corpos entram so durante a prova, lidos do .tph.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_corpos_restantes.py COPIA DESTINO [--so-comparar] [--so grande,pares,foto-1,ver:FICHA=CORPO+FICHA=CORPO:GEMEO]     ~65 partidas, ~45 s cada; pares = um por par de corpos; par-VELHO-NOVO = so aquele
Saida 0 = todo passo a menos de 8% do velho; 1 = algum fora; 2 = sem prova. A foto (DESTINO/foto-N/parado*.png e anda*.png) quem julga e quem olha.
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corpos_restantes as cr  # noqa: E402
import mesmo_corpo as mc  # noqa: E402
import provar_mesmo_corpo as pm  # noqa: E402
import provar_passo as pp  # noqa: E402

PASSOS = {"grande": "bogre1", "quadrante": "41swyv", "gente": "30dtskel", "antigo": "ktgst1"}  # um de cada tipo de ini
COLUNAS, FILAS = (40, 240, 440), (0, 2, 4)  # 9 lugares: 200 px entre um e outro na fila, uma reta vazia entre as filas
E = pp.E


def ini_com(gemeo, medidas):
    """o ini que o componente faz: o do gemeo com o passo, o circulo e o espaco de antes"""
    for x, v in zip(mc.MEDIDAS, medidas):
        gemeo, n = re.subn(rf"^{x}=\d+", f"{x}={v}", gemeo, flags=re.M)
        assert n == 1, x
    return gemeo


def vivo(b):
    """30dtskel nasce morta (cadaver de cenario): para andar e ser vista em pe, so na prova, ela vive"""
    return b[:0x20] + bytes(4) + b[0x24:]


def grupos(trocas, novos, tem):
    """{foto-N: [(ficha, corpo novo)]}: a primeira ficha da copia que usa cada corpo de numero proprio"""
    quem = [(min(f for f, (_, b) in trocas.items() if b == n and f in tem), n) for n in sorted(novos)]
    k = len(COLUNAS) * len(FILAS)
    return {f"foto-{i // k + 1}": quem[i:i + k] for i in range(0, len(quem), k)}


def pares(trocas, novos, tem, tipo):
    """{par-VELHO-NOVO: ficha}: uma ficha de cada par de corpos da lista. O corpo nativo nem sempre anda pelo move_scale do ini dele (31/12/2026: 0x7702 com 4 anda a 5,7; 0xe050 com 4, a 6,8), e passo igual no ini nao prova nada.
    Fica de fora o par em que a copia nao tem o corpo velho"""
    out = {}
    for f, (de, para) in sorted(trocas.items()):
        if f in tem and f not in PASSOS.values() and tipo(de) and tipo(novos[para][0] if para in novos else para):
            out.setdefault(f"par-{de:04x}-{para:04x}", f)
    return out


def julgar(tempos, trocas, passos=PASSOS):
    """tempos: {caso: {indice: ms}}, 0 o homem, 1 o corpo velho, 2 o novo -> [(certo ou None, texto)]"""
    out = []
    for caso, ficha in passos.items():
        t, (de, para) = tempos.get(caso, {}), trocas[ficha]
        if any(i not in t for i in (0, 1, 2)):
            out.append((None, f"{caso}: {ficha} sem chegada de {[n for i, n in enumerate(('homem', 'velho', 'novo')) if i not in t]}"))
        else:
            out.append((abs(t[1] / t[2] - 1) <= pm.ERRO, f"{caso}: {ficha} no 0x{para:04x} anda a {9 * t[0] / t[2]:.2f}; no 0x{de:04x}, o de antes, a {9 * t[0] / t[1]:.2f}"))
    return out


def fases_foto(retas, n):
    """n fichas paradas em 3 filas de 3, uma foto, e depois 60 px de caminhada para a outra"""
    x, y = retas[0]
    lugar = [(retas[f][0] + c, retas[f][1]) for f in FILAS for c in COLUNAS][:n]
    # o protagonista fica no meio: quem sai do alcance da vista dele nao e desenhado (31/12, dois elementais "sumiram")
    out = [(800, "uvLog('comeca')"), (900, E(f"ActionOverride(Player1,JumpToPoint([{x + COLUNAS[1]}.{retas[1][1]}]))"))]
    out += [(250, E(f'ActionOverride(Player1,CreateCreature("uvpas{i:02}",[{a}.{b}],0))')) for i, (a, b) in enumerate(lugar)]
    out += [(2000, E(f"MoveViewPoint([{x + 240}.{(y + retas[-1][1]) // 2 + 90}],INSTANT)")), (1500, "uvLog('parados')")]
    out += [(6000, " ".join(E(f'ActionOverride("uvpas{i:02}",MoveToPoint([{a + 60}.{b}]))') for i, (a, b) in enumerate(lugar)) + " uvLog('andando')")]
    return out + [(6000, "uvLog('fim')")]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--so", default="")
    a = ap.parse_args(argv)
    q, l = pp.q, pp.Leitor(a.copia.resolve())
    over = a.copia.resolve() / "override"
    trocas, novos = cr.do_tph(cr.TPH.read_text(encoding="utf-8"))
    tem = set(l.nomes("cre"))
    fotos = grupos(trocas, novos, tem)
    todos = PASSOS | pares(trocas, novos, tem, lambda n: (i := pp.corpo(l, n)) and mc.ler_ini(i)["tipo"])
    pede = [c for x in a.so.split(",") if x for c in (sorted(set(todos) - set(PASSOS)) if x == "pares" else [x])]
    medir = {c: f for c, f in todos.items() if not pede or c in pede}
    a.destino.mkdir(parents=True, exist_ok=True)
    (a.destino / "quem.txt").write_text("".join(f"{g} fila {i // 3 + 1} lugar {i % 3 + 1}: {f} 0x{n:04x} {novos[n][1]}\n" for g, v in fotos.items() for i, (f, n) in enumerate(v)))
    if not a.so_comparar:
        inis = {over / f"{n:04x}.ini": ini_com(pp.corpo(l, g), m).encode("latin1") for n, (g, _, m) in novos.items() if not pp.corpo(l, n)}
        molde, homem = q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"), struct.pack("<I", pm.HOMEM)
        base = a.destino / "base"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        area = q.v.c.txt((g := gam.read_bytes())[struct.unpack_from("<I", g, 0x20)[0] + 0x18:][:8]).lower()
        gam.write_bytes(q.mm.forte(g))
        d = l.ler(area, "are")
        o, k = struct.unpack_from("<IH", d, 0x54)
        retas = pp.pistas(pp.pl.ler_busca(l.ler(area + "sr", "bmp")), [struct.unpack_from("<HH", d, o + 272 * i + 0x20) for i in range(k)], 5)
        for caso in pede or (*todos, *fotos):
            postos = dict(inis)
            if caso.startswith("ver:"):  # ate 9 fichas com o corpo que se quiser, para achar a causa de uma foto estranha
                gente = []
                for f, n in (x.split("=") for x in caso[4:].split("+")):
                    n, _, g = n.partition(":")  # CORPO:GEMEO = o numero CORPO com o ini do GEMEO
                    gente.append((f, int(n, 16)))
                    if g:
                        postos[over / f"{n}.ini"] = pp.corpo(l, int(g, 16)).encode("latin1")
                caso = f"ver{sum(x.startswith('ver') for x in fotos) + 1}"
                fotos[caso] = gente
            if caso in todos:
                f = todos[caso]
                for i in (0, 3):  # o primeiro e a regua; o ultimo encosta, e por isso nao conta
                    postos[over / f"uvpas{i:02}.cre"] = q.bicho(molde, f"uvpas{i:02}", ficha={0x28 + j: z for j, z in enumerate(homem)})
                gente, fs = list(zip((f, f), trocas[f])), pp.fases(retas[:4])
                passos = "log:UVREF.andando espera:1 foto:anda1 espera:2 foto:anda2 log:UVREF.fim"
            else:
                gente, fs = fotos[caso], fases_foto(retas, len(fotos[caso]))
                passos = "log:UVREF.parados espera:1 foto:parado log:UVREF.andando espera:1 foto:anda log:UVREF.fim"
            for i, (f, n) in enumerate(gente, int(caso in todos)):
                postos[over / f"uvpas{i:02}.cre"] = pm.andarilho(vivo(l.ler(f, "cre")), n, f"uvpas{i:02}")
            ls = q.p.rodar(a.copia, a.destino, {caso: fs}, {caso: passos}, base=base, juntos=1, postos=postos)[caso]
            (a.destino / f"linhas-{caso}.txt").write_text("\n".join(ls))
    tempos = {}
    for caso in (*medir, *(x for x in fotos if not x.startswith("ver"))):
        f = a.destino / f"linhas-{caso}.txt"
        ls = f.read_text().splitlines() if f.exists() else []
        print(*(f"{caso}: {y}\n" for y in ls if y.startswith(("ERRO", "nao"))), sep="", end="")
        tempos[caso] = pp.chegadas(ls)
    fim = julgar(tempos, trocas, medir)
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'FORA':9} {texto}")
    return 2 if any(ok is None for ok, _ in fim) else int(any(not ok for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
