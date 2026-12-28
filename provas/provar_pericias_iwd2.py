#!/usr/bin/env python3
"""provar_pericias_iwd2.py - P90, numa COPIA com o componente 1360: a pericia do Icewind Dale 2 muda o numero da pessoa e abre a resposta certa? (univo-core, 26/12/2026)

  ficha     um ladrao por pericia recebe 4 e depois 10 pontos: a habilidade tem de subir 5 por ponto (50, nao 70: o valor novo tira o velho); o controle nao recebe nada
  conversa  quatro pessoas (Carisma alto ou baixo, com e sem Diplomacia 10) e mais duas por Blefar, Intimidar e Sobrevivencia (Carisma baixo, com e sem 10 pontos) diante das duas condicoes que o conversas_pericia.py escreve: a de quem passa e a de quem falha.
            O motor avalia resposta de conversa e bloco de roteiro com a mesma funcao (CAICondition::Hold, chamada por CGameDialogReply::Hold)
  fala0, fala1  a conversa de verdade do batedor goblin (30GOBVUN) com o Abdel, Inteligencia 10, sem e com Diplomacia 10: a foto mostra se "A pergunta melhor e..." aparece
Uso: python3 provar_pericias_iwd2.py COPIA DESTINO [--so-comparar]    ~1 min
Saida 0 = como esperado; 1 = o motor deu outra coisa; 2 = falta prova.
"""
import argparse
import struct
import sys
from pathlib import Path

import provar_talentos_dados as d

pt, pr, pe, p, v, E, g = d.pt, d.pr, d.pe, d.p, d.v, d.E, d.g
import conversas_pericia as cp  # noqa: E402
import gerar_pericias as gp  # noqa: E402

LE = {0: "LORE", 5: "TRAPS", 6: "HIDEINSHADOWS", 8: "LORE", 9: "STEALTH", 10: "LOCKPICKING", 11: "PICKPOCKET", 12: "TRAPS", 13: "LORE"}
STATS = sorted(set(LE.values()))
DADOS = (4, 10)
PASSO = {1: (1, 6)}  # a Empatia da um uso no 1 e outro no 6; a janela passa por todos os pontos
SESSENTA = dict.fromkeys((0x45, 0x66, 0x67, 0x68, 0x69, 0x6A), 60)  # esconder-se, conhecimento, trancas, silencio, armadilhas, carteiras: sem base, a penalidade do bicho some no zero e a conta engana
MUDOS = [n for n in gp.PERICIAS if n not in LE]  # so conversa ou usos por dia: vale a escolha na ficha
QUEM = {"uvpc0": (18, True, 4), "uvpc1": (18, False, 4), "uvpc2": (8, True, 4), "uvpc3": (8, False, 4),  # Carisma, tem a pericia?, qual (4 = Diplomacia)
        **{f"uvpd{n:02d}{x}": (8, x == "c", n) for n in (2, 7, 15) for x in "cs"}}  # Blefar, Intimidar e Sobrevivencia: Carisma baixo, com e sem (28/12)
PASSA = {n: cp.conserta("CheckStatGT(LastTalkedToBy,14,CHR)\n", [(n, "GT", 5)]) for n in (2, 4, 7, 15)}
FALHA = {n: cp.conserta("CheckStatLT(LastTalkedToBy,15,CHR)\n", [(n, "LT", 6)]) for n in (2, 4, 7, 15)}
ESPERA = {q: (1, 0) if car > 14 or tem else (0, 1) for q, (car, tem, _) in QUEM.items()}
MAIOR = 150


def medidas():
    out = [(f"UVPM{i:02d}", f"uvpa{n:02d}", s, n) for i, (n, s) in enumerate(LE.items())]
    return out + [(f"UVPM{50 + i}", "uvpa99", s, None) for i, s in enumerate(STATS)]


def roteiro():
    ler = "".join(g.bloco([f'Global("{gl}","GLOBAL",0)', 'GlobalGT("UVQPRON","GLOBAL",0)', f'CheckStat("{q}",{x},{s})'], [f'SetGlobal("{gl}","GLOBAL",{x + 1000})']) for gl, q, s, _ in medidas() for x in range(MAIOR))
    for q, (_, _, n) in QUEM.items():
        for lado, t in (("P", PASSA[n]), ("F", FALHA[n])):
            ler += g.bloco(['GlobalGT("UVQPRON","GLOBAL",0)', *t.replace("LastTalkedToBy", f'"{q}"').split("\n")[:-1]], [f'SetGlobal("{q.upper()}{lado}","GLOBAL",1)'])
        ler += g.bloco(['GlobalGT("UVQPRON","GLOBAL",0)', f'Exists("{q}")'], [f'SetGlobal("{q.upper()}V","GLOBAL",1)'])
    return ler


def gente(molde):
    arq = {f"uvpa{n:02d}.cre": pt.bicho(molde, f"uvpa{n:02d}", ficha=d.FICHA | pt.LADRAO | SESSENTA) for n in [*gp.PERICIAS, 99]}
    arq |= {f"{q}.cre": pt.bicho(molde, q, ficha=d.FICHA | pt.LADRAO | {0x23E: car}) for q, (car, _, _) in QUEM.items()}
    arq["uvqleit.cre"] = pt.bicho(molde, "uvqleit", ficha=dict(zip(range(0x248, 0x24E), b"UVQLER")))
    b = bytearray(pt.bicho(molde, "uvpgob"))
    b[0x2CC:0x2D4] = b"30GOBVUN"
    arq["uvpgob.cre"] = bytes(b)
    return arq, [E(f'ActionOverride(Player1,CreateCreature("{n[:-4]}",[{700 + 50 * (i % 10)}.{420 + 60 * (i // 10)}],0))') for i, n in enumerate(arq)]


