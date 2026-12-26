#!/usr/bin/env python3
"""provar_morte_convidado.py - o 7o e o 8o da equipe morrem e voltam como qualquer um dos seis? numa CÓPIA com o 1650 (P227; univo-core, 26/12/2026)

O Minsc entra de 7o e o Xzar de 8o. (1) o Xzar morre: continua na lista, morto; grava, carrega e segue na lista; ressuscita com a magia e é convidado de novo. (2) o Minsc morre, a equipe
muda de área com ele morto, grava, carrega e o ressuscita lá. No fim os dois são convidados, vivos, na área da equipe, uma vez só no save; os seis são os mesmos do começo.
Com --sem-corpo, outra partida: o Xzar morre em pedaços (não há corpo a ressuscitar). Como qualquer um dos seis, sai da equipe de vez, e o save grava e carrega sem ele.
No jogo original (CGameSprite::OnDeath) quem é da lista de familiares sai dela ao morrer e vira neutro.
Uso: python3 provar_morte_convidado.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so BIBLIOTECA.so] [--sem-corpo] [--so-comparar]     ~3 min
--so: a biblioteca dos convidados a provar (sem isto, a da EET).
Saída 0 = tudo isso; 1 = algo diferente; 2 = sem prova. Fotos: morto8, vivo8, morto7, vivo7.
"""
import argparse
import os
import re
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(EET))
import convidados  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_saida_convidado as s  # noqa: E402
import provar_volta as v  # noqa: E402

QUEM = {"MINSC": "MINSC4", "XZAR": "xzar6"}
PARADAS, CONVIDADO = ("antes", "morto8", "morto7", "fim"), 3
OUTRA = "BG2300"
# quantos convidados e a vida de cada um, na ordem do alfabeto
VIDAS = """
function uvVidas(rotulo)
  local t = {}
  for _, x in ipairs(uvConvidados()) do t[#t + 1] = string.upper(x.retrato):sub(1, 4) .. '=' .. (x.vida > 0 and 'vivo' or 'morto') end
  table.sort(t)
  uvLog(rotulo .. ' : ' .. table.concat(t, ' '))
  uvLog('estado ' .. rotulo .. ' ' .. uvConvDiag())
end
function uvNovo(n) return '000000001-(Abdel)-Gravação-Rápida' .. (n > 1 and '-' .. n or '') end
"""
DEVE = {"dois": "MINS=vivo XZAR=vivo", "morto8": "MINS=vivo XZAR=morto", "carregou8": "MINS=vivo XZAR=morto", "vivo8": "MINS=vivo XZAR=vivo",
        "morto7": "MINS=morto XZAR=vivo", "viajou7": "MINS=morto XZAR=vivo", "carregou7": "MINS=morto XZAR=vivo", "vivo7": "MINS=vivo XZAR=vivo"}


DEVE_SEM = {"dois": "MINS=vivo XZAR=vivo", "sumiu": "MINS=vivo", "carregou": "MINS=vivo", "viajou": "MINS=vivo"}
PEDACOS = "UVPEDACO"


def magia():
    """a magia de prova do desarme com outro efeito: morte (13) em pedaços (tipo 8), sem resistência"""
    import struct

    import provar_desarme as d
    m = bytearray(d.magia())
    struct.pack_into("<HBBii", m, 0x9A, 13, 1, 0, 0, 8)
    m[0x9A + 0xC] = 1
    return bytes(m)


def fases(sem_corpo=False):
    """[(ms de folga DEPOIS, só no mundo?, Lua)]"""
    ev = r.eval_

    def cria(q, i):
        return f"C:CreateCreature('{QUEM[q]}') " + ev(f'ActionOverride("{q}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{q}",JumpToPoint([{1000 + 60 * i}.740]))')

    def entra(q):
        return (4000, True, ev(f'ActionOverride("{q}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{q}",JoinParty())')), (3000, False, "uvConvConvida()")

    def ve(rotulo):
        return (1000, True, p.OLHA + f"uvVidas('{rotulo}')")

    def mata(q):
        return (6000, True, ev(f'Kill("{q}")'))

    def levanta(q):
        return (12000, True, ev(f'ActionOverride(Player2,ReallyForceSpellDeadRES("SPPR712","{q}"))'))

    def carrega(n):
        return (12000, True, f"loadScreen:LoadGame(uvNovo({n}))")
    salva = (6000, True, p.OLHA + ev("SaveGame(1)"))
    if sem_corpo:
        return [(3000, True, " ".join(cria(q, i) for i, q in enumerate(QUEM))), *entra("MINSC"), *entra("XZAR"), ve("dois"), salva,  # 1 a 7
                (8000, True, ev(f'ActionOverride("XZAR",ApplySpellRES("{PEDACOS}",Myself))')), ve("sumiu"), salva, carrega(2), ve("carregou"),  # 8 a 12
                (12000, True, f"game:SelectAll() uvC:MoveToArea('{OUTRA}')"), ve("viajou"), salva, (1000, False, "uvLog('fim')")]  # 13 a 16
    # o primeiro save vem depois de eles entrarem: até lá o convidado está sem nome vivo e o Kill não o acharia
    return [(3000, True, " ".join(cria(q, i) for i, q in enumerate(QUEM))), *entra("MINSC"), *entra("XZAR"), ve("dois"), salva,  # 1 a 7
            mata("XZAR"), ve("morto8"), salva, carrega(2), ve("carregou8"), levanta("XZAR"), ve("vivo8"),  # 8 a 14
            mata("MINSC"), ve("morto7"), (12000, True, f"game:SelectAll() uvC:MoveToArea('{OUTRA}')"), ve("viajou7"), salva, carrega(3), ve("carregou7"), levanta("MINSC"), ve("vivo7"),  # 15 a 23
            salva, (1000, False, "uvLog('fim')")]  # 24 25


