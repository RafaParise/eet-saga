#!/usr/bin/env python3
"""provar_gatilho_do_familiar.py - P82, em partida, numa COPIA: quem nao e da equipe pisa primeiro no gatilho do Templo do Deus Esquecido e a historia para?

Relato publico (Beamdog 10706, 2014, IWD:EE 1.4; entrada-duet/FONTES-MISSOES-QUE-NAO-FECHAM.md): o familiar chega primeiro ao fundo, a regiao se gasta, o diario nao anda e o Arundel nao reconhece a visita.
A regiao "Quest Trigger" da ID3603 (roteiro CARATRG3) so aceita Entered([PC]) e nao tem a marca de rearmar. Uma criatura pisa nela, e depois o protagonista; Heartstone_Stolen tem de ser 0 e depois 1.
  controle: so o protagonista      familiar: antes, uma criatura FAMILIAR (EA 3)      aliado: antes, uma criatura convocada (EA 4)
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_gatilho_do_familiar.py COPIA DESTINO --base SAVE [--so-comparar]     (~1 min e meio cada caso)
Saida 0 = a historia anda nos tres; 1 = ficou presa; 2 = sem prova.
"""
import argparse
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gerar_magias_iwd2 as gm  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402

E, AREA, REGIAO, MARCA = pn.E, "ID3603", "Quest Trigger", "Heartstone_Stolen"
VAI = "if not uvC then uvC = C or CLUAConsole:new() end uvC:MoveToArea('%s')"
CASOS = {"controle": None, "familiar": "FAMILIAR", "aliado": "ALLY"}


def poligono(are):
    """os vertices da regiao do gatilho"""
    o, n = struct.unpack_from("<I", are, 0x5C)[0], struct.unpack_from("<H", are, 0x5A)[0]
    vo = struct.unpack_from("<I", are, 0x7C)[0]
    for z in range(o, o + 0xC4 * n, 0xC4):
        if are[z:z + 32].split(b"\0")[0] == REGIAO.encode():
            q, i = struct.unpack_from("<HI", are, z + 0x2A)
            return [struct.unpack_from("<HH", are, vo + 4 * (i + k)) for k in range(q)]
    raise ValueError(f"{AREA} sem a regiao {REGIAO}")


def dentro(ponto, pol):
    x, y = ponto
    return sum((a[1] > y) != (b[1] > y) and x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]) + a[0] for a, b in zip(pol, pol[1:] + pol[:1])) % 2 == 1


def borda(ponto, pol):
    """distancia do ponto ate o lado mais perto"""
    def lado(a, b):
        dx, dy = b[0] - a[0], b[1] - a[1]
        k = max(0, min(1, ((ponto[0] - a[0]) * dx + (ponto[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1)))
        return ((a[0] + k * dx - ponto[0]) ** 2 + (a[1] + k * dy - ponto[1]) ** 2) ** .5
    return min(lado(a, b) for a, b in zip(pol, pol[1:] + pol[:1]))


def meio(pol):
    """o ponto de dentro mais longe das bordas: o centro cai fora numa regiao em L, e perto da borda quem pisa pode estar fora"""
    xs, ys = [x for x, _ in pol], [y for _, y in pol]
    return max(((x, y) for x in range(min(xs), max(xs), 6) for y in range(min(ys), max(ys), 6) if dentro((x, y), pol)), key=lambda q: borda(q, pol))


def fases(ea, ponto):
    x, y = ponto
    le = f"uvLog('%s ' .. uvLe('{MARCA}'))"
    out = [(1500, "uvLog('comeca')"), (6000, VAI % AREA), (500, le % "chegou")]
    if ea:
        out += [(600, E(f'ActionOverride(Player1,CreateCreature("uvgatilh",[{x}.{y}],0))')), (800, E(f'ActionOverride("uvgatilh",ChangeEnemyAlly(Myself,{ea}))')),
                (600, E('ActionOverride("uvgatilh",MoveToPoint([%d.%d]))' % (x + 200, y))), (3000, "uvLog('pisa')"), (4000, E(f'ActionOverride("uvgatilh",MoveToPoint([{x}.{y}]))')), (500, le % "depois-dele")]
    return out + [(5000, E(f"ActionOverride(Player1,JumpToPoint([{x}.{y}]))")), (4000, E(f"ActionOverride(Player1,MoveToPoint([{x + 12}.{y}]))")), (500, le % "depois-do-heroi"), (500, "uvLog('fim')")]


def ficha(l):
    """uma criatura de verdade, sem roteiros e com nome proprio"""
    b = bytearray(pn.alvo(l, "b"))
    b[0x280:0x2A0] = b"uvgatilh".ljust(32, b"\0")
    return bytes(b)


def julgar(linhas, ea):
    v = {m[1]: int(m[2]) for x in linhas if (m := re.fullmatch(r"(chegou|depois-dele|depois-do-heroi) (\d+)", x))}
    if "fim" not in linhas or v.get("chegou") != 0 or ea and "depois-dele" not in v:
        return 2, f"SEM PROVA: {v}"
    if ea and v["depois-dele"]:
        return 2, "SEM PROVA: a marca subiu sem o protagonista pisar"
    return (0, "a historia anda") if v.get("depois-do-heroi") == 1 else (1, f"PRESA: {MARCA} ficou em 0 com o protagonista no gatilho")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.so_comparar:
        l = gm.Leitor(a.copia)
        ponto = meio(poligono(l.ler(AREA, "are")))
        p.rodar(a.copia, a.destino, {n: fases(ea, ponto) for n, ea in CASOS.items()}, {}, base=a.base, juntos=1, prazo=300, postos={a.copia / "override/uvgatilh.cre": ficha(l)})
    saidas = []
    for n, ea in CASOS.items():
        log = a.destino / n / "jogo.log"
        linhas = [x.split("UVREF ", 1)[1].strip() for x in log.read_text(errors="replace").splitlines() if "UVREF " in x] if log.is_file() else []
        s, texto = julgar(linhas, ea)
        print(f"{n:9} {texto}")
        saidas.append(s)
    if saidas[0]:  # sem o controle em 0, os outros nao dizem nada
        return 2
    return 1 if 1 in saidas else max(saidas)


if __name__ == "__main__":
    sys.exit(main())
