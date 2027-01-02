#!/usr/bin/env python3
"""provar_alma.py - P224, numa COPIA com o componente 1340: os poderes de filho de Bhaal voltam com a alma, exatamente os que ele tinha?

Uma partida so, pelas cenas do proprio jogo: ganha SPIN101 duas vezes, SPIN104 e SPIN106 uma, e gasta um 101 e o 106 > chega a Brynnlaw (CUT41C, onde a conta e feita) > Spellhold (CUT41I, o roubo:
os seis saem) > Inferno (AR2900) com a derrota do Irenicus (DefeatedJon = 1, o que o HELLSLAY faz quando ele cai): voltam 101 duas vezes, 104 e 106 uma. Le as fichas dos saves; nada alem disso pode aparecer.
Uso: python3 ferramentas/provar_alma.py COPIA DESTINO --base SAVE_DO_EET [--so-comparar]   (~3 min)   Saida 0 = voltou o que era dele; 1 = voltou outra coisa ou o roubo nao tirou; 2 = sem prova
"""
import argparse
import shutil
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_bhaal as b  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

TINHA = ["SPIN101", "SPIN101", "SPIN104", "SPIN106"]
PARADAS = ("antes", "brynnlaw", "roubo", "volta")


def fases():
    """[(ms, Lua)]: cada parada termina num save"""
    ev = r.eval_
    salva = (6000, ev("SaveGame(1)"))
    da = ev('SetGlobal("UVPROVA","GLOBAL",1)') + " " + " ".join(ev(f'ActionOverride(Player1,AddSpecialAbility("{x}"))') for x in TINHA)
    gasta = lambda x: (9000, ev(f'ActionOverride(Player1,SpellRES("{x}",Player1))'))  # noqa: E731
    cena = lambda x: ev("StartCutSceneMode()") + " " + ev(f'StartCutScene("{x}")')  # noqa: E731
    roubo = ev('StartCutScene("CUT41I")')  # sem o modo de cena: quem o encerra e a conversa com o Irenicus, que aqui nao esta, e a barra do jogo, onde mora o relogio, sumia (25/12)
    fim = ev("EndCutSceneMode()") + " " + ev("FadeFromColor([20.0],0)")
    sai = fim + " game:SelectAll() uvC:MoveToArea('BG2600')"  # no mesmo passo: os atores da cena puxam conversa
    # a area sem o filme e sem a conversa de chegada; a luta so comeca com as cinco lagrimas, e mataria um heroi de nivel 1
    inferno = ev('SetGlobal("EnteredArea","AR2900",1)') + " " + ev('SetGlobal("PlayerIntro","AR2900",1)') + " game:SelectAll() uvC:MoveToArea('AR2900')"
    return [(5000, da), gasta("SPIN101"), gasta("SPIN106"), salva, (16000, cena("CUT41C")), (6000, fim), (12000, sai), salva,
            (15000, roubo), (15000, sai), salva, (12000, inferno), (3000, "C:CreateCreature('HELLJON2')"), (20000, ev('SetGlobal("DefeatedJon","GLOBAL",1)')), (15000, sai), salva, (1000, "uvLog('fim')")]


def comparar(lidas):
    """[defeito]; lidas = {parada: [poderes, com repeticao]}"""
    seis = lambda n: [x for x in lidas[n] if x in b.PODERES[:6]]  # noqa: E731
    if seis("antes") != TINHA:
        return [f"sem prova: antes da viagem ele tem {seis('antes')}"]
    ruim = []
    if seis("brynnlaw") != TINHA:
        ruim.append(f"brynnlaw: a conta mudou os poderes: {seis('brynnlaw')}")
    if seis("roubo"):
        ruim.append(f"roubo: a cena do Spellhold deixou {seis('roubo')}; pela historia tira todos")
    if seis("volta") != TINHA:
        ruim.append(f"volta: tinha {TINHA}, voltou {seis('volta')}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        original, fs = lembra(menu), fases()
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        roteiro, k = v.ABRE, 0
        for i, (_ms, x) in enumerate(fs, 1):
            # a cena da derrota acaba o Shadows of Amn e os filmes do Trono de Bhaal tapam a barra do jogo, onde mora o relogio: tres Escapes contados nao bastaram (26/12)
            filme = i > 2 and "DefeatedJon" in fs[i - 3][1]
            roteiro += f"pula:UVREF.fase.{i}[.] " if filme else f"log:UVREF.fase.{i}[.] " * 2
            if "SaveGame" in x:
                k += 1
                roteiro += f"saves:{PARADAS[k - 1]},{k} foto:{PARADAS[k - 1]} "
        corpo = "".join(f"  {{{ms}, function() {'' if 'EndCutSceneMode' in x else p.PRONTO}{x} end}},\n" for ms, x in fs)
        try:
            alvo.write_text(r.MOTOR + b.CAPITULO + "uvP = {\n" + corpo + "}\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), {**r.GANCHOS, "name 'CHAPTER'": "uvCapitulo()"}).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.base, "uvN=1", roteiro.split())
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    lidas = {}
    for n in PARADAS:
        if not (s := v.ultimo(a.destino / "partida" / n)):
            print(f"SEM PROVA: a partida nao chegou a {n}")
            return 2
        lidas[n], area = b.do_save(s)
        print(f"{n}: {area}, {lidas[n]}")
    ruim = comparar(lidas)
    print(*ruim or ["o Spellhold tira os poderes e a morte do Irenicus devolve exatamente os que ele tinha, com as repeticoes"], sep="\n")
    return 2 if ruim and ruim[0].startswith("sem prova") else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
