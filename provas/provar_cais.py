#!/usr/bin/env python3
"""provar_cais.py - numa COPIA: no Icewind Dale 2, o homem do cais fala, o caixote do navio guarda, a vitoria devolve ao navio, a narracao deixa ficar ou partir, e o velho devolve tudo? (P282, P284, fatias 5 e 6 do univo_vidente; pc-linux, 27/12/2026)

A ida e a vitoria sao as de verdade (feitico do velho em AR0406; SH_LeaveSeveredHand = 1 no IW6300, que passa o filme). O caixote se abre com o mouse.
Uso: ~/.cache/eet-vaga.sh python3 provar_cais.py COPIA DESTINO [--so-comparar] [--sem-convidados] [--sem-familiares] [--sem-1281]      ~7 min
Saida 0 = guardou, voltou ao navio, ficou quando quis, partiu, e o velho devolveu itens, bolsa e ouro; 1 = nao; 2 = sem prova
"""
import argparse
import re
import sys
import tempfile
from pathlib import Path

import provar_luth_1281 as m
from provar_vitoria_hjollder import OUVE

b, t, E = m.b, m.t, m.E
ROTA = t.vi.ROTAS[True]
CAIXOTE = "640,360"  # MoveViewPoint poe o caixote no meio da tela
PRIMEIRA, SEGUNDA = "'Seguir em frente'", "'Ainda não. Há o que fazer'"
FALA = E('ActionOverride("uvluth2",StartDialogNoSet(Player1))')
MIRA = E("MoveViewPoint([2565.925],INSTANT)")
FOI = 'SetGlobal("UVTEMPO","GLOBAL",1)'
NOVO = ("Eu achei que os conhecia", "Talvez não fosse você", "A lei do conduto é uma só")
DE_QUEM_FOI = ("Ainda falta uma viagem", "o que veio de 1281")
PARADAS = {"antes": "AR0406", "chegada": "IW1000", "guardou": "IW1000", "navio": "IW1000", "ficou": "IW1000", "volta": "AR0406"}


def etapas():
    """[(ms, Lua)] no lugar da cena da volta"""
    salva = lambda n: (4000, f"uvLog('{n}.') " + E("SaveGame(1)"))  # noqa: E731
    da = " ".join(E(f'GiveItemCreate("{n}",Player1,{q},0,0)') for n, q in m.DADOS) + " " + E(f"GiveGoldForce({m.OURO})")
    return [(4000, da + f" uvAcha = {{{PRIMEIRA}}} uvLog('homem ' .. tostring(Infinity_GetScriptVarInt('UVLUTH2'))) " + FALA),
            (9000, MIRA), (3000, "uvLog('caixote.')"), (9000, "uvPoe()"), (2000, m.DEPOSITA), (3000, "uvLog('fecha.')"), salva("guardou"),
            (5000, "game:SelectAll() uvC:MoveToArea('IW1100')"), (9000, "uvLog('cidade ' .. tostring(Infinity_GetScriptVarInt('UVLUTHS')))"),
            (3000, E('SetGlobal("IWD_CHAPTER","GLOBAL",6)') + " game:SelectAll() uvC:MoveToArea('IW6300')"), (9000, "uvLog('vence.') " + E('SetGlobal("SH_LeaveSeveredHand","GLOBAL",1)')),
            (9000, "uvLog('espera o navio')"),
            (9000, "uvLog('navio ' .. tostring(Infinity_GetScriptVarInt('IWDEET_IWD2_COMPLETE')))"), salva("navio"),
            (4000, E(f'GiveItemCreate("{m.NA_MAO}",Player2,1,0,0)') + " " + E(f'GiveItemCreate("{m.BOLSA}",Player2,1,0,0)') + f" uvAcha = {{{SEGUNDA}}} " + MIRA), (3000, "uvLog('fechado.')"),
            (20000, "uvLog('ficou')"), salva("ficou"), (4000, "uvAcha = {'Esperar a última noite'} " + MIRA), (3000, "uvLog('parte.')")]


def fases(**quem):
    f = t.fases(ROTA, **quem)
    i = next(k for k, (_, x) in enumerate(f) if f'StartCutScene("{ROTA["cena"]}")' in x)
    return f[:i] + [(8000, "uvLog('comeca')"), *etapas()] + f[i + 1:]


def lua(nunca=False, **quem):
    """nunca = a equipe nunca foi a 1281: a rota a poe em Athkatla com UVTEMPO 1"""
    base = t.lua(ROTA, **quem)
    return m.sem_vigia(base[:base.index("uvP = {")] + b.LUA + OUVE + "uvP = {\n" + "".join(f"  {{{ms}, function() {'' if any(z in x for z in m.NO_BAU) else t.p.PRONTO}{x} end}},\n" for ms, x in fases(**quem)) + "}\n", 2).replace(*((FOI, FOI.replace(',1)', ',0)')) if nunca else ("", "", 0)))


