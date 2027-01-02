#!/usr/bin/env python3
"""provar_bhaal.py - P223, numa COPIA com o componente 1320: o protagonista so perde os poderes de filho de Bhaal onde a historia tira?

Uma partida: ganha os seis dos sonhos do BG1 e a forma do Matador > Icewind Dale 1 (ID1013) > Icewind Dale 2 (IW1006) > Black Pits 2 (a cena OHBCUT00): segue com todos. Depois o Spellhold
(a cena CUT41I, o roubo da alma): os seis TEM de sair, como na historia; e o controle, que mostra que a prova enxerga a perda. As duas areas do Icewind Dale nao tem ninguem que puxe conversa; a tela de capitulo da chegada se fecha sozinha. Salva em cada parada e le os poderes na ficha do save.
Uso: python3 ferramentas/provar_bhaal.py COPIA DESTINO --base SAVE_DO_EET [--so-comparar]   (~4 min)   Saida 0 = so o Spellhold tirou; 1 = perdeu antes, ou o Spellhold nao tirou; 2 = sem prova
"""
import argparse
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import comparar_personagem as c  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

PODERES = [*(f"SPIN10{n}" for n in range(1, 7)), "SPIN822"]
CAPITULO = """
function uvCapitulo()
  local t = Infinity_GetClockTicks()
  if not uvCapT or t - uvCapT > 20000 then uvCapT, uvCapFoi = t, false uvLog('tela de capitulo') end
  if t - uvCapT > 3000 and not uvCapFoi and chapterScreen:IsDoneButtonClickable() then uvCapFoi = true chapterScreen:OnDoneButtonClick() end
  return ''
end
"""  # o relogio das fases para enquanto a tela de capitulo esta aberta (25/12: a 1a rodada morreu no Prologo do Icewind Dale)
PARADAS = ("antes", "iwd1", "iwd2", "blackpits2", "spellhold")


def poderes(cre):
    """os poderes de Bhaal entre as magias memorizadas da ficha (0x2B0), com repeticao, gastas ou nao: dois sonhos iguais dao dois usos (as conhecidas, 0x2A0, nao repetem: medido em 25/12)"""
    o, n = struct.unpack_from("<II", cre, 0x2B0)
    return sorted(x for i in range(n) if (x := c.txt(cre[o + 12 * i:o + 12 * i + 8]).upper()) in PODERES)


def do_save(save):
    g = v.gam_de(save).read_bytes()
    o = struct.unpack_from("<I", g, 0x20)[0]
    a, n = struct.unpack_from("<II", g, o + 4)
    return poderes(g[a:a + n]), c.txt(g[o + 0x18:o + 0x20]).upper()


def fases():
    """[(ms, Lua)]: cada parada termina num save"""
    ev = r.eval_
    salva, cand = (7000, ev("SaveGame(1)")), "game:SelectAll() uvC:MoveToArea('BG2600')"
    da = ev('SetGlobal("UVPROVA","GLOBAL",1)') + " " + " ".join(ev(f'ActionOverride(Player1,AddSpecialAbility("{x}"))') for x in PODERES)
    cena = lambda x: ev("StartCutSceneMode()") + " " + ev(f'StartCutScene("{x}")')  # noqa: E731
    fim = ev("EndCutSceneMode()") + " " + ev("FadeFromColor([20.0],0)")
    # no mesmo passo: em 4 s os atores da cena puxam conversa e a barra do jogo, onde mora o relogio, some (25/12). Sem limpar as acoes, a cena do Black Pits 2 segue viva e leva a barra ~20 s depois da saida
    sai = ev("ClearAllActions()") + " " + fim + " " + cand
    return [(5000, da), salva, (12000, "game:SelectAll() uvC:MoveToArea('ID1013')"), salva, (12000, "game:SelectAll() uvC:MoveToArea('IW1006')"), salva,
            (15000, cena("OHBCUT00")), (15000, sai), salva, (15000, ev('StartCutScene("CUT41I")')), (15000, sai), salva, (1000, "uvLog('fim')")]


def comparar(lidas):
    ruim, a = [], lidas["antes"][0]
    if a != sorted(PODERES):
        return [f"sem prova: antes da viagem ele tem {a}"]
    for n in PARADAS[1:-1]:
        if falta := [x for x in PODERES if x not in lidas[n][0]]:
            ruim.append(f"{n} ({lidas[n][1]}): perdeu {', '.join(falta)}")
    if any(x in lidas["spellhold"][0] for x in PODERES[:6]):
        ruim.append("spellhold: o roubo da alma nao tirou os seis poderes; pela historia tem de tirar")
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
            roteiro += f"log:UVREF.fase.{i}[.] " * 2
            if "SaveGame" in x:
                k += 1
                roteiro += f"saves:{PARADAS[k - 1]},{k} foto:{PARADAS[k - 1]} "
        corpo = "".join(f"  {{{ms}, function() {'' if 'EndCutSceneMode' in x else p.PRONTO}{x} end}},\n" for ms, x in fs)
        try:
            alvo.write_text(r.MOTOR + CAPITULO + "uvP = {\n" + corpo + "}\n", encoding="utf-8")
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
        lidas[n] = do_save(s)
        print(f"{n}: {lidas[n][1]}, {len(lidas[n][0])} poderes")
    ruim = comparar(lidas)
    print(*ruim or ["os sete poderes seguem com ele nos dois Icewind Dale e no Black Pits 2; os seis dos sonhos so saem no Spellhold"], sep="\n")
    return 2 if ruim and ruim[0].startswith("sem prova") else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
