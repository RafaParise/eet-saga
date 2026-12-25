#!/usr/bin/env python3
"""provar_kits_jogo.py - P96, numa COPIA: os dez poderes dos kits do IWD2 (componente 970) lancados de verdade, e o save conferido contra a magia.

O primeiro companheiro (posto no nivel 10, com 60 de vida maxima) lanca no segundo (com 1 de vida). Cada poder tem de deixar os efeitos da forma do nivel dele,
em quem deve, com o numero do arquivo; a Renovacao cura 20; o Toque da Dor bate no segundo e tira Forca e Destreza.
Uso: python3 ferramentas/provar_kits_jogo.py COPIA DESTINO --base SAVE --equipe SAVE [--so-comparar]   (~1 min)
Saida 0 = os dez certos; 1 = algum errado; 2 = a partida nao acabou.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prova_rapida as p  # noqa: E402
import provar_volta as v  # noqa: E402

NIVEL, VIDA = 10, 60
QUEM, ALVO = f"{v.MARCA}0", f"{v.MARCA}1"
NOS_OUTROS = ["UVK2264", "UVK2265", "UVK2266", "UVK2267", "UVK2268", "UVK2269", "UVK2271"]
EM_SI = ["UVK2263", "UVK2285", "UVK2270"]  # o Toque da Dor por ultimo: a mao vira arma
PASSAGEIROS = {17, 139, 141, 146, 163, 174, 215, 240, 321, 337}  # instantaneos (cura, texto, som, lancar outra, soltar, tirar icone ou efeito): nao ficam na ficha
E = p.r.eval_


def fases():
    f = [(1500, E(f'ActionOverride("{QUEM}",JumpToObject("{ALVO}"))'))]
    f += [(1500, E(f'ActionOverride("{QUEM}",ReallyForceSpellRES("{m}","{ALVO}"))')) for m in NOS_OUTROS]
    f += [(1500, E(f'ActionOverride("{QUEM}",ReallyForceSpellRES("{m}",Myself))')) for m in EM_SI]
    return f + [(4000, "uvLog('magias') " + E("SaveGame(1)")), (12000, E(f'ActionOverride("{QUEM}",Attack("{ALVO}"))')), (4000, "uvLog('golpe') " + E("SaveGame(1)")), (500, "uvLog('fim')")]


def preparar(ficha, vida):
    """nivel 10 e TAC0 0 (para o toque acertar); vida atual e maxima"""
    b = bytearray(ficha)
    struct.pack_into("<HH", b, 0x24, vida, VIDA)
    b[0x52], b[0x234] = 0, NIVEL
    return bytes(b)


def efeitos(ficha):
    """[(magia de origem, opcode, parametro 1, parametro 2)] da ficha do save"""
    o, n = struct.unpack_from("<II", ficha, 0x2C4)
    passo, op, par, fonte = (264, 8, 0x14, 0x8C) if ficha[0x33] else (48, 0, 4, 0x14)
    return [(ficha[i + fonte:i + fonte + 8].split(b"\0")[0].decode("latin1").upper(), struct.unpack_from("<H", ficha, i + op)[0], *struct.unpack_from("<ii", ficha, i + par))
            for i in range(o, o + n * passo, passo)]


def pedidos(spl, nivel=NIVEL):
    """{(opcode, p1, p2)} que a forma daquele nivel deixa na ficha"""
    ho, nh, eo = struct.unpack_from("<IHI", spl, 0x64)
    h = max((ho + 40 * i for i in range(nh) if struct.unpack_from("<H", spl, ho + 40 * i + 0x10)[0] <= nivel), key=lambda x: struct.unpack_from("<H", spl, x + 0x10)[0])
    n, k = struct.unpack_from("<HH", spl, h + 0x1E)
    return {(op, a, b) for op, a, b in ((struct.unpack_from("<H", spl, eo + 48 * i)[0], *struct.unpack_from("<ii", spl, eo + 48 * i + 4)) for i in range(k, k + n)) if op not in PASSAGEIROS}


def equipe(save):
    return {c[0x280:0x2A0].split(b"\0")[0].decode("latin1"): c for _, c in v.criados(v.gam_de(save).read_bytes())}


def conferir(magias, logo, golpe):
    """[erro]; magias: {nome: bytes do .spl}; logo e golpe: {nome interno: ficha}"""
    ruim, tem = [], {n: efeitos(c) for n, c in logo.items()}
    for m, spl in magias.items():
        quem, outro = (ALVO, QUEM) if m in NOS_OUTROS else (QUEM, ALVO)
        achado = {x[1:] for x in tem[quem] if x[0] == m}
        if m == "UVK2270":
            if b"UVK2270" not in logo[QUEM].upper():
                ruim.append("UVK2270: a arma de toque nao apareceu na mao")
            bate = {x[1:3] for x in efeitos(golpe[ALVO]) if x[0] == m}
            if not {(44, -2), (15, -2)} <= bate:
                ruim.append(f"UVK2270: depois do golpe o tocado tem {sorted(bate)}")
        elif falta := {x[0] for x in pedidos(spl)} - {x[0] for x in achado}:
            ruim.append(f"{m}: falta o efeito {sorted(falta)} em {quem}; tem {sorted(achado)}")
        if m != "UVK2270" and any(x[0] == m for x in tem[outro]):
            ruim.append(f"{m}: pegou em {outro}, que nao devia")
    vida = struct.unpack_from("<H", logo[ALVO], 0x24)[0]
    if not 1 + 2 * NIVEL <= vida <= 1 + 2 * NIVEL + 6 * 5:  # a Constituicao da Resistencia pode somar vida
        ruim.append(f"UVK2271: vida {vida}, esperada {1 + 2 * NIVEL}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    solto = {x.name.upper(): x for x in (a.copia / "override").glob("[uU][vV][kK]2*.[sS][pP][lL]")}
    if len(solto) != 10:
        print(f"falta o componente 970: {len(solto)} de 10 magias")
        return 2
    magias = {m: solto[m + ".SPL"].read_bytes() for m in NOS_OUTROS + EM_SI}
    if not a.so_comparar:
        pasta = a.destino / "base"
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(a.base, pasta)
        gam = v.gam_de(pasta)
        dois = [(r, preparar(c, vida)) for (r, c), vida in zip(v.criados(v.gam_de(a.equipe).read_bytes()), (VIDA, 1))]
        gam.write_bytes(v.montar(gam.read_bytes(), dois))
        r = p.rodar(a.copia, a.destino, {"kits": fases()}, {"kits": "log:UVREF.magias foto:magias log:UVREF.golpe foto:golpe log:UVREF.fim saves:fim,2 foto:fim"}, base={"kits": pasta})
        print(*(x for x in r["kits"] if x.startswith("ERRO")), sep="\n", end="")
    saves = sorted((a.destino / "kits/fim").glob("000000001-*"), key=lambda x: struct.unpack_from("<I", v.gam_de(x).read_bytes(), 8)[0])
    if len(saves) < 2:
        print(f"SEM PROVA: {len(saves)} save(s)")
        return 2
    logo, golpe = equipe(saves[0]), equipe(saves[-1])
    ruim = conferir(magias, logo, golpe)
    print("vida do tocado:", struct.unpack_from("<HH", logo[ALVO], 0x24), "| efeitos:", {n: sorted({x[:2] for x in efeitos(c) if x[0].startswith("UVK")}) for n, c in logo.items()})
    print(*(ruim or ["certo: os dez poderes fazem em jogo o que a magia diz"]), sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
