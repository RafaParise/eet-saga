#!/usr/bin/env python3
"""provar_protagonista.py - P302, em partida, numa COPIA com o componente 2060: quem puxa conversa com a equipe passa pelo outro, que esta perto, e fala com o protagonista, que esta longe.

Uma pessoa REAL por campanha (roteiro, conversa e lugar do jogo) e tres situacoes de borda com a mesma pessoa do BG1: protagonista invisivel, dormindo, e num canto sem caminho.
O protagonista chega primeiro, longe e sem ser visto; o outro chega depois, ao lado da pessoa. Quem recebeu a conversa ganha uma marca (LastTalkedToBy), lida no save.
Uso: ~/.cache/eet-vaga.sh python3 -u ferramentas/provar_protagonista.py COPIA DESTINO --base SAVE --equipe SAVE [--casos bg1,semcaminho] [--so-comparar]     (~1 min por caso)
Saida 0 = em todos a conversa aconteceu e com quem devia; 1 = com a pessoa errada, ou ninguem falou; 2 = alguma partida nao acabou. Sem o 2060 os de campanha tem de sair ERRO.
"""
import argparse
import collections
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import posicoes_livres as pl  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = r.eval_
# caso: (area, ficha, quem tem de receber a conversa). "um dos dois" = o que importa e nao ficar presa
CASOS = {"bg1": ("BG0123", "RAHVIN", "protagonista"), "sod": ("BD5100", "BDFERRUS", "protagonista"), "iwd1": ("IW4100", "41INGRAT", "protagonista"), "iwd2": ("ID4004", "MWATER", "protagonista"),
         "bg2": ("AR1100", "VALRAN01", "protagonista"), "tob": ("AR5006", "SARVAM01", "protagonista"), "bp2": ("OH4100", "OHRHGUA1", "protagonista"),
         "invisivel": ("BG0123", "RAHVIN", "um dos dois"), "dormindo": ("BG0123", "RAHVIN", "outro"), "semcaminho": ("BG0123", "RAHVIN", "um dos dois")}
PERTO, LONGE = 7, 32  # casas do mapa de busca (16x12), pelo caminho
FALA = """
uvPrimeira = true
function uvFala()
  local t = Infinity_GetClockTicks()
  if uvPrimeira then uvPrimeira = false uvDito = t + 3500 uvLog('falou.') return '' end
  if t - uvDito < 700 then return '' end
  uvDito = t
  local n = #worldPlayerDialogChoices
  if n > 0 then worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[n].marker) else worldScreen:StepDialog() end
  return ''
end
"""


def distancias(livre, inicio):
    d, fila = {inicio: 0}, collections.deque([inicio])
    while fila:
        c = fila.popleft()
        for n in pl.vizinhos(c):
            if n in livre and n not in d:
                d[n] = d[c] + 1
                fila.append(n)
    return d


def lugares(busca, pessoa, caso, saidas=()):
    """(ponto do protagonista, ponto do outro), em pontos do jogo; None se a area nao serve"""
    livre = {(x, y) for y, l in enumerate(busca) for x, c in enumerate(l) if c not in pl.BLOQUEADO}
    aberta = {c for c in livre if all((c[0] + i, c[1] + j) in livre for i in (-1, 0, 1) for j in (-1, 0, 1))}
    fora = {c for c in aberta if all(pl.fora_da_caixa(pl.centro(c), cx, 40) for cx in saidas)}  # longe de porta de saida
    eu = min(livre, key=lambda c: pl.dist(pl.centro(c), pessoa))
    d = distancias(livre, eu)
    perto = min((c for c in fora if 4 <= d.get(c, 0)), key=lambda c: (abs(d[c] - PERTO), c), default=None)
    if caso == "semcaminho":  # um canto fechado, o mais perto da pessoa
        longe = min((c for c in aberta if c not in d), key=lambda c: pl.dist(pl.centro(c), pessoa), default=None)
    else:
        longe = min((c for c in fora if d.get(c, 0) > 2 * PERTO), key=lambda c: (abs(d[c] - LONGE), c), default=None)
    return (pl.centro(longe), pl.centro(perto)) if perto and longe else None


