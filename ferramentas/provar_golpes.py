#!/usr/bin/env python3
"""provar_golpes.py - P118, numa COPIA com o componente 995: o golpe que cada arma nao usava, visto em jogo.

O sorteio e do motor (20% cada vez); para a foto nao depender de sorte, a prova poe uma copia da arma com o golpe NOVO em 100% e fotografa a luta em rajada.
Uso: python3 ferramentas/provar_golpes.py COPIA DESTINO --base SAVE --equipe SAVE [--so-folha] [--arco]     (~1 min). --arco = P105 e P117: um arqueiro atira, e a flecha se ve na corda e no ar. Folha em DESTINO/folha.png: uma linha por arma; olhar se a arma aparece na mao em todo quadro.
Saida 0 = a luta aconteceu com cada arma na mao; 2 = a partida nao acabou.
"""
import argparse
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crash_eet  # noqa: E402
import gerar_magias_iwd2 as gm  # noqa: E402
import golpes_no_arremesso  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_magias_novas as pn  # noqa: E402
import provar_volta as v  # noqa: E402
import rastro_do_elemento  # noqa: E402

E, EU, FOTOS = pn.E, pn.LANCA, 12
CAMPO = "1250.600"  # terra lisa, longe da torre onde o LONGE cai
ALVO = "uvmalva"  # o nome de script que esta prova poe na criatura do alvo. O ARQUIVO tem nome proprio por prova (uvmalvg, uvmalvc): com um so, a que acabava apagava o alvo da que esperava a vez, e ninguem atacava (29/12)
# arma do jogo: qual dos tres golpes ela nao usava (0 = de cima, 1 = reves, 2 = estocada)
ARMAS = {"blun04": ("maça", 2), "ax1h01": ("machado", 2), "sw1h04": ("espada longa", 2), "sw2h01": ("espada de duas mãos", 2), "dagg01": ("adaga", 0), "halb01": ("alabarda", 0)}


def so_um(d, golpe):
    """a arma com 100% no golpe pedido, em todo ataque de mao"""
    b = bytearray(d)
    o, n = struct.unpack_from("<IH", b, 0x64)
    for k in range(o, o + 0x38 * n, 0x38):
        if isinstance(golpe, int):
            struct.pack_into("<3H", b, k + 0x2C, *(100 if i == golpe else 0 for i in range(3)))
    struct.pack_into("<II", b, 0x1E, 0, struct.unpack_from("<I", b, 0x22)[0] & 0x0000FFFF)  # sem classe proibida; as letras do boneco ficam
    return bytes(b)


# arma jogada: (nome, golpe em 100%; None = como o jogo a traz; "2375" = como o componente a deixa, com o golpe sorteado). O AX1H18 vem com 0/0/0 e marca de bala: some da mao
JOGADAS = [("sper04", "azagaia", 0), ("sper04", "azagaia", 1), ("sper04", "azagaia", 2), ("ax1h18", "machado magico", None), ("ax1h18", "machado magico", "2375"), ("ax1h04", "machado", 0), ("ax1h04", "machado", 1), ("ax1h04", "machado", 2),
           ("hamm06", "martelo", 1), ("dagg05", "adaga", 1), ("dart01", "dardo", 1)]


# P346: um arremesso de cada elemento e um comum, que nao pode ter rastro
ELEMENTOS = [("uvrd2f", "dardo de fogo", None), ("uvrx1g", "machado de gelo", None), ("uvrl1e", "azagaia de raio", None), ("uvra1a", "adaga de acido", None), ("dobone", "osso, dano magico", None), ("ax1h04", "machado comum", None)]
# de perto: uma arma de cada elemento, de feitios e golpes diferentes; a ultima e comum e nao pode ter rastro
PERTO = {"sw1h39": ("espada de fogo", 1), "bdax1h03": ("machado de gelo", 0), "bdhalb01": ("alabarda de raio", 1), "z0flal89": ("mangual de ácido", 0), "sw2h17": ("montante de veneno", 1), "bdhamm02": ("martelo de magia", 0), "sw1h04": ("espada comum", 1)}


