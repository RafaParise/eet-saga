#!/usr/bin/env python3
"""provar_fala_uma_vez.py - o fala_uma_vez.d em partida, com conversas de verdade das sete campanhas (P306 e P307; parise-linux, 30/12/2026)

O Minsc empresta a boca: fala cada conversa ate acabar e mais duas vezes; a Dynaheir, com a mesma conversa, e a vizinha que nao tem novidade. O gerador compila sobre a copia com um
contador em cada fala (so na prova), os .dlg entram durante a partida e saem no fim.
  um, dois   metade das conversas cada: toda fala uma vez, a final (ou a abertura sem sorteio que faz de final) duas vezes; a vizinha so ouve a final; os registros das falas no diario
  tres       abre o save da 'um' em outra partida: cada pessoa so a final
  loja       as falas do estalajadeiro ja ditas: a que abre a loja ainda sai, 2 vezes em 2 (foto da loja)
Uso: ~/.cache/eet-vaga.sh python3 provar_fala_uma_vez.py COPIA DESTINO [--so-comparar]      ~8 min, quatro partidas em fila
     --como-hoje: so a 'um' sem o conserto, para ver que a prova reprova
Saida 0 = tudo isso; 1 = alguma fala repetiu, faltou ou voltou; 2 = sem prova
"""
import argparse
import fcntl
import re
import sys
from pathlib import Path

import provar_registro_primeiro as r

PARTES = {"um": ("halfgu", "amgirl01", "dgengnt", "53gobfod"), "dois": ("cultist1", "ohdhelmk", "bdguar5", "poghm2")}
LOJA = "bart2"
MAIS = 2
# cada ordem espera a conversa anterior FECHAR: por relogio, um engasgo do PC empilhou tres ordens, a mesma fala abriu duas vezes e a prova reprovou o halfgu sem defeito (30/12, 11h45). No jogo nao da: nao se clica em ninguem com a conversa aberta
ESPERA = """
uvPediu, uvMarca, uvVisto, uvTenta, uvQuando = false, 0, 0, 0, 0
function uvEspera()
  if not uvPediu then return false end
  local t = Infinity_GetClockTicks()
  if uvFim ~= uvVisto then uvVisto, uvTenta = uvFim, 0 end
  uvTenta = uvTenta + 1
  if uvFim > uvMarca and uvTenta > 10 and t - uvVez > 1200 then uvPediu = false return false end
  if uvFim == uvMarca and uvTenta > 100 and t - uvQuando > 25000 then uvPediu = false uvLog('ninguem respondeu') return false end
  uvN, uvQ = uvN - 1, t + 100
  return true
end
function uvPede() uvPediu, uvMarca, uvVisto, uvTenta, uvQuando = true, uvFim, uvFim, 0, Infinity_GetClockTicks() end
"""
ACEITA = r.FALA.replace("worldPlayerDialogChoices[n]", "worldPlayerDialogChoices[1]")  # na loja a primeira resposta e o sim; a ultima, o nao
VEZ = "if uvEspera() then return end "


def contador(n, i):
    return f"UVN{n}_{i}".upper()[:32]


def contar(d, planos, lidas, como_hoje=False):
    """o .d da prova: o de verdade mais um contador por abertura; na final, o contador vai na acao dela"""
    out = [] if como_hoje else [re.sub(r"UVFIM(\d+)_(\d+) SAY @\d+ IF ~~ THEN EXIT", lambda m: f"UVFIM{m[1]}_{m[2]} SAY #1 IF ~~ THEN DO ~IncrementGlobal(\"UVN@_F\",\"GLOBAL\",1)~ EXIT", d)]
    if out:  # o nome da conversa em que cada final esta
        pedacos = re.split(r"(?m)^(?=// \w)", out[0])
        out = ["".join(p.replace("UVN@_F", contador(p[3:].split()[0], "F")) if "UVN@_F" in p else p for p in pedacos)]
    for n in planos:
        out += [f'ADD_TRANS_ACTION ~{n}~ BEGIN {i} END BEGIN END ~IncrementGlobal("{contador(n, i)}","GLOBAL",1)~' for i in sorted(e for e, x in enumerate(lidas[n]["estados"]) if x[3] >= 0)]
    return "\n".join(out) + "\n"


