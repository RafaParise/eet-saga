#!/usr/bin/env python3
"""provar_gestos.py - P125, numa COPIA com os desenhos do guardadas.py: a arma guardada no corpo, vista em partida.

Um guerreiro equipa cada arma e olha para as oito direcoes em paz; depois anda, conjura, luta e volta a paz. Folha em DESTINO/folha.png: uma linha por arma.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_gestos.py COPIA DESTINO --base SAVE --equipe SAVE [--corpo 0x6100,0x61C4] [--so-folha]
Varios corpos = uma partida por corpo, duas de cada vez, e uma folha para cada um (folha-CORPO.png).
Saida 0 = a partida acabou e todas as fotos sairam; 2 = nao. Quem diz se esta certo e o olho, na folha; o diario da biblioteca (gestos.log) diz quando guardou e sacou.
"""
import argparse
import os
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import crash_eet  # noqa: E402
import provar_golpes as g  # noqa: E402

E, EU, p, pn, v = g.E, g.EU, g.p, g.pn, g.v
ARMAS = {"sw1h04": "longa", "sw2h01": "duas maos", "blun04": "maca", "ax1h01": "machado", "halb01": "alabarda", "staf01": "cajado", "bow01": "arco", "dagg01": "adaga"}
TIRO = {"bow01": "arow01", "xbow01": "bolt01"}
X, Y = map(int, g.CAMPO.split("."))
VE = E(f"MoveViewPoint([{g.CAMPO}],INSTANT)")
LUTA = 8  # fotos da luta


def eu(acao):
    return E(f'ActionOverride("{EU}",{acao})')


def fases():
    out = [(800, "uvLog('comeca')"), (900, E(f'ActionOverride(Player1,JumpToPoint([{X}.{Y + 400}]))')), (900, eu(f"JumpToPoint([{g.CAMPO}])") + VE)]
    for i, a in enumerate(ARMAS):
        if a in TIRO:  # sem flecha o motor nem mostra o arco na mao
            out += [(400, eu(f'GiveItemCreate("{TIRO[a]}",Myself,20,0,0)')), (400, eu(f'XEquipItem("{TIRO[a]}",Myself,SLOT_AMMO,EQUIP)'))]
        for x, lugar in zip(a.split("+"), ("SLOT_WEAPON", "SLOT_SHIELD")):
            out += [(500, eu(f'GiveItemCreate("{x}",Myself,1,0,0)')), (700, eu(f'XEquipItem("{x}",Myself,{lugar},EQUIP)') + VE)]
        for d in range(8):
            out += [(500, eu(f"Face({2 * d})")), (450, f"uvLog('pose {i}_{d}.')")]
    out += [(700, eu(f'XEquipItem("{a}",Myself,SLOT_WEAPON,EQUIP)')) for a in ("sw2h01",) if a in ARMAS]
    out += [(300, eu(f"MoveToPoint([{X + 260}.{Y}])")), (1500, "uvLog('anda 0.')"), (900, eu(f"JumpToPoint([{g.CAMPO}])") + VE),
            (300, eu("Face(4)")), (300, eu("ForceSpell(Myself,WIZARD_HOLD_PERSON)")), (3000, "uvLog('conjura 0.')"), (900, eu("ClearActions()")),
            (900, E(f'ActionOverride(Player1,CreateCreature("uvmalva",[{X - 40}.{Y}],0))')), (300, eu("AttackReevaluate(NearestEnemyOf(Myself),3000)") + VE), (5000, "uvLog('luta 0.')"),
            (300, E(f'ActionOverride("{g.ALVO}",DestroySelf())')), (6500, eu("ClearActions()")), (1500, "uvLog('paz 0.')")]
    return out + [(3000, E("SaveGame(1)")), (500, "uvLog('fim')")]


def nomes():
    return [[f"p{i}_{d}" for d in range(8)] for i in range(len(ARMAS))] + [[f"{k}{n}" for n in range(8)] for k in ("anda", "conjura", "luta")] + [["paz0"]]


def passos():
    out = [f"log:UVREF.pose.{i}_{d}[.] foto:p{i}_{d}" for i in range(len(ARMAS)) for d in range(8)]
    for k, n, t in (("anda", 8, .1), ("conjura", 8, .3), ("luta", 8, .4), ("paz", 1, .1)):
        out.append(f"log:UVREF.{k}.0[.] " + " ".join(f"foto:{k}{j} espera:{t}" for j in range(n)))
    return " ".join(out) + " log:UVREF.fim saves:s0,0"