def lua(sem_corpo=False):
    return r.MOTOR + s.TIRA + VIDAS + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fases(sem_corpo)) + "}\n"


def passos(sem_corpo=False):
    def fase(i, como="log"):
        return f"{como}:UVREF.fase.{i}[.] "
    if sem_corpo:
        return (v.ABRE + fase(7) + "saves:antes,1 " + fase(9) + "foto:sumiu " + fase(10) + "saves:sumiu,2 " + fase(12) + "foto:carregou2 " + fase(14, "pula") + "foto:viajou " + fase(15) + "saves:fim,3").split()
    return (v.ABRE + fase(7) + "saves:antes,1 " + fase(9) + "foto:morto8 " + fase(10) + "saves:morto8,2 " + fase(12) + "foto:carregou8 " + fase(14) + "foto:vivo8 " + fase(16) + "foto:morto7 "
            + fase(18, "pula") + "foto:viajou7 " + fase(19) + "saves:morto7,3 " + fase(21) + "foto:carregou7 " + fase(23) + "foto:vivo7 " + fase(24) + "saves:fim,4").split()


def comparar(lidas, log, sem_corpo=False):
    ruim, deve_ser = [], DEVE_SEM if sem_corpo else DEVE

    def cobra(certo, texto):
        if not certo:
            ruim.append(texto)
    dito = {m[0]: m[1].strip() for m in re.findall(r"UVREF (\w+) :(.*)", log)}
    if dito.get("dois") != DEVE["dois"]:
        return [f"SEM PROVA: os dois não entraram: {dito.get('dois')}"]
    for rotulo, deve in deve_ser.items():
        cobra(dito.get(rotulo) == deve, f"{rotulo}: devia ser {deve}, é {dito.get(rotulo)}")
    seis, fim = set(lidas["antes"]["equipe"]), lidas["fim"]
    cobra(len(seis) == 6 and all(set(x["equipe"]) == seis for x in lidas.values()), "os seis mudaram")
    area = fim["equipe"]["Player1"]["area"]
    cobra(area == OUTRA, f"a partida devia acabar em {OUTRA}, acabou em {area}")
    for q in QUEM:
        x = fim["daqui"].get(q)
        if sem_corpo and q == "XZAR":
            cobra(not x, f"fim: o {q}, em pedaços, continua no save: {x}")
            continue
        cobra(x and x["ea"] == CONVIDADO, f"fim: {q} devia estar em {area} como convidado: {x and x['ea']}")
    return ruim + [f"{n}: em dobro no save: {x['dobrados']}" for n, x in lidas.items() if x["dobrados"]] + re.findall(r"UVREF ERRO (.*)", log)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so", type=Path)
    ap.add_argument("--sem-corpo", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not convidados.serve(a.copia) or "uvConvAbreEscolha" not in (a.copia / "override" / "ui.menu").read_text(encoding="utf-8", errors="replace"):
            print("SEM PROVA: a cópia não tem o 1650, ou a biblioteca não conhece o executável dela")
            return 2
        os.environ["UVABRIU_SO"] = str(a.so.resolve() if a.so else convidados.compilar())
        spl = a.copia / "override" / f"{PEDACOS}.SPL"
        try:
            if a.sem_corpo:
                spl.write_bytes(magia())
            p.jogar(a, lua(a.sem_corpo), passos(a.sem_corpo), 5)
        finally:
            if a.sem_corpo:
                spl.unlink(missing_ok=True)
    log = (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"(?:UVREF (?:\w+ :|estado|ERRO)|UVCONV).*", log), sep="\n")
    lidas = {}
    for nome in (("antes", "sumiu", "fim") if a.sem_corpo else PARADAS):
        x = v.ultimo(a.destino / "partida" / nome)
        if not x:
            print(f"SEM PROVA: a partida não chegou a {nome}")
            return 2
        lidas[nome] = p.ler(x)
        lidas[nome].update(dobrados=s.dobrados(x), daqui=s.daqui(x, lidas[nome]))
    ruim = comparar(lidas, log, a.sem_corpo)
    print(*ruim or ["sem corpo, o convidado sai da equipe de vez, e o save segue sem ele"] if a.sem_corpo else ruim or ["o convidado morto continua na equipe, viaja, grava, carrega e ressuscita como os seis"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
