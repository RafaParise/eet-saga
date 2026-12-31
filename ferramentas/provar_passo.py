#!/usr/bin/env python3
"""provar_passo.py - P376: quanto cada corpo anda de verdade em partida, numa COPIA. A regua e o homem (0x6100, move_scale 9).

Todos andam a mesma reta, juntos e a vista, e cada um poe uma variavel ao chegar; o tempo do homem dividido pelo dela, vezes 9, e o passo dela.
A posicao gravada no save NAO serve (30/12): ela anda em degraus, e quem esta fora da tela anda menos; quatro corpos com passo 4 a 6 deram o mesmo numero.
Caso = CORPO (o ini que a copia tem) ou NUMERO=CORPO:PASSO (um corpo novo, so durante a prova, com o ini do outro e o passo pedido), ou CORPO:PASSO (o proprio, com outro passo).
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_passo.py COPIA DESTINO CASO... [--so-comparar]     ~1 min e meio; ate 3 casos por partida
Saida 0 = todos a menos de 8% do passo do ini; 1 = algum fora; 2 = sem prova (nao chegou).
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl  # noqa: E402
import provar_resistencias as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E, HOMEM, ERRO = q.E, 0x6100, 0.08
FOLGA, ALTURA = 8, 440  # colunas que uma pista pode sair da outra; pixels de tela acima da barra
FECHADO = {0, 8, 10, 12, 13, 14}
COMPRIDO, LINHA, ESPERA = 480, 72, 14  # a reta, a distancia de uma pista a outra, e quantos segundos se espera a chegada
INI = 0x802


def corpo(l, num):
    f = f"{num:04x}.ini"
    b = l.over[f].read_bytes() if f in l.over else l.jogo.conteudo(f[:4], INI)
    return b.decode("latin1") if b else None


def passo(ini):
    m = re.search(r"^move_scale\s*=\s*([\d.]+)", ini, re.M)
    return float(m[1]) if m else 0.0


def ler_caso(l, texto):
    """(numero do corpo, passo pedido, ini a por ou None)"""
    m = re.fullmatch(r"(?:([0-9a-fA-F]{4})=)?([0-9a-fA-F]{4})(?::([\d.]+))?", texto.removeprefix("0x"))
    if not m or m[1] and not m[3]:
        raise ValueError(f"caso {texto}: CORPO, CORPO:PASSO ou NUMERO=CORPO:PASSO")
    ini = corpo(l, int(m[2], 16))
    if not ini:
        raise ValueError(f"caso {texto}: a copia nao tem {m[2]}.ini")
    if not m[3]:
        return int(m[2], 16), passo(ini), None
    if m[1] and corpo(l, int(m[1], 16)):
        raise ValueError(f"caso {texto}: o numero {m[1]} ja e de outro corpo")
    return int(m[1] or m[2], 16), float(m[3]), re.sub(r"^move_scale[^\r\n]*", f"move_scale={m[3]}", ini, count=1, flags=re.M)


def pistas(m, atores, n):
    """[(x, y)] do comeco de n retas livres no mapa de busca, longe de quem ja esta la e JUNTAS, para caberem na tela.
    No olho, a casa e o muro paravam todo mundo; espalhadas, quem ficou fora da tela andou 112 px enquanto o igual a vista andou 280 (30/12)"""
    larg, h, w = COMPRIDO // 16 + 4, len(m), len(m[0])
    livre = [[c not in FECHADO for c in li] for li in m]
    for a, b in atores:
        for y in range(max(0, b // 12 - 3), min(h, b // 12 + 4)):
            for x in range(max(0, a // 16 - 2), min(w, a // 16 + 3)):
                livre[y][x] = False
    comeca = {}  # linha -> colunas em que cabe uma reta
    for y in range(3, h - 3):
        run = 0
        for x in range(2, w - 2):
            run = run + 1 if livre[y - 1][x] and livre[y][x] and livre[y + 1][x] else 0
            if run >= larg:
                comeca.setdefault(y, set()).add(x - larg + 1)
    melhor = None
    for x0 in range(2, w - larg, 4):
        ys = []
        for y in sorted(comeca):
            if (not ys or y - ys[-1][1] >= LINHA // 12) and (perto := [x for x in comeca[y] if abs(x - x0) <= FOLGA]):
                ys.append((min(perto, key=lambda x: abs(x - x0)), y))
        for i in range(len(ys) - n + 1):
            alto = ys[i + n - 1][1] - ys[i][1]
            if melhor is None or alto < melhor[0]:
                melhor = alto, ys[i:i + n]
    if melhor is None or 12 * melhor[0] > ALTURA:
        raise ValueError(f"a area nao tem {n} retas livres que caibam na tela")
    return [(16 * (x + 2), 12 * y + 6) for x, y in melhor[1]]


def fases(retas):
    x, y = retas[0]
    out = [(800, "uvLog('comeca')"), (900, E(f"ActionOverride(Player1,JumpToPoint([{x + COMPRIDO // 2}.{y - 40}]))"))]
    out += [(250, E(f'ActionOverride(Player1,CreateCreature("uvpas{i:02}",[{x}.{y}],0))')) for i, (x, y) in enumerate(retas)]
    out += [(2000, E(f"MoveViewPoint([{x + 240}.{(y + retas[-1][1]) // 2 + 90}],INSTANT)"))]
    for i, (x, y) in enumerate(retas):  # o segundo mando entra na fila atras do primeiro
        out[-1] = (out[-1][0], out[-1][1] + E(f'SetGlobal("uvpas{i:02}","GLOBAL",0)'))
    out += [(100, "uvT0 = Infinity_GetClockTicks() uvCh = {} " + " ".join(E(f'ActionOverride("uvpas{i:02}",MoveToPoint([{x + COMPRIDO}.{y}]))') + E(f'ActionOverride("uvpas{i:02}",SetGlobal("uvpas{i:02}","GLOBAL",1))')
                                                                 for i, (x, y) in enumerate(retas)) + " uvLog('andando')")]
    olha = (f"for i = 0, {len(retas) - 1} do local n = string.format('uvpas%02d', i) if not uvCh[n] and uvLe(n) == 1 then uvCh[n] = 1 uvLog('chegou ' .. n .. ' ' .. (Infinity_GetClockTicks() - uvT0)) end end")
    return out + [(100, olha)] * (10 * ESPERA) + [(400, "uvLog('fim')")]


def chegadas(linhas):
    """{indice: ms} das linhas 'chegou uvpasNN MS'"""
    return {int(m[1]): int(float(m[2])) for x in linhas if (m := re.search(r"chegou uvpas(\d\d) ([\d.]+)", x))}


def julgar(quer, tempos):
    """[(certo? ou None, texto)] por criatura; a 0 e o homem. quer = [(corpo, passo pedido)]; tempos = {indice: ms}"""
    if not tempos.get(0):
        return [(None, "o homem nao chegou")]
    out = []
    for i, (num, p) in enumerate(quer):
        if not (t := tempos.get(i)):
            out.append((None, f"0x{num:04x} pedido {p:g}: nao chegou"))
            continue
        m = 9 * tempos[0] / t
        out.append((abs(m - p) <= ERRO * p, f"0x{num:04x} pedido {p:g}: {t / 1000:.1f} s, passo {m:.2f}"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("casos", nargs="+")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if len(a.casos) > 3:
        ap.error("ate 3 casos por partida: com mais, os corpos grandes se empurram e o ultimo cai na encosta (30/12)")
    l = Leitor(a.copia.resolve())
    try:
        casos = [ler_caso(l, t) for t in (f"{HOMEM:04x}", *a.casos)]
    except ValueError as e:
        ap.error(str(e))
    over, postos = a.copia.resolve() / "override", {}
    molde = q.mm.alvo(q.mm.gm.Leitor(a.copia), "a")
    for i, (num, _, ini) in enumerate(casos):
        postos[over / f"uvpas{i:02}.cre"] = q.bicho(molde, f"uvpas{i:02}", ficha={0x28 + k: z for k, z in enumerate(struct.pack("<I", num))})
        if ini:
            postos[over / f"{num:04x}.ini"] = ini.encode("latin1")
    gam = q.v.gam_de(q.p.BASE).read_bytes()
    area = q.v.c.txt(gam[struct.unpack_from("<I", gam, 0x20)[0] + 0x18:][:8]).lower()
    d = l.ler(area, "are")
    o, n = struct.unpack_from("<IH", d, 0x54)
    retas = pistas(pl.ler_busca(l.ler(area + "sr", "bmp")), [struct.unpack_from("<HH", d, o + 272 * i + 0x20) for i in range(n)], 5)[:len(casos)]  # a 5a pista e encosta: ate um homem faz metade nela
    if not a.so_comparar:
        base = a.destino / "base"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        ls = q.p.rodar(a.copia, a.destino, {"passo": fases(retas)}, {"passo": "log:UVREF.andando espera:2 foto:anda log:UVREF.fim"}, base=base, juntos=1, postos=postos)["passo"]
        (a.destino / "linhas.txt").write_text("\n".join(ls))
    ls = (a.destino / "linhas.txt").read_text().splitlines()
    print(*(y for y in ls if y.startswith(("ERRO", "nao"))), sep="\n", end="")
    fim = julgar([(n, p) for n, p, _ in casos], chegadas(ls))
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'FORA':9} {texto}")
    return 2 if any(ok is None for ok, _ in fim) else int(any(not ok for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
