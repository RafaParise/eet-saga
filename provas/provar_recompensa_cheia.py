#!/usr/bin/env python3
"""provar_recompensa_cheia.py - numa COPIA: com as seis mochilas cheias, a recompensa da volta do Icewind Dale 1 (BLOOD) vai para onde? (achado 1b do DUET-ACHADOS-LUTH-20261228.md; pc-linux, 28/12/2026)

Nao joga o Vale: enche as mochilas (20 espadas longas por pessoa; cabem 16), poe FC_GLOBAL_IWD_VARIABLE em 5 (acabou de voltar) e chega ao mago em BG1001, que paga e poe 6.
Vale com o mago do mod do Icewind Dale e com o velho Luth (univo_vidente). O chao mora no save, no BG1001.ARE.
Uso: ~/.cache/eet-vaga.sh python3 provar_recompensa_cheia.py COPIA DESTINO [--so-comparar]      ~3 min
Saida 0 = a recompensa existe no save, com a equipe ou no chao (a linha diz onde); 1 = sumiu; 2 = sem prova (mochila com vaga, ou o mago nao pagou)
"""
import argparse
import re
import sys
from pathlib import Path

import provar_ida_ao_vale as t

E = t.r.eval_
ROTA = t.vi.ROTAS[False]
PREMIO, ENCHE, QUANTAS = "BLOOD", "SW1H01", 20
# quem nunca falou com o mago ouve a apresentacao, que vem antes do pagamento e acaba na viagem (final2, 28/12: a equipe foi parar no filme do Vale); quem volta de la ja falou com ele
VISTO = E('ActionOverride("FCIWDELM",SetNumTimesTalkedTo(1))')
SALVA = "game:SelectAll() game:CenterOnGroupLeader() "


def fases():
    enche = [(3000, " ".join(E(f'GiveItemCreate("{ENCHE}",Player{p},1,0,0)') for _ in range(QUANTAS))) for p in range(1, 7)]
    volta = " ".join(E(f'SetGlobal("{k}","GLOBAL",{v})') for k, v in {"Chapter": 7, "IWDEET_IWD1_COMPLETE": 1, "UVTEMPO": 1, "UVLUTHV": 1, "FC_GLOBAL_IWD_VARIABLE": 5}.items())
    # as variaveis antes de tudo: o mago puxa a conversa assim que ve a equipe, e com 0 ele oferecia a viagem (28/12)
    return [(5000, volta + " C:CreateCreature('kivan6') " + E('ActionOverride("Kivan",JoinParty())')), (12000, "game:SelectAll() uvC:MoveToArea('BG1001')"), *enche,
            (3000, SALVA + "uvLog('cheio.') " + E("SaveGame(1)")), (4000, "uvLog('cheio salva.')"), (20000, VISTO + " " + E("ActionOverride(Player1,JumpToPoint([345.480]))")), (2000, "uvLog('chama') " + VISTO + " " + E('ActionOverride("FCIWDELM",StartDialogNoSet(Player1))')),
            (6000, "if Infinity_GetScriptVarInt('FC_GLOBAL_IWD_VARIABLE') ~= 6 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end uvLog('pagou')"),
            (3000, SALVA + "uvLog('pago.') " + E("SaveGame(1)")), (4000, "uvLog('pago salva.')")]


def lua():
    base = t.lua(ROTA, convidados=False, familiares=False)
    return base[:base.index("uvP = {")] + "uvP = {\n" + "".join(f"  {{{ms}, function() {t.p.PRONTO}{x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    return (t.v.ABRE + "log:UVREF.cheio.salva[.] " * 3 + "foto:cheio saves:cheio,0 " + "log:UVREF.pago.salva[.] " * 4 + "foto:pago saves:pago,0").split()


def julgar(x):
    """x = {"cheio" e "pago": {"itens": Counter da equipe, "chao": Counter do BG1001, "fc": numero}}; devolve (saida, frase)"""
    if falta := [n for n in ("cheio", "pago") if n not in x]:
        return 2, f"SEM PROVA: a partida nao chegou a {falta[0]}"
    if x["pago"]["fc"] != 6:
        return 2, f"SEM PROVA: o mago nao pagou (FC_GLOBAL_IWD_VARIABLE {x['pago']['fc']})"
    if not x["cheio"]["chao"].get(ENCHE):
        return 2, "SEM PROVA: nenhuma espada sobrou no chao, entao as mochilas tinham vaga"
    if x["cheio"]["itens"].get(PREMIO) or x["cheio"]["chao"].get(PREMIO):
        return 2, "SEM PROVA: a recompensa ja existia antes de o mago pagar"
    if x["pago"]["itens"].get(PREMIO):
        return 0, "com as mochilas cheias, a recompensa ficou COM A EQUIPE"
    if x["pago"]["chao"].get(PREMIO):
        return 0, "com as mochilas cheias, a recompensa caiu NO CHAO, em BG1001"
    return 1, "a recompensa SUMIU: nem com a equipe, nem no chao de BG1001"


def ler(save):
    from collections import Counter
    x = t.vi.pas.ler(save)
    return {"itens": Counter(x["itens"]), "chao": Counter(i for (a, _k), its in x["baus"].items() if a.upper().startswith("BG1001") for i in its), "fc": t.p.ler(save)["globais"].get("fc_global_iwd_variable", 0)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        t.p.jogar(a, lua(), passos(), 4)
    x = {n: ler(s) for n in ("cheio", "pago") if (s := t.v.ultimo(a.destino / "partida" / n))}
    for n, z in x.items():
        print(f"{n}: FC {z['fc']}, com a equipe {ENCHE} {z['itens'].get(ENCHE, 0)} e {PREMIO} {z['itens'].get(PREMIO, 0)}; no chao {ENCHE} {z['chao'].get(ENCHE, 0)} e {PREMIO} {z['chao'].get(PREMIO, 0)}")
    registro = a.destino / "partida/jogo.log"
    for z in re.findall(r"UVREF ERRO (.*)", registro.read_text(encoding="utf-8", errors="replace"))[:3] if registro.is_file() else []:
        print("Lua:", z)
    saida, frase = julgar(x)
    print(frase)
    return saida


if __name__ == "__main__":
    sys.exit(main())
