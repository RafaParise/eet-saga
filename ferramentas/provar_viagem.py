#!/usr/bin/env python3
"""provar_viagem.py - P3 e P4, numa COPIA com o componente 810: ida e volta ao Vale do Vento Gelado (ou a Targos) pela conversa com o Maladernoth.

A equipe chega a Barba de Ulgoth (BG1001) no capitulo 7 e conversa com o mago pela tela: o feitico acidental, a cena, a chegada a Abrigo-leste (ID1006).
La a prova dispara a mesma cena com que o fim do Icewind Dale manda a equipe de volta (IDTOEET), e o mago conta das cronicas. Com --segunda, o mesmo
em Athkatla (AR0406 > IW1000 > AR0406). Confere: cada item que a equipe levava ou ganhou la esta com ela ou no bau da partida, ouro, XP, niveis e abates, e o diario.
NAO prova jogar o Icewind Dale inteiro: o chefe final nao e lutado aqui.
Uso: python3 ferramentas/provar_viagem.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--segunda] [--so-comparar]   (~3 min)
Saida 0 = tudo certo; 1 = perdeu ou mudou algo; 2 = a partida nao acabou.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402
import provar_convite as conv  # noqa: E402
import provar_familiar as p  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

ROTAS = {False: {"de": "BG1001", "chega": "ID1006", "capitulo": 7, "cena": "IDTOEET", "tempo": 1, "fim": ("IWDEET_IWD1_COMPLETE", "IWDEET_HOW_COMPLETE"),
                 "falas": ["Só completei", "segure isso", "sempre fomos nós"]},
         True: {"de": "AR0406", "chega": "IW1000", "capitulo": 18, "cena": "IWTOEET", "tempo": 2, "fim": ("IWDEET_IWD2_COMPLETE",),
                "falas": ["tenha espirrado", "quem paga a conta"]}}
ACHA = ["Quem é você", "Quero ouvir a sua história", "conte comigo", "estou pronto", "Lembro-me de tudo", "O que o traz a Athkatla", "precisa ser resolvido"]
PARADAS = ("antes", "chegada", "volta")
RECRUTA = {"Kivan": "kivan6"}


def fases(rota):
    ev = r.eval_
    salva = p.OLHA + ev("SaveGame(1)")
    fala = ev('ActionOverride("FCIWDELM",StartDialogNoSet(Player1))')
    antes = ev(f'SetGlobal("Chapter","GLOBAL",{rota["capitulo"]})') + (" " + ev('SetGlobal("UVTEMPO","GLOBAL",1)') if rota["tempo"] == 2 else "")
    # P56: um recrutavel faz a viagem junto com os criados
    antes += " " + " ".join(f"C:CreateCreature('{f}') " + ev(f'ActionOverride("{n}",JoinParty())') for n, f in RECRUTA.items())
    return [(5000, antes), (12000, f"game:SelectAll() uvC:MoveToArea('{rota['de']}')"), (6000, salva),
            (30000, fala),
            (6000, f"if Infinity_GetScriptVarInt('IWD_CHAPTER') ~= 0 or Infinity_GetScriptVarInt('PARTY_IN_ICEWIND_DALE') ~= 1 then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end " + salva),
            # vazia: o Escape que passa o texto da chegada para aqui. Na cena da volta ele deixa o jogo sem interface (P82 do pc-linux; travou 2 das viagens desta prova)
            (45000, ""),
            (8000, " ".join(ev(f'SetGlobal("{g}","GLOBAL",1)') for g in rota["fim"]) + " " + ev("StartCutSceneMode()") + " " + ev(f'StartCutScene("{rota["cena"]}")')),
            # na volta o proprio mago puxa a conversa; so salva depois que ele fecha a historia (6 ou 12)
            (6000, f"if Infinity_GetScriptVarInt('FC_GLOBAL_IWD_VARIABLE') ~= {rota['tempo'] * 6} then uvN = uvN - 1 uvQ = Infinity_GetClockTicks() + 1000 return end " + salva), (1000, "uvLog('fim')")]


def lua(rota):
    acha = ", ".join(f"'{x}'" for x in ACHA + rota["falas"])
    fala = re.sub(r"uvAcha = \{.*?\}", lambda _: f"uvAcha = {{{acha}}}", conv.FALA, count=1)
    return r.MOTOR + fala + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO}{x} end}},\n" for ms, x in fases(rota)) + "}\n"


def passos(rota):
    t, nomes = v.ABRE, iter(PARADAS)
    for i, (ms, x) in enumerate(fases(rota), 1):
        t += "espera:45 foto:voltando espera:25 foto:voltou " if i == 8 else ""
        t += f"pula:UVREF.fase.6[.] " if i == 6 else f"log:UVREF.fase.{i}[.] " * 4  # na chegada: texto do capitulo e a cena com o Hrothgar
        if "SaveGame" in x:
            nome = next(nomes)
            t += f"espera:3 foto:{nome} saves:{nome},0 "
        elif "StartDialog" in x:
            t += f"espera:6 foto:conversa{i} " + ("espera:20 pula:UVREF.fase.5[.] " if i == 4 else "")  # depois da conversa toca o video de abertura do Icewind Dale
    return t.split()


def comparar(lidas, log, rota):
    a, ruim = lidas["antes"], []
    for nome, area in zip(PARADAS, (rota["de"], rota["chega"], rota["de"])):
        if lidas[nome]["area"] != area:
            ruim.append(f"{nome}: a equipe esta em {lidas[nome]['area']}, esperava {area}")
    d = lidas["volta"]
    ruim += [f"{n} nao entrou na equipe: a prova nao vale para recrutavel" for n in RECRUTA if n.lower() not in " ".join(a["fichas"]).lower()]
    if list(a["fichas"]) != list(d["fichas"]):
        ruim.append(f"equipe {list(a['fichas'])} -> {list(d['fichas'])}")
    for q, x in a["fichas"].items():
        if y := d["fichas"].get(q):
            ruim += [f"{q}: {t}" for t in c.diferencas(x, y)] + ([f"{q}: feitos {x['feitos']} -> {y['feitos']}"] if x["feitos"] != y["feitos"] else [])
            ruim += [f"{q}: xp {x['xp']} -> {y['xp']}"] if y["xp"] < x["xp"] else []
    # o que ela levava ao partir MAIS o que tinha la: ate 26/12 so o primeiro era cobrado, e a volta destruia tudo o que vinha do Icewind Dale com a prova em 0
    if falta := pas.perdidos({"itens": a["itens"] + lidas["chegada"]["itens"]}, d, {rota["de"]}):
        ruim.append(f"sumiu {dict(falta)}")
    if d["ouro"] < a["ouro"]:
        ruim.append(f"ouro {a['ouro']} -> {d['ouro']}")
    return ruim + [f"nao respondeu: {f}" for f in rota["falas"] if f"responde" not in log or f not in log]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--segunda", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    rota = ROTAS[a.segunda]
    if not a.so_comparar:
        p.jogar(a, lua(rota), passos(rota), 4)
    lidas = {}
    for nome in PARADAS:
        s = v.ultimo(a.destino / "partida" / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        x = lidas[nome] = pas.ler(s)
        print(nome, x["area"], "ouro", x["ouro"], "itens com a equipe", sum(x["itens"].values()), "xp", [y["xp"] for y in x["fichas"].values()])
    ruim = comparar(lidas, (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace"), rota)
    print(*ruim or ["ida e volta pela conversa: equipe, niveis, abates, ouro e itens iguais"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
