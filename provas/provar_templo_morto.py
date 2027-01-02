#!/usr/bin/env python3
"""provar_templo_morto.py - P283, numa COPIA _prova-* com o 1650: convidada morta, SALVAR, CARREGAR, ressuscitar por templo PAGO, e comparar com o save de ANTES da morte (univo-core, 01/01/2027)

A equipe tem o Minsc e a Dynaheir convidados. Salva com ela viva, ela morre, salva, muda uma variavel (UVSUJO), carrega esse save (a variavel some: prova de que carregou), salva, abre o templo
11RAGNIB, clica no retrato dela e paga a Ressurreicao. O corpo nao e um item: ela segue morta no retrato de convidada, e o que levava cai no chao, como acontece com qualquer um dos seis.
Cobra: morta e convidada antes e depois de carregar; viva depois do templo, com o ouro cobrado; experiencia, vida maxima, raca, classe, niveis, atributos e lugar na lista iguais aos de antes da
morte; cada item que ela levava, com ela ou no chao daquela area, nenhum sumido e nenhum em dobro.
Uso: ~/.cache/eet-vaga.sh python3 provar_templo_morto.py COPIA DESTINO [--base SAVE] [--campanha C#STSD] [--so-comparar]      ~2 min
     sem --base, a rua do Baldur's Gate das outras provas; Dragonspear: --base .../base-sod --campanha C#STSD
Saida 0 = tudo isso; 1 = algo diferente; 2 = sem prova
"""
import argparse
import os
import re
import struct
import sys
from collections import Counter
from pathlib import Path

import provar_captura_morto as cm
import provar_levanta_onde as lo
import provar_loja_convidado as lj
import provar_morto_na_viagem as mv

ida, p, r, v = lj.ida, lj.p, lj.r, lj.v
QUEM, SUJO = mv.MORTA, "UVSUJO"
PARADAS = ("viva", "morta", "carregou", "templo")


def fases():
    """[(nome, ms de folga DEPOIS, so no mundo?, Lua)]"""
    ev = r.eval_
    salva = p.OLHA + ev("SaveGame(1)")
    cria, vira = lj.d.fases()[1:3]
    perto = " ".join(ev(f'ActionOverride("{q}",{a})') for q in lj.PERTO for a in ("ClearActions(Myself)", "JumpToObject(Player1)"))  # a loja so atende quem esta perto; serve em qualquer mapa
    return [("cria", cria[0], True, cria[1]), ("vira", vira[0], True, vira[1] + " " + ev("GivePartyGold(20000)")), ("perto", 5000, True, perto), ("viva", 6000, True, salva),
            ("morre", 6000, True, ev(f'Kill("{QUEM}")')), ("morta", 6000, True, salva), ("suja", 1500, True, ev(f'SetGlobal("{SUJO}","GLOBAL",1)')),
            ("carrega", 14000, True, "loadScreen:LoadGame('000000001-(Abdel)-Gravação-Rápida-2')"), ("carregou", 6000, True, salva),
            ("templo", 5000, True, ev(f'ActionOverride(Player1,StartStore("{lj.TEMPLO}",Player1))')), ("cura", 5000, False, "uvPainel('STORE_HEALING')"), ("compra", 4000, False, "uvRessuscita()"),
            ("fecha", 6000, False, "storeScreen:OnMainDoneButtonClick()"), ("paga", 6000, True, salva), ("fim", 1000, False, "uvLog('fim')")]


def lua():
    return r.MOTOR + lj.AJUDA + "uvP = {\n" + "".join(f"  {{{ms}, function() {p.PRONTO if mundo else ''}{x} end}},\n" for _, ms, mundo, x in fases()) + "}\n"


def passos():
    n = {nome: i for i, (nome, *_) in enumerate(fases(), 1)}

    def fase(nome):
        return f"log:UVREF.fase.{n[nome]}[.] "
    return (v.ABRE + fase("viva") + "saves:viva,1 foto:viva " + fase("morta") + "foto:morta saves:morta,2 " + fase("carregou") + "foto:carregou saves:carregou,3 " + fase("cura")
            + f"espera:1.5 clique:{lj.l.RETRATO[QUEM]} espera:1 foto:templo " + fase("compra") + "espera:1 foto:comprou " + fase("paga") + "foto:paga saves:templo,4 " + fase("fim")).split()