def so_jogada(d, golpe):
    """a arma so com o ataque de arremesso, com 100% no golpe pedido"""
    b = bytearray(so_um(d, golpe) if isinstance(golpe, int) else so_um(golpes_no_arremesso.certo(d) if golpe else d, golpe))
    o, n = struct.unpack_from("<IH", b, 0x64)
    k = next(k for k in range(o, o + 0x38 * n, 0x38) if b[k] == 2)
    b[o:o + 0x38] = b[k:k + 0x38]
    b[0x68:0x6A] = b"\1\0"
    return bytes(b)


def fases_jogar():
    """arqueiro parado e alvo a uns 230 pontos, para a arma ter o que voar"""
    x, y = map(int, CAMPO.split("."))
    out = [(800, "uvLog('comeca')"), (900, E(f'ActionOverride(Player1,JumpToPoint([{x}.{y + 200}]))')), (900, E(f'ActionOverride("{EU}",JumpToPoint([{CAMPO}]))')), (900, E(f'ActionOverride(Player1,CreateCreature("uvmalvg",[{x + 230}.{y}],8))'))]
    for i in range(len(JOGADAS)):
        out += [(400, E(f'ActionOverride("{EU}",GiveItemCreate("uvgolp{i}",Myself,20,0,0))')), (400, E(f'ActionOverride("{EU}",XEquipItem("uvgolp{i}",Myself,SLOT_WEAPON,EQUIP))')),
                (900, E(f'ActionOverride("{EU}",AttackReevaluate(NearestEnemyOf(Myself),3000))') + E(f"MoveViewPoint([{x + 100}.{y}],INSTANT)")), (5600, f"uvLog('luta {i}.')")]
    return out + [(3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def fases():
    out = [(800, "uvLog('comeca')"), (900, E(f'ActionOverride(Player1,JumpToPoint([{pn.LONGE}]))')), (900, E(f'ActionOverride("{EU}",JumpToPoint([{pn.LONGE}]))')), (800, E(f'ActionOverride(Player1,CreateCreature("uvmalvg",[{pn.LONGE}],0))') + " game:SelectAll() game:CenterOnGroupLeader()")]
    for i in range(len(ARMAS)):
        if i and ARMAS.keys() == PERTO.keys():  # outro alvo por arma: o veneno matou o unico, e as duas ultimas bateram no vento (30/12)
            out += [(500, E(f'ActionOverride(Player1,CreateCreature("uvmalvg",[{pn.LONGE}],0))'))]
        out += [(500, E(f'ActionOverride("{EU}",GiveItemCreate("uvgolp{i}",Myself,1,0,0))')), (500, E(f'ActionOverride("{EU}",XEquipItem("uvgolp{i}",Myself,SLOT_WEAPON,EQUIP))')),
                (1500, E(f'ActionOverride("{EU}",AttackReevaluate(NearestEnemyOf(Myself),3000))') + f" game:SelectAll() game:CenterOnGroupLeader()"), (10000, f"uvLog('luta {i}.')")]
    return out + [(3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def com_nome(cre):
    b = bytearray(cre)
    b[0x280:0x2A0] = ALVO.encode().ljust(32, b"\0")
    return bytes(b)


def em_volta(longe=70, perto=55):
    """quatro pontos em volta do arqueiro (direita, baixo, esquerda, cima), no formato do script"""
    x, y = map(int, CAMPO.split("."))
    return [f"{x + dx}.{y + dy}" for dx, dy in ((longe, 0), (0, perto), (-longe, 0), (0, -perto))]


def fases_lados():
    """o arqueiro no lugar e o alvo em cada lado dele: numa direcao so, o braco esconde a haste da flecha (25/12)"""
    out = fases_arco()[:1] + [(700, E(f'ActionOverride("{EU}",JumpToPoint([{CAMPO}]))'))] + fases_arco()[1:-3]
    for i, onde in enumerate(em_volta()):
        out += [(900, E(f'ActionOverride("{ALVO}",JumpToPoint([{onde}]))')), (900, E(f'ActionOverride("{EU}",AttackReevaluate(NearestEnemyOf(Myself),3000))')), (300, E(f"MoveViewPoint([{CAMPO}],INSTANT)")),
                (9000, f"uvLog('luta {i}.')")]
    return out + [(3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def fases_arco():
    da = lambda i, onde, q=1: [(500, E(f'ActionOverride("{EU}",GiveItemCreate("{i}",Myself,{q},0,0))')), (700, E(f'ActionOverride("{EU}",XEquipItem("{i}",Myself,{onde},EQUIP))'))]  # noqa: E731
    return [(800, "uvLog('comeca')"), (800, E(f'ActionOverride(Player1,CreateCreature("uvmalvg",[{pn.LONGE}],0))') + " game:SelectAll() game:CenterOnGroupLeader()"),
            *da("arow01", "SLOT_AMMO", 20), *da("bow01", "SLOT_WEAPON"), (1200, E(f'ActionOverride("{EU}",AttackReevaluate(NearestEnemyOf(Myself),3000))') + " game:SelectAll() game:CenterOnGroupLeader()"),
            (12000, "uvLog('luta 0.')"), (3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def folha(pasta, destino, fotos=None, jogar=False):
    from PIL import Image, ImageDraw  # noqa: PLC0415
    lado = 230
    if jogar:
        o = Image.new("RGB", (330 * 8, 196 * len(JOGADAS)))
        for i, (_, nome, g) in enumerate(JOGADAS):
            for k in range(16):
                if (f := pasta / f"g{i}_{k}.png").is_file():
                    o.paste(Image.open(f).convert("RGB").crop((460, 260, 800, 460)).resize((165, 97)), (165 * k, 196 * i + 14))
                    o.paste(Image.open(f).convert("RGB").crop((505, 305, 587, 387)), (165 * k, 196 * i + 112))
            ImageDraw.Draw(o).text((4, 196 * i + 1), f"{nome}: {('de cima', 'reves', 'estocada')[g] if isinstance(g, int) else 'com o 2375' if g else 'como vem'}", fill="yellow")
        return o.save(destino)
    if fotos:  # uma so arma: em linhas de seis, mais larga, para caber o voo da flecha
        o = Image.new("RGB", (6 * 330, 230 * (fotos // 6)))
        for k in range(fotos):
            if (f := pasta / f"g0_{k}.png").is_file():
                o.paste(Image.open(f).convert("RGB").crop((495, 230, 825, 460)), (330 * (k % 6), 230 * (k // 6)))
        return o.save(destino)
    o = Image.new("RGB", (lado * FOTOS, (lado + 16) * len(ARMAS)))
    for i, (nome, _) in enumerate(ARMAS.values()):
        ImageDraw.Draw(o).text((4, (lado + 16) * i + 2), nome.encode("ascii", "ignore").decode(), fill="yellow")
        for k in range(FOTOS):
            f = pasta / f"g{i}_{k}.png"
            if f.is_file():
                o.paste(Image.open(f).convert("RGB").crop((525, 230, 755, 460)), (lado * k, (lado + 16) * i + 16))
    o.save(destino)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--corpo", type=lambda x: int(x, 0), help="numero do modelo (ANIMATE.IDS), ex.: 0x5611 = corpo antigo do BG1")
    ap.add_argument("--arco", action="store_true")
    ap.add_argument("--jogar", action="store_true", help="P347: cada arremesso com cada um dos tres golpes")
    ap.add_argument("--elementos", action="store_true", help="P346: o rastro de cada elemento no golpe de perto; com --jogar, no ar")
    ap.add_argument("--so-item", help="com --jogar: so as linhas deste item")
    ap.add_argument("--lados", action="store_true", help="com --arco: o alvo em quatro lados do arqueiro, seis fotos em cada")
    ap.add_argument("--so-folha", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if a.elementos:
        JOGADAS[:] = ELEMENTOS
        if not a.jogar:
            ARMAS.clear(), ARMAS.update(PERTO)
    if a.so_item:
        JOGADAS[:] = [x for x in JOGADAS if x[0] == a.so_item]
    if not a.so_folha:
        l = gm.Leitor(a.copia)
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        base = a.destino / "base"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(a.base, base)
        gam, lutador = v.gam_de(base), bytearray(pn.ficha(molde, 2, (20, 0)))
        if a.corpo:
            struct.pack_into("<I", lutador, 0x28, a.corpo)
        lutador[0x53] = 5  # ataques por rodada: mais golpes na janela das fotos
        gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, lutador)])))
        postos = {a.copia / "override/uvmalvg.cre": com_nome(pn.alvo(l, "a")), **{a.copia / f"override/uvgolp{i}.itm": so_um(l.ler(n, "itm"), g) for i, (n, (_, g)) in enumerate(ARMAS.items())}}
        if a.jogar:
            postos = {a.copia / "override/uvmalvg.cre": com_nome(pn.alvo(l, "a")), **{a.copia / f"override/uvgolp{i}.itm": so_jogada(l.ler(n, "itm"), g) for i, (n, _, g) in enumerate(JOGADAS)}}
        if a.jogar or a.elementos:
            a.destino.mkdir(parents=True, exist_ok=True)
            if a.elementos:  # as figuras entram so durante a partida: a copia nao precisa do 2380 novo
                rastro_do_elemento.montar(a.copia, a.destino / "rastro")
                postos |= {a.copia / "override" / f.name: f.read_bytes() for f in (a.destino / "rastro").iterdir()}
            os.environ["UVABRIU_SO"] = crash_eet.com_convidados(a.copia)["LD_PRELOAD"]  # quem sorteia o golpe e a gestos.so
            os.environ["UVGESTOS_LOG"] = str((a.destino / "gestos.log").resolve())
            for x in a.destino.glob("gestos.log*"):
                x.unlink()
        fs = fases_lados() if a.arco and a.lados else fases_arco() if a.arco else fases()
        passos = "log:UVREF.luta.0[.] " + "".join((f"log:UVREF.luta.{k // 6}[.] " if a.lados and k and k % 6 == 0 else "") + f"foto:g0_{k} espera:0.12 " for k in range(24)) if a.arco else "".join(f"log:UVREF.luta.{i}[.] " + "".join(f"foto:g{i}_{k} espera:{0.1 if a.elementos else 0.35} " for k in range(FOTOS)) for i in range(len(ARMAS)))
        if a.jogar:
            fs, passos = fases_jogar(), "".join(f"log:UVREF.luta.{i}[.] " + "".join(f"foto:g{i}_{k} espera:0.1 " for k in range(16)) for i in range(len(JOGADAS)))
        for x in p.rodar(a.copia, a.destino, {"golpes": fs}, {"golpes": passos + "log:UVREF.fim saves:s0,0"}, base=base, postos=(postos or {}) | p.quieto(a.copia))["golpes"]:
            if x.startswith(("ERRO", "nao")):
                print(x)
    folha(a.destino / "golpes", a.destino / "folha.png", 24 if a.arco else None, a.jogar)
    ss = pn.lidos(a.destino / "golpes")
    if not ss:
        print("SEM PROVA: a partida nao acabou")
        return 2
    if a.elementos:
        linhas = [x.split() for f in a.destino.glob("gestos.log.*") for x in f.read_text().splitlines()]
        r = [int(x[2]) for x in linhas if x[:2] == ["-", "rastro"]] if a.jogar else [int(x[5]) for x in linhas if x[2:3] == ["golpe"] and x[4] == "rastro"]
        print("cores vistas no diario:", sorted(set(r)), "(5 acido, 9 frio, 2 raio, 12 fogo, 6 magia, 4 veneno; 0 = comum)")
        if set(r) != ({0, 2, 5, 6, 9, 12} if a.jogar else {2, 4, 5, 6, 9, 12}):
            return 2
    print("folha em", a.destino / "folha.png")
    return 0


if __name__ == "__main__":
    sys.exit(main())
