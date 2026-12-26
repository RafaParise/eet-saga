#!/usr/bin/env python3
"""blocos_perdidos.py - P87: dos blocos de roteiro do original que um mod tirou, o que era HISTÓRIA e não existe mais em lugar nenhum do jogo? Só lê.

  python3 ferramentas/blocos_perdidos.py JOGO --ler P87.json [--motivos docs/blocos-motivos.json] [--tudo]

P87.json é o despejo do historia_intacta.py. Ação de luta (magia, golpe, andar) não conta. História = variável, criatura criada, conversa aberta, item trocado,
fala na tela, saída de cena. Cada uma é procurada nos roteiros e conversas do JOGO: "mesmo" (no próprio arquivo), "outro" (só noutro) ou "sumiu".
Variável que ninguém lê, tirada a leitura do próprio roteiro perdido, não conta. Saída 1 = "sumiu" sem motivo escrito.
"""
import argparse
import json
import multiprocessing
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from historia_intacta import Jogo, bcs, dlg  # noqa: E402

VARIAVEL = {"SetGlobal", "SetGlobalTimer", "IncrementGlobal", "SetGlobalRandom", "SetGlobalTimerRandom"}
CENA = {"CreateCreature", "CreateCreatureObject", "CreateCreatureDoor", "CreateCreatureObjectDoor", "CreateCreatureOffScreen", "CreateCreatureObjectOffScreen",
        "StartDialogue", "StartDialogueNoSet", "StartDialog", "DialogInterrupt", "SetNumTimesTalkedTo", "GiveItem", "TakeItemReplace", "TransformItem", "GiveItemCreate",
        "EscapeArea", "EscapeAreaObject", "DestroySelf", "Kill", "ChangeEnemyAlly", "StartCutSceneMode", "StartCutScene", "DisplayString", "DisplayStringHead",
        "AddJournalEntry", "EraseJournalEntry", "AddexperienceParty", "Polymorph", "PolymorphCopy", "ChangeAnimation", "Unlock", "OpenDoor", "LeaveAreaLUA"}
FALA = {"DisplayString", "DisplayStringHead"}
AREAS = re.compile(r"^(GLOBAL|LOCALS|MYAREA|[A-Z0-9#!_]{2}\d{4})", re.I)


def nomes_ids(texto):
    return {int(m[1], 0): m[2] for m in re.finditer(r"^\s*(0x[0-9a-fA-F]+|\d+)\s+(\w+)\s*\(", texto, re.M)}


def acao(z, ids):
    """(nome, escopo+variável ou recurso, número) de uma ação compilada; None se não é de história"""
    m = re.match(r"\s*(\d+)\s*OB", z)
    if not m:
        return None
    n = ids.get(int(m[1]), m[1])
    if n not in VARIAVEL | CENA:
        return None
    # os cinco números e os dois textos do fim; nunca cortar em "OB": GLOBAL tem OB no meio (26/12)
    f = re.search(r'OB\s*(-?\d+)(?:\s+-?\d+){4}\s*"([^"]*)"\s*"[^"]*"\s*(?:OB\s*)?$', z)
    nums, a = ([f[1]], f[2].strip().upper()) if f else ([], "")
    num = nums[0] if nums and n in FALA | {"SetGlobal"} else ""
    return n, a, num


def historia(texto, ids):
    return [x for z in texto.split("=>", 1)[-1].split(" | ") if (x := acao(z, ids))]


def separa(v):
    """'GLOBALNome' -> (escopo, nome)"""
    m = AREAS.match(v)
    return (m[1].upper(), v[m.end():].upper()) if m else ("", v.upper())


CHAMADA = re.compile(r'(\w+)\(([^()]*)\)')


