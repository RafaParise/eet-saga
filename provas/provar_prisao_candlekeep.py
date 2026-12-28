#!/usr/bin/env python3
"""provar_prisao_candlekeep.py - P175, numa COPIA: no capitulo 6 do BG1 a equipe e presa em Candlekeep. O jogo cai ou prende na cena? (telemetria, 27/12/2026)

O relato (https://www.gibberlings3.net/forums/topic/41584-game-crashes-during-the-dukes-murder-arrest-dialogue-with-scs-installed-eetbgt/): com o Stratagems, no mesmo motor, o jogo fecha
quando o guarda (com a inteligencia dw#urbhl por cima da dele) vem prender. Aqui a equipe para onde nasce um dos sete que prendem (WATCH6), a acusacao e feita, ela se rende, e a cena ch6cut02 a leva a cela.
Uso: ~/.cache/eet-vaga.sh python3 provar_prisao_candlekeep.py COPIA DESTINO [--so-comparar]     ~3 min
Saida 0 = a conversa abriu, a equipe foi para a cela e a interface ficou a vista; 1 = o jogo caiu, prendeu ou a equipe nao saiu do lugar; 2 = sem prova (a conversa nao abriu)
"""
import argparse
import os
import re
import struct
import sys
from pathlib import Path

import provar_cena_escondida as ce

E, t = ce.E, ce.t
# quem prende e o WATCH6 (INITDLG), que a area cria com a acusacao, aqui em (4031,1308). O WATCH de ronda NUNCA prende, nem no BG1 original: o WANDATTK dele acaba em
# True -> RandomWalk e o roteiro da prisao, que vem depois, nao chega a rodar (3a rodada, 27/12: um minuto na frente de dois deles, calados)
AREA, CELA, PONTO = "BG2626", "BG2631", (4060, 1340)


LIVRE = "BG2613"  # da cela, o Tethtoril manda a equipe para ca por porta dimensional: e a historia seguindo (4a rodada, 27/12)


def fases():
    junta = " ".join(E(f"ActionOverride(Player{i},JumpToPoint([{PONTO[0] + 25 * i}.{PONTO[1]}]))") for i in range(1, 7))
    vai = " ".join(E(f'ActionOverride(Player{i},LeaveAreaLUA("{AREA}","",[{PONTO[0] + 25 * i}.{PONTO[1]}],0))') for i in range(1, 7))
    # o tempo e o que se espera DEPOIS da linha; a acusacao vem por ultimo, senao outro guarda fala antes de a equipe chegar
    return [(5000, E('SetGlobal("UVCENA","GLOBAL",1)')),
            # cada um pelo nome, como as cenas do jogo, e ANTES do capitulo 6: ele dispara a emboscada do ogro (DMWWOGREAMBUSH) onde a equipe esta, e quem luta nao viaja (2a rodada, 27/12)
            (12000, "uvAcha = {'me rendo', 'nada temos a temer'} uvUltima = true if not game:GetPartyAI() then game:ToggleAI() end " + vai + " " + E('SetGlobal("Chapter","GLOBAL",6)')),
            (4000, junta), (3000, "game:SelectAll() game:CenterOnGroupLeader() uvLog('diante do guarda')"), (60000, "uvLog('acusada') " + E('SetGlobal("Criminal","GLOBAL",1)')),
            (3000, "uvLog('depois da cena')"), (12000, E("SaveGame(1)")), (2000, "uvLog('fim')")]


def lua():
    vivo = t.PULSO.replace("Infinity_GetScriptVarInt('UVVOLTOU%d') == 1 and ", "").replace("uvN > %d and ", "")
    return t.r.MOTOR + t.vi.conv.FALA + vivo + t.MENUS + ce.div.MEDE + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def julgar(log, area):
    """(saida, o que dizer); area = onde o Player1 esta no save, ou None"""
    if "UVREF ERRO" in log:
        return 2, "SEM PROVA: " + log[log.index("UVREF ERRO"):].splitlines()[0]
    d = log[max(log.find("UVREF acusada"), 0):] if "UVREF acusada" in log else ""
    abriu, caiu = "menu Push WORLD_DIALOG" in d or "UVREF responde" in d, "(o jogo morreu)" in log
    if caiu and d:
        return 1, "o jogo CAIU " + ("durante a prisao" if abriu else "antes de a conversa abrir, como no relato")
    if not abriu:
        return 2, f"SEM PROVA: o guarda nao abriu a conversa; o protagonista estava em {area}" + ("" if (area or "").upper() == AREA else f", e nao em {AREA}: a viagem falhou")
    if "rendo" not in d and "temer" not in d:
        return 2, "SEM PROVA: a rendicao nao foi escolhida"
    if not re.search(r"UVREF fim\b", d):
        return 1, "o jogo prendeu depois de: " + (re.findall(r"UVREF (depois da cena|responde[^\n]*)", d) or ["a conversa"])[-1]
    if contas := [int(x) for x in re.findall(r"UVREF divida (-?\d+) ", d)]:
        if contas[-1]:
            return 1, f"sobrou conta da interface: {contas[-1]}"
    if (area or "").upper() == LIVRE:
        return 0, "a equipe se rendeu, foi para a cela, o Tethtoril a libertou e a interface ficou a vista"
    if (area or "").upper() != CELA:
        return 1, f"a equipe esta em {area}, e nao na cela ({CELA}) nem libertada ({LIVRE})"
    return 0, "a equipe se rendeu, foi para a cela e a interface ficou a vista"


def area_do_save(pasta):
    save = t.v.ultimo(pasta / "partida/fim") if (pasta / "partida/fim").is_dir() else None
    if not save:
        return None
    g = t.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    return next((g[o + 0x160 * i + 0x18:o + 0x160 * i + 0x20].split(b"\0")[0].decode("latin1") for i in range(n) if struct.unpack_from("<H", g, o + 0x160 * i + 2)[0] == 0), None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so", type=Path, default=ce.MEDIDOR)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.base, a.equipe = t.BASE, t.equipe()
    if not a.so_comparar:
        os.environ["UVABRIU_SO"] = str(a.so)
        # passo "log" repetido espera o dobro (40 s cada)
        passos = t.v.ABRE + "log:UVREF.diante.do.guarda foto:guarda log:UVREF.acusada espera:3 foto:conversa espera:12 foto:cena1 espera:20 foto:cena2 log:UVREF.depois.da.cena log:UVREF.depois.da.cena foto:depois log:UVREF.fim saves:fim,1 foto:fim"
        t.p.jogar(a, lua(), passos.split(), 4)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    s, diz = julgar(registro.read_text(encoding="utf-8", errors="replace"), area_do_save(a.destino))
    print(f"prisao em Candlekeep: {diz}")
    return s


if __name__ == "__main__":
    sys.exit(main())