def pessoa_da_area(d, ficha):
    o, n = struct.unpack_from("<IH", d, 0x54)
    for z in range(o, o + 272 * n, 272):
        if v.c.txt(d[z + 0x80:z + 0x88]).upper() == ficha:
            return struct.unpack_from("<HH", d, z + 0x20)
    raise ValueError(f"{ficha} nao esta na area")


def sono(magia):
    """a Invisibilidade do jogo com o efeito trocado por sono (39), 5 minutos: um golpe certo, sem salvamento"""
    b = bytearray(magia)
    o, = struct.unpack_from("<I", b, 0x6A)
    for z in range(o, len(b) - 47, 48):
        op, = struct.unpack_from("<H", b, z)
        if op == 20:
            struct.pack_into("<H", b, z, 39)
            struct.pack_into("<II", b, z + 4, 0, 0)
            struct.pack_into("<I", b, z + 14, 300)
        else:
            struct.pack_into("<H", b, z, 0xFFFF & 139)
            b[z + 18:z + 20] = bytes(2)  # nunca acontece
    return bytes(b)


def comeca_em(gam, area, onde):
    """o save com a equipe toda ja na area, naquele ponto: viajar no meio deixa a camera na area antiga, e olhar para quem saiu dela derruba o jogo (28/12, 10 de 10)"""
    b = bytearray(gam)
    for z in (0x40, 0x58):
        b[z:z + 8] = area.encode().ljust(8, b"\0")
    o, n = struct.unpack_from("<II", b, 0x20)
    for z in range(o, o + 352 * n, 352):
        b[z + 0x18:z + 0x20] = area.encode().ljust(8, b"\0")
        struct.pack_into("<HHHH", b, z + 0x20, *onde, max(0, onde[0] - 640), max(0, onde[1] - 360))
    return bytes(b)


def fases(caso, nome, longe, perto):
    olha = lambda onde: E(f"MoveViewPoint([{onde[0]}.{onde[1]}],INSTANT)")  # noqa: E731
    marca = E(f'ActionOverride("{nome}",GiveItemCreate("uvmarca",LastTalkedToBy(Myself),1,0,0))')
    feito = {"invisivel": [(2500, E('ActionOverride(Player1,ReallyForceSpellRES("SPWI206",Player1))'))], "dormindo": [(2500, E('ActionOverride(Player1,ReallyForceSpellRES("uvsono",Player1))'))]}.get(caso, [])
    # vida minima 1 nos tres: o bando do Rahvin matou a equipe antes do fim (28/12) e a partida acabou no video da derrota
    vive = " ".join(E(f"ActionOverride(Player1,ApplySpellRES(\"UVRVIVE\",{q}))") for q in ("Player1", "Player2", f'"{nome}"'))
    return [(1500, olha(longe) + " " + vive), *feito, (500, "uvLog('chegou.')"), (500, E(f'ActionOverride(Player2,JumpToPoint([{perto[0]}.{perto[1]}]))') + " " + olha(perto)),
            (30000, "uvLog('espera.')"), (2500, marca), (4000, E("SaveGame(1)")), (500, "uvLog('fim')")]


PASSOS = "log:UVREF.chegou[.] foto:chegou log:UVREF.falou[.] espera:0.5 foto:conversa log:UVREF.fim foto:fim saves:s0,0"


def equipe(g):
    """{lugar na equipe: ficha}"""
    o, n = struct.unpack_from("<II", g, 0x20)
    out = {}
    for z in range(o, o + 352 * n, 352):
        lugar, c, t = struct.unpack_from("<HII", g, z + 2)
        out[lugar] = g[c:c + t]
    return out