def le_arquivo(nome):
    """(ações de história, variáveis lidas) de um roteiro ou conversa; roda num processo filho, que herda JOGO e IDS"""
    d, faz, le = JOGO.dado(nome), set(), set()
    if not d:
        return nome, faz, le
    if not nome.endswith(".DLG"):
        for c, r in bcs(d):
            faz |= {x for _, y in r for z in y if (x := acao(z, IDS))}
            le |= {separa(s)[1] for t in c for s in re.findall(r'"([^"]+)"', t)}
        return nome, faz, le
    for _, cond, trans in dlg(d):
        for t in (cond, *(x[2] for x in trans)):
            le |= {s.upper() for s in re.findall(r'"([^"]+)"', t)}
        for x in trans:
            for n, args in CHAMADA.findall(x[3]):
                s = re.findall(r'"([^"]*)"', args)
                if n in VARIAVEL and len(s) > 1:
                    num = re.findall(r"-?\d+", args.rsplit('"', 1)[-1])
                    faz.add((n, s[1].upper() + s[0].upper(), num[0] if num and n == "SetGlobal" else ""))
                elif n in CENA:
                    faz.add((n, s[0].upper() if s else "", ""))
    return nome, faz, le


def indice(jogo, ids):
    """onde cada ação de história aparece e onde cada variável é lida, em todos os roteiros e conversas (4 processos: 32 s viram ~10)"""
    global JOGO, IDS
    JOGO, IDS = jogo, ids
    faz, le = defaultdict(set), defaultdict(set)
    jogo.do_bif(next(iter(jogo.chave)))
    with multiprocessing.get_context("fork").Pool(4) as filhos:
        for nome, f, q in filhos.imap_unordered(le_arquivo, jogo.nomes("BCS", "BS", "DLG"), 200):
            for x in f:
                faz[x].add(nome)
            for x in q:
                le[x].add(nome)
    return faz, le


def julga(arq, x, faz, le):
    """'mesmo', 'outro', 'ninguem lê' ou 'sumiu'"""
    onde = faz.get(x, set())
    if arq in onde:
        return "mesmo"
    if x[0].startswith("CreateCreature"):
        onde = {a for k, v in faz.items() if k[0].startswith("CreateCreature") and k[1] == x[1] for a in v}
        if arq in onde:
            return "mesmo"
    if x[0] in VARIAVEL:
        leem = le.get(separa(x[1])[1], set())
        if separa(x[1])[0] == "LOCALS":
            leem = {a for a in leem if a == arq or a.endswith(".DLG")}
        if not leem:
            return "ninguem lê"
    return "outro" if onde and separa(x[1])[0] != "LOCALS" else "sumiu"


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("jogo", type=Path)
    p.add_argument("--ler", type=Path, required=True)
    p.add_argument("--motivos", type=Path)
    p.add_argument("--tudo", action="store_true", help="mostra também as que só existem noutro arquivo")
    o = p.parse_args(argv)
    j = Jogo(o.jogo)
    ids = nomes_ids(j.dado("ACTION.IDS").decode("latin-1"))
    faz, le = indice(j, ids)
    achados = json.loads(o.ler.read_text())["achados"]
    motivos = json.loads(o.motivos.read_text(encoding="utf8")) if o.motivos else {}
    conta, casos, blocos = defaultdict(int), defaultdict(set), 0
    for comp, lista in achados.items():
        for x in lista:
            if x[1] != "bloco original sumiu":
                continue
            blocos += 1
            for h in historia(x[4], ids):
                v = julga(x[2], h, faz, le)
                conta[v] += 1
                if v in ("sumiu", "outro"):
                    casos[(v, comp, x[2], h)].add(x[3])
    sem = 0
    print(f"{blocos} blocos perdidos; ações de história: {dict(conta)}")
    for (v, comp, arq, h), onde in sorted(casos.items(), key=str):
        m = motivos.get(f"{arq} {h[0]} {h[1]}") or motivos.get(f"{arq} {h[0]}") or motivos.get(arq)
        if v == "sumiu" and not m:
            sem += 1
        if (v == "sumiu" and not m) or o.tudo:
            fora = f" ainda em {sorted(faz.get(h, []))[:4]}" if v == "outro" else ""
            print(f"  {v}: {comp} {arq} {h[0]}({h[1]}{',' + h[2] if h[2] else ''}) {sorted(onde)[0]}{fora}{' | ' + m if m else ''}")
    print(f"sumiram sem motivo: {sem}")
    return int(bool(sem))


if __name__ == "__main__":
    sys.exit(main())
