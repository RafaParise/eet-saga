#!/usr/bin/env python3
"""provar_importado.py - P97, P38: quem entra importado na criacao fica com o corpo e as cores da ficha dele, e so muda o que a pessoa mudar na Aparencia.

Uma partida por caso (~100 s; vao juntas), numa COPIA: importa, abre a Aparencia, aceita, grava e compara o save com a ficha de origem (corpo em 0x28, sete cores em 0x2C, raca em 0x272).
  orc     comeca a criar um orc guerreiro, desiste, importa o Rafael (OBBLADE.chr) e nao mexe em nada
  cabelo  importa o Rafael e troca so a cor do cabelo
  save    importa o protagonista de um jogo gravado e nao mexe em nada
Uso: python3 ferramentas/provar_importado.py COPIA DESTINO [--casos orc,cabelo,save] [--so-comparar]
"""
import argparse
import concurrent.futures
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import foto_jogo as f  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_aparencia as ap_  # noqa: E402
import provar_equipe as q  # noqa: E402

BASE = Path.home() / ".cache/eet-prova-volta/base"
CABELO_LOCAL = 6  # a parte da ficha que e o cabelo
CABELO = (3, 8)  # linha e coluna da grade


def c(x, y, e=1.0):
    return f"clique:{160 + 1.2 * x:.0f},{1.2 * y:.0f} espera:{e}"


def w(x, y, e=1.0):
    return c(x + 252, y + 61, e)


def a(x, y, e=0.7):
    return f"clique:{160 + .9375 * x:.0f},{.9375 * y:.0f} espera:{e}"


PRONTO = w(284, 501, 1.5)
NOVO = f"{f.MENU} clique:390,315 espera:4 clique:390,315 espera:6"
ORC = (f"{c(400, 129, 1.5)} {w(148, 128)} {PRONTO} {PRONTO} {c(400, 164, 1.5)} {w(148, 200).replace('clique', 'desce')} {w(148, 405 - 35.2 * 8)} {PRONTO} "
       f"{c(400, 199, 1.5)} {w(148, 70)} {PRONTO} {PRONTO} foto:antes")
ARQUIVO = "clique:CHARGEN/IMPORT_BUTTON espera:1.5 clique:640,435 espera:2 equipe:1 espera:2 foto:importado"
SAVE = "clique:CHARGEN/IMPORT_BUTTON espera:1.5 clique:640,390 espera:2.5 clique:980,122 espera:2 clique:640,155 espera:0.8 clique:804,675 espera:2 foto:importado"
JANELA = "clique:CHARGEN/APPEARANCE_BUTTON espera:1.2 espera:0.6 foto:janela"
RESTO = f"clique:CHARACTER_COLOR/DONE_BUTTON espera:1.2 {w(148, 105)} {PRONTO} clique:CHARGEN/NAME_BUTTON espera:1.2 {f.JOGAR} tecla:Escape espera:6 foto:jogo tecla:i espera:2 foto:inventario tecla:i espera:1 tecla:q espera:3 saves:save,1"
PINTA = f"{a(347 + 45, 360)} {a(347 + 26 * (CABELO[1] - .5), 402 + 23 * (CABELO[0] - .5))} foto:pintado"
CASOS = {"orc": f"{NOVO} {ORC} {ARQUIVO} {JANELA} {RESTO}", "cabelo": f"{NOVO} {ARQUIVO} {JANELA} {PINTA} {RESTO}", "save": f"{NOVO} {SAVE} {JANELA} {RESTO}"}


def jogar(copia, destino, caso):
    shutil.rmtree(destino / caso, ignore_errors=True)
    with tempfile.TemporaryDirectory(prefix="uvimp-", dir=Path.home() / ".cache") as t:
        shutil.copytree(BASE, Path(t) / "save/000000007-Prova")
        subprocess.run([sys.executable, f.__file__, str(copia), str(destino / caso), "--perfil", t, *CASOS[caso].split()], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=400)


def olha(cre):
    return struct.unpack_from("<I", cre, 0x28)[0], tuple(cre[0x2C:0x33]), cre[0x272]


def comparar(copia, destino, caso):
    """[falhas] do caso"""
    log = (destino / caso / "jogo.log").read_text(errors="replace")
    ruim = sorted(set(re.findall(r'(?:M_UVAPAR|M_UVRACA)\.lua"?\]?:\d+: .*', log)))
    entregue = re.findall(r"UVAPAR entregue a (.*)", log)
    def gam(n):  # 1 = a gravacao rapida, do fim da prova; 0 = a automatica, de antes da entrega
        return next((x.read_bytes() for x in (destino / caso / "save").glob(f"00000000{n}-*/*") if x.name.lower() == "baldur.gam"), None)
    gams = gam(1), gam(0)
    if None in gams:
        return [*ruim, "sem save"]
    tem = olha(q.protagonista(gams[0]))
    quer = olha(q.protagonista((BASE / "BALDUR.gam").read_bytes()) if caso == "save" else q.ficha_do_chr((copia / "characters/OBBLADE.chr").read_bytes()))
    if caso == "cabelo":
        t = next(x for x in (copia / "override").iterdir() if x.name.upper() == "M_UVAPAD.LUA").read_text()
        cor = [int(x) for x in re.search(r"uvPaleta = \{([^}]*)\}", t)[1].split(",")][25 * (CABELO[0] - 1) + CABELO[1] - 1]
        tinta = ap_.tintas(q.protagonista(gams[0]))  # a cor trocada mora num efeito; o campo da ficha fica como era
        print(f"{caso}: tintas no save {tinta}, cor clicada {cor}")
        if entregue != [f'Rafael Parise: ApplySpellRES("UVKH{cor:02X}",Myself)'] or tinta != {**ap_.tintas(q.protagonista(gams[1])), CABELO_LOCAL: [cor]}:
            ruim.append("a tinta do save nao e so a do cabelo")
    if len(entregue) != (caso == "cabelo"):
        ruim.append(f"entregas: {entregue}")
    print(f"{caso}: corpo 0x{tem[0]:04X} cores {tem[1]} raca {tem[2]}; entregue: {entregue or 'nada'}")
    return ruim + [f"{n}: {y} no lugar de {x}" for n, x, y in zip(("corpo", "cores", "raca"), quer, tem) if x != y]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--casos", default=",".join(CASOS))
    ap.add_argument("--juntos", type=int, default=2, help="partidas ao mesmo tempo (~1,5 GB cada)")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    copia, destino, casos, saida = o.copia.resolve(), o.destino.resolve(), o.casos.split(","), 0
    if not o.so_comparar:
        with p.tranca(copia), concurrent.futures.ThreadPoolExecutor(o.juntos) as fila:  # nada aqui muda a copia: as partidas podem ir juntas
            list(fila.map(lambda x: jogar(copia, destino, x), casos))
    for caso in casos:
        falhas = comparar(copia, destino, caso)
        print(f"{caso}: " + ("; ".join(falhas) or "igual a ficha de origem"), flush=True)
        saida |= bool(falhas)
    return saida


if __name__ == "__main__":
    sys.exit(main())