def quem(g):
    com = [i for i, f in equipe(g).items() if b"UVMARCA" in f.upper()]
    return {(): "ninguem", (0,): "protagonista", (1,): "outro"}.get(tuple(com), f"lugares {com}")


def julgar(caso, achado):
    quer = CASOS[caso][2]
    return achado in ("protagonista", "outro") if quer == "um dos dois" else achado == quer


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, casos = a.copia.resolve(), a.casos.split(",")
    if not a.so_comparar:
        l, fs, onde_de, postos = Leitor(a.copia), {}, {}, {"uvmarca.itm": None, "uvsono.spl": None, "uvrvive.spl": None}
        postos["uvmarca.itm"], postos["uvsono.spl"] = l.ler("misc07", "itm"), sono(l.ler("spwi206", "spl"))
        sys.path.insert(1, str(Path.home() / "Projetos/univo-core/entregas-eet"))
        from medir_regras_combate import magias  # noqa: PLC0415
        postos["uvrvive.spl"] = magias()["UVRVIVE"]
        for c in casos:
            area, ficha, _ = CASOS[c]
            d, cre = l.ler(area.lower(), "are"), bytearray(l.ler(ficha.lower(), "cre"))
            nome = v.c.txt(cre[0x280:0x2A0])
            if not nome or nome.upper() == "NONE":  # sem nome de roteiro nao da para lhe pedir a marca
                nome = f"uvp{c}"
                cre[0x280:0x2A0] = nome.encode().ljust(32, b"\0")
                postos[f"{ficha.lower()}.cre"] = bytes(cre)
            onde = lugares(pl.ler_busca(l.ler(area.lower() + "sr", "bmp")), pessoa_da_area(d, ficha), c, pl.ler_area(d)["caixas"])
            if not onde:
                sys.exit(f"{c}: a area {area} nao tem lugar para a prova")
            print(f"{c}: {ficha} em {area} {pessoa_da_area(d, ficha)}, protagonista {onde[0]}, outro {onde[1]}")
            fs[c], onde_de[c] = fases(c, nome, *onde), (area, onde[0])
        bases = {}
        for c, lugar in onde_de.items():
            bases[c] = a.destino / f"base-{c}"
            shutil.rmtree(bases[c], ignore_errors=True)
            shutil.copytree(a.base, bases[c])
            gam = v.gam_de(bases[c])
            gam.write_bytes(comeca_em(pn.forte(v.montar(gam.read_bytes(), v.criados(v.gam_de(a.equipe).read_bytes())[:1])), *lugar))
        antes = {n: (f.read_bytes() if (f := a.copia / "override" / n).is_file() else None) for n in postos}
        try:
            for n, b in postos.items():
                (a.copia / "override" / n).write_bytes(b)
            for c, linhas in p.rodar(a.copia, a.destino, fs, dict.fromkeys(fs, PASSOS), base=bases, juntos=1, ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, extra=FALA).items():
                print(*(f"{c}: {x[:200]}" for x in linhas if x.startswith(("ERRO", "nao"))), sep="\n", end="")
        finally:
            for n, b in antes.items():
                f = a.copia / "override" / n
                f.unlink(missing_ok=True) if b is None else f.write_bytes(b)
    sai = 0
    for c in casos:
        gs = sorted((a.destino / c).rglob("BALDUR.gam"), key=lambda x: x.stat().st_mtime)
        if not gs:
            print(f"SEM PROVA {c}: a partida nao acabou"); sai = 2
            continue
        achado = quem(gs[-1].read_bytes())
        ok = julgar(c, achado)
        print(f"{'ok  ' if ok else 'ERRO'} {c:10} {CASOS[c][1]:9} falou com: {achado} (devia: {CASOS[c][2]})")
        sai = sai or int(not ok)
    return sai


if __name__ == "__main__":
    sys.exit(main())