def ler(save):
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x30)
    lista = []
    for q in range(o, o + 352 * n, 352):
        co, ct = struct.unpack_from("<II", g, q + 4)
        b = g[co:co + ct]
        if ct and b[0x270] == ida.FAMILIAR:
            io, k = struct.unpack_from("<II", b, 0x2BC)
            lista.append((ida.c.txt(b[0x280:0x2A0]).upper(), ida.c.txt(g[q + 0x18:q + 0x20]).upper(), bool(struct.unpack_from("<I", b, 0x20)[0] & 0x800),
                          Counter(ida.c.txt(b[z:z + 8]).upper() for z in range(io, io + 20 * k, 20))))
    area = lo.area_do_primeiro(save)
    return {"ouro": struct.unpack_from("<I", g, 0x18)[0], "area": area, "campanha": lo.campanha_de(save), "lista": [x[0] for x in lista], "dela": [x[1:] for x in lista if x[0] == QUEM],
            "ficha": mv.ficha(save), "chao": Counter(i.upper() for x in cm.no(cm.pas.ler(save), area).values() for i in x.elements()), "sujo": SUJO.encode() in g}


def comparar(s, log, campanha=""):
    viva, morta, carregou, templo = (s[x] for x in PARADAS)
    if len(viva["dela"]) != 1 or viva["dela"][0][1] or not viva["dela"][0][2]:
        return [f"SEM PROVA: ela devia comecar viva, convidada e com itens: {viva['dela']}"]
    if len(morta["dela"]) != 1 or not morta["dela"][0][1]:
        return [f"SEM PROVA: ela nao morreu, ou saiu da lista ao morrer: {morta['dela']}"]
    if carregou["sujo"]:
        return ["SEM PROVA: o save nao foi carregado (a variavel posta depois dele ainda esta la)"]
    if campanha and {x["campanha"] for x in s.values()} != {campanha.upper()}:
        return [f"SEM PROVA: a partida nao ficou em {campanha}: { {n: x['campanha'] for n, x in s.items()} }"]
    ruim = []
    for nome, morto in (("carregou", True), ("templo", False)):
        x = s[nome]
        if len(x["dela"]) != 1 or x["dela"][0][:2] != (x["area"], morto):
            ruim.append(f"{nome}: devia estar {'morta' if morto else 'viva'}, convidada, uma vez e em {x['area']}: {x['dela']}")
    for nome in ("morta", "carregou", "templo"):
        x = s[nome]
        if x["lista"] != viva["lista"]:
            ruim.append(f"{nome}: o lugar na lista de convidados mudou: {viva['lista']} > {x['lista']}")
        tinha, tem = viva["dela"][0][2] + viva["chao"], sum((y[2] for y in x["dela"]), Counter()) + x["chao"]
        if tinha != tem:
            ruim.append(f"{nome}: itens dela e do chao: sumiram {dict(tinha - tem)}, sobraram {dict(tem - tinha)}")
    ruim += mv.comparar_ficha(viva["ficha"], templo["ficha"])
    preco = re.search(r"UVREF curas .* custo (\d+)", log)
    if not preco or not int(preco[1]) or carregou["ouro"] - templo["ouro"] != int(preco[1]):
        ruim.append(f"o templo devia cobrar o que mostrou: {preco and preco[1]}, ouro {carregou['ouro']} > {templo['ouro']}")
    return ruim + ["SEM PROVA: Lua: " + e for e in re.findall(r"UVREF ERRO (.*)", log)]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path, default=ida.BASE)
    ap.add_argument("--campanha", default="")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not lj.convidados.serve(a.copia) or "UV_CONVIDADOS" not in (a.copia / "override/ui.menu").read_text(encoding="utf-8", errors="replace"):
            print("SEM PROVA: a copia nao tem o componente 1650, ou a biblioteca nao conhece o executavel dela")
            return 2
        a.equipe = ida.equipe()
        if a.campanha:
            a.base = lo.na_campanha(a.base, a.destino, a.campanha)
        os.environ.setdefault("UVABRIU_SO", str(lj.convidados.compilar()))
        try:
            p.jogar(a, lua(), passos(), 5)
        except SystemExit as e:   # copia ocupada sai com 1, que aqui quer dizer defeito
            print("SEM PROVA: a partida nao aconteceu:", e)
            return 2
    s = {n: v.ultimo(a.destino / "partida" / n) for n in PARADAS}
    if not all(s.values()):
        print("SEM PROVA: faltam saves:", *(n for n, x in s.items() if not x))
        return 2
    log = (a.destino / "partida/jogo.log").read_text(encoding="utf-8", errors="replace")
    print(*re.findall(r"UVREF ((?:painel|curas|ERRO).*)", log), sep="\n")
    s = {n: ler(x) for n, x in s.items()}
    for n, x in s.items():
        print(n, {k: dict(y) if isinstance(y, Counter) else y for k, y in x.items()})
    ruim = comparar(s, log, a.campanha)
    print(*ruim or [f"em {s['templo']['area']}, a convidada morta foi salva, carregada e ressuscitada pelo templo pago, com a mesma ficha, o mesmo lugar e todos os itens"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