def folha(pasta, destino, lado=120, esc=2):
    from PIL import Image, ImageDraw
    ls = nomes()
    o = Image.new("RGB", (8 * lado * esc, len(ls) * lado * esc))
    falta = 0
    for y, l in enumerate(ls):
        for x, n in enumerate(l):
            f = pasta / f"{n}.png"
            if not f.is_file():
                falta += 1
                continue
            m = 640, 345
            largo = lado if not n.startswith("anda") else lado * 2
            q = Image.open(f).convert("RGB").crop((m[0] - lado // 2, m[1] - lado // 2, m[0] - lado // 2 + largo, m[1] + lado // 2))
            o.paste(q.resize((lado * esc, lado * esc * lado // largo), 0), (x * lado * esc, y * lado * esc))
        ImageDraw.Draw(o).text((4, y * lado * esc + 2), (list(ARMAS.values()) + ["andar", "conjurar", "luta", "paz de novo"])[y], fill="yellow")
    o.save(destino)
    return falta


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=p.BASE)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--corpo", type=lambda x: [int(y, 0) for y in x.split(",")], default=[None])
    ap.add_argument("--juntos", type=int, default=2, help="partidas ao mesmo tempo; tres com um WeiDU rodando enchem a memoria")
    ap.add_argument("--so-folha", action="store_true")
    ap.add_argument("--armas", type=lambda x: x.split(","), help="so estas (codigos dos itens; ARMA+ESCUDO ou ARMA+ARMA poe a segunda na outra mao); tres por vez, 80 s. Andar, conjurar e lutar sao com a ultima")
    a = ap.parse_args(argv)
    if a.armas:
        velhas = dict(ARMAS)
        ARMAS.clear()
        ARMAS.update({k: " + ".join(velhas.get(x, x) for x in k.split("+")) for k in a.armas})
    a.copia = a.copia.resolve()
    a.destino.mkdir(parents=True, exist_ok=True)
    casos = {f"{c:04X}" if c and len(a.corpo) > 1 else "gestos": c for c in a.corpo}
    if not a.so_folha:
        l = g.gm.Leitor(a.copia)
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        bases = {}
        for caso, corpo in casos.items():
            base = bases[caso] = a.destino / "base" / caso
            shutil.rmtree(base, ignore_errors=True)
            shutil.copytree(a.base, base)
            gam, lutador = v.gam_de(base), bytearray(pn.ficha(molde, 2, (20, 0)))
            if corpo:
                struct.pack_into("<I", lutador, 0x28, corpo)
            gam.write_bytes(pn.forte(v.montar(gam.read_bytes(), [(reg, lutador)])))
        alvo = a.copia / "override/uvmalva.cre"
        os.environ["UVABRIU_SO"] = crash_eet.com_convidados(a.copia)["LD_PRELOAD"]  # o gamescope apaga o LD_PRELOAD: o foto_jogo o repoe a partir daqui
        diario = (a.destino / "gestos.log").resolve()  # um so para todas as partidas: cada uma escreve "entrou"
        os.environ["UVGESTOS_LOG"] = str(diario)
        diario.unlink(missing_ok=True)
        try:
            alvo.write_bytes(g.com_nome(pn.alvo(l, "a")))
            for caso, linhas in p.rodar(a.copia, a.destino, {c: fases() for c in casos}, {c: passos() for c in casos}, base=bases, juntos=a.juntos).items():
                for x in linhas:
                    if x.startswith(("ERRO", "nao")):
                        print(caso, x)
        finally:
            alvo.unlink(missing_ok=True)
    falta = 0
    for caso in casos:
        f = a.destino / ("folha.png" if len(casos) == 1 else f"folha-{caso}.png")
        n = folha(a.destino / caso, f)
        falta += n
        print("folha em", f, f"fotos que faltam: {n}")
    if not a.so_folha and (not diario.is_file() or diario.read_text().count("entrou") < len(casos)):
        print("SEM PROVA: a biblioteca nao entrou em todas as partidas")
        return 2
    return 0 if not falta and all(pn.lidos(a.destino / c) for c in casos) else 2


if __name__ == "__main__":
    sys.exit(main())