def passos():
    pronto = f"clique:{b.co.PRONTO} "
    abre = lambda n, marca: f"log:UVREF.{marca}[.] espera:1 foto:{n} clique:{CAIXOTE} espera:4 foto:{n}-aberto "  # noqa: E731
    ida = " ".join(t.passos(ROTA)).split("foto:chegada saves:chegada,0")[0]
    return (ida + "foto:chegada saves:chegada,0 log:UVREF.comeca log:UVREF.homem espera:2 foto:homem " + abre("caixote", "caixote") + "log:UVREF.fecha[.] espera:1 foto:guardado " + pronto
            + "log:UVREF.guardou[.] espera:4 saves:guardou,0 log:UVREF.cidade espera:1 foto:cidade log:UVREF.vence[.] pula:UVREF.navio espera:1 foto:navio log:UVREF.navio[.] espera:4 saves:navio,0 "
            + abre("fechado", "fechado") + pronto + "espera:3 foto:narracao log:UVREF.ficou[.] espera:4 foto:ficou saves:ficou,0 " + abre("parte", "parte") + pronto
            + "espera:3 foto:partindo espera:35 foto:voltando espera:15 foto:voltou " + pronto + "log:UVREF.fim espera:3 foto:volta saves:volta,0").split()


def ler(save):
    s = b.pas.ler_sav(b.pas.arquivo(save, "baldur.sav").read_bytes())
    x = m.ler(save)
    return x | {"bau": b.da_loja(s["UVBAU2.STO"]) if "UVBAU2.STO" in s else {}}


def julgar(x, log, cinco=5, nunca=False):
    if falta := [n for n in PARADAS if n not in x]:
        return [f"SEM PROVA: a partida nao chegou a {falta[0]}"]
    ruim = [f"o Lua errou: {z}" for z in re.findall(r"UVREF ERRO (.*)", log)[:2]]
    for n, area in PARADAS.items():
        if x[n]["area"] != area:
            ruim.append(f"{n}: a equipe esta em {x[n]['area']}, esperava {area}")
        if fora := {k: a for k, a in x[n]["cinco"].items() if a != area}:
            ruim.append(f"{n}: ficaram para tras {fora}")
        if x[n]["equipe"] != x["chegada"]["equipe"] or len(x[n]["cinco"]) != cinco:
            ruim.append(f"{n}: {x[n]['equipe']} na equipe e {len(x[n]['cinco'])} convidados e familiares")
    for n in ("guardou", "volta"):
        ruim += [f"{n}: nao esta no caixote: {i}" for i, _q in m.DADOS if i not in {z[0] for z in x[n]["bau"]}]
    ouviu = " ".join(re.findall(r"UVREF OUVIU (.*)", log))
    diz, cala = (NOVO, DE_QUEM_FOI) if nunca else (DE_QUEM_FOI, NOVO)
    ruim += [f"Luth nao disse: {z}" for z in diz if z not in ouviu] + [f"Luth disse o que era do outro caso: {z}" for z in cala if z in ouviu]
    if "UVREF homem 1" not in log:
        ruim.append("o homem do cais nao apareceu")
    if "UVREF cidade 1" not in log:
        ruim.append("a equipe entrou na cidade e o homem nao sumiu")
    if x["ficou"]["globais"].get("uvluthf2", 0):
        ruim.append('"ainda nao" pediu a volta')
    if falta := {m.NA_MAO, m.BOLSA} - x["ficou"]["itens"]:
        return [*ruim, f"SEM PROVA: a equipe nao recebeu {sorted(falta)}"]
    v, g = x["volta"], x["volta"]["globais"]
    if m.NA_MAO in v["itens"]:
        ruim.append(f"o conduto nao tomou {m.NA_MAO}")
    if m.BOLSA not in v["itens"] or g.get(f"uvb2{m.BOLSA.lower()}") != 0:
        ruim.append(f"o velho nao devolveu a bolsa; marca {g.get(f'uvb2{m.BOLSA.lower()}')}")
    if "UVLIVR7" not in v["itens"]:
        ruim.append("o livro do Vale nao voltou com a equipe")
    if g.get("uvouro2", 0) or v["ouro"] != (certo := x["antes"]["ouro"] + x["ficou"]["ouro"] + m.PREMIO):
        ruim.append(f"a equipe voltou com {v['ouro']} de ouro, esperava {certo}; ainda com o velho {g.get('uvouro2', 0)}")
    if v["bau"] != x["ficou"]["bau"]:
        ruim.append("o caixote mudou durante a volta")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=t.BASE)
    ap.add_argument("--equipe", type=Path, default=t.equipe())
    for x in ("--sem-convidados", "--sem-familiares", "--so-comparar", "--sem-1281"):
        ap.add_argument(x, action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as tmp, m.na_copia(a.copia, Path(tmp) / "jogo"):
            t.p.jogar(a, lua(a.sem_1281, convidados=not a.sem_convidados, familiares=not a.sem_familiares), passos(), 4)
    registro = a.destino / "partida/jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: nao ha registro da partida em {registro}")
        return 2
    log = registro.read_text(encoding="utf-8", errors="replace")
    x = {n: ler(s) for n in PARADAS if (s := b.ultimo(a.destino / "partida" / n))}
    for n, z in x.items():
        print(f"{n}: {z['area']}, {z['equipe']} na equipe, {z['cinco']}, ouro {z['ouro']}, guardado {z['globais'].get('uvouro2', 0)}, caixote {sorted(z['bau'])}")
    ruim = julgar(x, log, 2 * (not a.sem_convidados) + 3 * (not a.sem_familiares), a.sem_1281)
    print(*ruim or ["guardou no caixote, venceu, voltou ao navio, ficou quando quis, partiu e recebeu tudo do velho"], sep="\n")
    return 2 if any(z.startswith("SEM PROVA") for z in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