def cena(E, conversas, quantas, vizinha=True, prepara=()):
    calada = " ".join(E(f'ActionOverride("{q}",{a})') for q in ("MINSC", "DYNAHEIR") for a in ("SetNumTimesTalkedTo(1)", "MakeGlobalOverride()", *(f'ChangeAIScript("",{k})' for k in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT"))))
    cria = " ".join(E(f'ActionOverride(Player1,CreateCreature("{f}",[{x}.{y}],0))') for f, x, y in (("MINSC4", 1010, 730), ("DYNAHE4", 1050, 700)))
    diz = lambda q, c: (900, VEZ + f"uvPede() uvLog('diz {q.lower()} {c}') " + E(f'ActionOverride("{q}",StartDialogOverride("{c.upper()}",Player1))'))  # noqa: E731
    return [(800, "uvLog('comeca')"), (300, E('ActionOverride("imoen2",DestroySelf())') + " " + E('SetGlobal("TalkedToGorion","GLOBAL",1)') + " " + " ".join(E(x) for x in prepara)), (2500, cria), (1500, calada),
            *(x for c in conversas for x in [diz("MINSC", c)] * quantas(c) + ([diz("DYNAHEIR", c)] if vizinha else [])), (3300, VEZ + E("SaveGame(1)")), (4500, "uvLog('salvou.')"), (400, "uvLog('fim')")]


def seguir(globais, n, plano, lida):
    """{abertura: quantas vezes saiu} pelos contadores do save"""
    v = {i: globais.get(contador(n, i).lower(), 0) for i, e in enumerate(lida["estados"]) if e[3] >= 0}
    return {i: q for i, q in {**v, "F": globais.get(contador(n, "F").lower(), 0)}.items() if q}


def julgar(n, plano, saiu, finais):
    """(linha, certo?) de uma conversa: cada fala 'vez' uma vez, e o resto das conversas na final ou na abertura sem sorteio"""
    vez = {i for i, x in plano["falas"].items() if x["jeito"] == "vez"}
    fora = [i for i in vez if saiu.get(i, 0) != 1]
    resto = sum(q for i, q in saiu.items() if i not in vez)
    bom = not fora and resto == finais
    return f"{'certo    ' if bom else 'DIFERENTE'} {n}: {len(vez) - len(fora)} de {len(vez)} falas uma vez so; a final {resto} vez(es) (devia {finais})" + (f"; fora do certo: {[(i, saiu.get(i, 0)) for i in fora][:6]}" if fora else ""), bom


def reservar(copia, pasta=None):
    """trava da copia: durante a partida os .dlg da prova moram nela, e outra prova que a leia ve o conserto como se fosse o jogo (30/12, 11h55). None = em uso"""
    pasta = pasta or Path.home() / ".cache/pc-copia-em-uso"
    pasta.mkdir(parents=True, exist_ok=True)
    f = open(pasta / copia.name, "w")
    try:
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        f.close()
        return None
    return f


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--como-hoje", action="store_true")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    trava = reservar(a.copia)  # fica aberta ate o fim do programa
    if not trava:
        print(f"SEM PROVA: outra prova esta usando a {a.copia.name}; rodar depois dela")
        return 2
    import gerar_fala_uma_vez as q
    import gerar_registro_primeiro as g
    import provar_familiar as pf
    import provar_talentos_dados as d
    from sondar_arma_de_longe import no_override, t
    a.destino.mkdir(parents=True, exist_ok=True)
    todas = [*PARTES["um"], *PARTES["dois"], LOJA]
    planos, lidas, _textos, _ = q.montar(a.copia, set(todas))
    planos.pop("", None)
    if set(planos) != set(todas):
        print("SEM PROVA: o gerador nao fez", sorted(set(todas) - set(planos)))
        return 2
    partes = {"um": PARTES["um"]} if a.como_hoje else PARTES
    if not a.so_comparar:
        novas, saida = g.compilar(a.copia, contar(q.escrever(planos)[0], planos, lidas, a.como_hoje))
        if set(novas) != set(todas):
            print("SEM PROVA: nao compilou", saida)
            return 2
        arq = {f"{n}.dlg": b for n, b in novas.items()}
        t.por_base(d, a.destino / "base")
        grava = "log:UVREF.salvou[.] " * 5 + "espera:2 foto:fim saves:depois,1 " + "log:UVREF.fim "

        def rodar(nome, passos, etapas, base, fala=r.FALA):
            d.p.rodar(a.copia, a.destino, {nome: passos}, {nome: etapas}, base=base, juntos=1, ganchos={"name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, extra=fala + ESPERA, postos=lambda: no_override(a.copia, arq), prazo=300)
        for nome, conversas in partes.items():
            rodar(nome, cena(d.E, conversas, lambda c: len([x for x in planos[c]["falas"].values() if x["jeito"] == "vez"]) + MAIS), grava, a.destino / "base")
        if not a.como_hoje:
            s = d.v.ultimo(a.destino / "um/depois")
            if s:
                rodar("tres", cena(d.E, PARTES["um"], lambda c: 1, vizinha=False), grava, Path(s))
            ditas = [f'SetGlobal("{x["var"]}","GLOBAL",1)' for x in planos[LOJA]["falas"].values()]
            rodar("loja", [*cena(d.E, (), None, prepara=ditas)[:4], (3300, "uvLog('diz loja') " + d.E(f'ActionOverride("MINSC",StartDialogOverride("{LOJA.upper()}",Player1))')), (6000, "uvLog('loja.')"), (400, "uvLog('fim')")],
                  "log:UVREF.loja[.] foto:loja log:UVREF.fim", a.destino / "base", fala=ACEITA)
    ruim = False
    for nome, conversas in [*partes.items(), *([] if a.como_hoje else [("tres", PARTES["um"])])]:
        s = d.v.ultimo(a.destino / nome / "depois")
        if not s:
            print(f"SEM PROVA: a partida {nome} nao gravou o save")
            return 2
        globais = pf.ler(s)["globais"]
        if nome != "tres" and not any(seguir(globais, n, planos[n], lidas[n]) for n in conversas):
            print(f"SEM PROVA: na partida {nome} ninguem falou")
            return 2
        for n in conversas:
            linha, bom = julgar(n, planos[n], seguir(globais, n, planos[n], lidas[n]), MAIS + 1 + (nome == "tres"))
            ruim |= not bom
            print(nome, linha)
    if not a.como_hoje:
        log = (a.destino / "loja/jogo.log").read_text(encoding="utf-8", errors="replace")
        print("loja: olhar a foto", a.destino / "loja", "; passos no log:", len(re.findall(r"UVREF passo", log)))
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