def fases(cria):
    junto = lambda xs, ms: [(ms, " ".join(xs[i:i + 12])) for i in range(0, len(xs), 12)]  # noqa: E731
    da = lambda k: [E(f'ActionOverride("uvpa{n:02d}",ApplySpellRES("{gp.nome(n, PASSO.get(n, DADOS)[k])}",Myself))') for n in gp.PERICIAS]  # noqa: E731
    fala = [E(f'ActionOverride("{q}",ApplySpellRES("{gp.nome(n, 10)}",Myself))') for q, (_, tem, n) in QUEM.items() if tem]
    return [(800, "uvLog('comeca')"), *junto(cria, 250), (2500, "uvLog('criados')"), *junto(da(0), 300), (1500, "uvLog('quatro')"), *junto(da(1) + fala, 300), (3000, "uvLog('dez')"),
            (500, E('SetGlobal("UVQPRON","GLOBAL",1)')), (6000, "uvLog('lidos')"), (3000, E("SaveGame(1)")), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def jogar(copia, destino):
    if not copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    over, base = copia / "override", destino / "base"
    arq, cria = gente(d.mm.alvo(d.mm.gm.Leitor(copia), "a"))
    arq["uvqler.bcs"] = d.compilar(copia, roteiro)
    if [n for n in arq if (over / n).exists()]:
        sys.exit("a copia ja tem o elenco desta prova: tirar antes")
    d.r.shutil.rmtree(base, ignore_errors=True)
    d.r.shutil.copytree(p.BASE, base)
    gam = v.gam_de(base)
    gam.write_bytes(d.mm.forte(gam.read_bytes()))
    try:
        for n, b in arq.items():
            (over / n).write_bytes(b)
        for y in p.rodar(copia, destino, {"pericias": fases(cria), "fala0": conversa(False), "fala1": conversa(True)},
                         {"pericias": "log:UVREF.dez foto:meio log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim", **dict.fromkeys(("fala0", "fala1"), "log:UVREF.falando foto:fala log:UVREF.fim")}, base=base, juntos=1)["pericias"]:
            if y.startswith(("ERRO", "nao")):
                print(y)
    finally:
        for n in arq:
            (over / n).unlink(missing_ok=True)


def conversa(com):
    da = [(1500, E(f'ActionOverride(Player1,ApplySpellRES("{gp.nome(4, 10)}",Myself))'))] if com else []
    return [(800, "uvLog('comeca')"), (1500, E('ActionOverride(Player1,CreateCreature("uvpgob",[-1.-1],0))')), *da, (4000, E('ActionOverride("uvpgob",StartDialogNoSet(Player1))')), (6000, "uvLog('falando')"), (400, "uvLog('fim')")]


def julgar(pasta):
    ss = pr.dos_saves(pasta)
    if len(ss) != 1:
        yield None, f"{len(ss)} saves de 1"
        return
    gl = pe.globais(pe.ultimo(pasta / "s0"))
    base = {s: gl.get(n, 0) - 1000 for n, q, s, t in medidas() if t is None}
    for n, q, s, t in medidas():
        if t is None:
            yield (None if base[s] < 0 else True), f"controle: {s} {base[s]}"
            continue
        lido, quer = gl.get(n, 0) - 1000, base[s] + gp.POR_PONTO * DADOS[1]
        yield (None if lido < 0 or base[s] < 0 else lido == quer), f"{gp.PERICIAS[t][0]} 10: {s} de {base[s]} para {lido}, esperado {quer}"
    for n in gp.PERICIAS:
        f = ss[0].get(f"uvpa{n:02d}")
        tem = d.escolhas(f).get(f"UVP{n:02d}") if f else None
        yield (None if f is None else tem == PASSO.get(n, DADOS)[1]), f"{gp.PERICIAS[n][0]}: na ficha do save {tem}, esperado {PASSO.get(n, DADOS)[1]}"
    f = ss[0].get("uvpa01")
    if f:
        usos = d.poderes_de(f).get(gp.ENCANTAR, 0)
        yield usos == 2, f"Empatia com Animais 6: {usos} usos de Encantar Animal, esperado 2"
    for q, (car, tem, n) in QUEM.items():
        if not gl.get(f"{q.upper()}V"):
            yield None, f"{q} nao apareceu"
            continue
        deu = tuple(gl.get(f"{q.upper()}{x}", 0) for x in "PF")
        yield deu == ESPERA[q], f"Carisma {car} {'com' if tem else 'sem'} {gp.PERICIAS[n][0]}: passa {deu[0]}, falha {deu[1]}; esperado {ESPERA[q]}"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("copia", type=Path)
    a.add_argument("destino", type=Path)
    a.add_argument("--so-comparar", action="store_true")
    a = a.parse_args(argv)
    if not a.so_comparar:
        jogar(a.copia.resolve(), a.destino.resolve())
    pior = 0
    for ok, diz in julgar(a.destino / "pericias"):
        print({True: "certo ", False: "ERRADO", None: "FALTA "}[ok], diz)
        pior = max(pior, {True: 0, None: 1, False: 2}[ok])
    return (0, 2, 1)[pior]


if __name__ == "__main__":
    sys.exit(main())
