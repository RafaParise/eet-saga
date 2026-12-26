#!/usr/bin/env python3
"""missoes_com_recrutavel.py - P227: toda missao da saga em que um recrutavel acompanha, e resgatado, espera ou vai embora, com a condicao de vaga (so le o jogo; pc-linux, 26/12/2026)

Uma linha por pessoa e missao. Missao = a do diario do jogo (createQuest do bgee.lua, pelo missoes.py da EET). O laco entre as duas sai do codigo:
  entra    a conversa em que a pessoa entra na equipe grava esta missao
  pede     a conversa dela na equipe (a J) grava a missao, ou a grava alguem que so fala se ela esta la
  leva     a entrada so e gravada com ela presente (o mesmo estado nao tem outra resposta que grave a missao sem citar a pessoa), ou a acao mexe com ela
  comenta  ela so da palpite: a missao anda igual sem ela. Decidido por regra: nao pede vaga
  sai      no mesmo pedaco de conversa ela deixa a equipe (LeaveParty) ou foge
Quem entra sem missao nenhuma tambem tem linha (missao 0): e onde falta vaga ao recrutar.
Decisao em missoes-convidado-motivos.json, {"pessoa|missao": {"decisao": ..., "motivo": ...}}; missao 0 = o recrutamento em si:
  convidar   com a equipe cheia, tem de poder vir como convidada (7a ou 8a)
  acompanha  ja esta no grupo: nao traz ninguem novo, mas a missao tem de andar tambem com ela convidada
  nao        nao faz sentido, com o motivo
Quem so comenta (laco "comenta", ou "comenta" e "leva" sem entrar, pedir nem sair) nao precisa de linha: sai no relatorio a parte.
Uso: python3 missoes_com_recrutavel.py JOGO [--md ARQ] [--json ARQ]      saida 1 = linha sem decisao, ou decisao que sobrou
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

import magias_iguais as g

sys.path.insert(0, str(g.EET / "ferramentas"))
import missoes  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402

MOTIVOS = Path(__file__).with_name("missoes-convidado-motivos.json")
FORA = {"ttxan", "ttbran", "ttimoen", "ttjaheir", "ttminsc", "idiot01", "none"}  # tutorial e teste
IGUAIS = {"imoen": "imoen2", "imoen2_": "imoen2", "shar-teel": "sharteel", "ohhfak": "clara"}
VAGA = re.compile(r"!?\s*NumInParty\w*\(\s*\d+\s*\)", re.I)
ENTRA = re.compile(r'(?:ActionOverride\("([^"]+)",\s*)?JoinParty\w*\(', re.I)
SAI = re.compile(r"LeaveParty\(|EscapeArea\w*\(", re.I)
CAMPANHA = (("bd", "SoD"), ("bg", "BG1"), ("id", "IWD1"), ("iw", "IWD2"), ("oh", "BG2"), ("ar4", "ToB"), ("ar5", "ToB"), ("ar6", "ToB"), ("ar", "BG2"))


def transicoes(d):
    """[(estado, condicao do estado, condicao, acao, entrada do diario ou 0, dialogo seguinte, estado seguinte)]"""
    if d[:8] != b"DLG V1.0":
        return []
    ne, oe, nt, ot, ogs, ngs, ogt, ngt, oa, na = struct.unpack_from("<10I", d, 8)

    def texto(o, i, n):
        if i < 0 or i >= n:
            return ""
        a, t = struct.unpack_from("<II", d, o + 8 * i)
        return d[a:a + t].decode("latin-1")
    out = []
    for e in range(ne):
        _r, pt, k, gs = struct.unpack_from("<iIIi", d, oe + 16 * e)
        for i in range(pt, pt + k):
            f, _t, j, c, a = struct.unpack_from("<Iiiii", d, ot + 32 * i)
            prox, est = d[ot + 32 * i + 20:ot + 32 * i + 28], struct.unpack_from("<I", d, ot + 32 * i + 28)[0]
            out.append((e, texto(ogs, gs, ngs), texto(ogt, c, ngt) if f & 2 else "", texto(oa, a, na) if f & 4 else "", j if f & 16 and j > 0 else 0, "" if f & 8 else res(prox), est))
    return out


def recrutaveis(l):
    """{conversa: (pessoa, papel)} papel entra | espera | equipe, do pdialog.2da, do interdia.2da e das fichas"""
    out = {}
    for x in l.ler("pdialog", "2da").decode("latin-1").lower().splitlines()[3:]:
        x = x.split()
        if not x or x[0] in FORA:
            continue
        for i, d in enumerate(x[1:]):
            if d not in ("***", "none", "multig"):
                out.setdefault(d, (x[0], ("espera", "equipe", "sonho")[i % 4 if i % 4 < 3 else 2]))
    gente = {q for q, _p in out.values()}
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if d[:8] == b"CRE V1.0" and (q := res(d[0x280:0x2A0])) in gente and (n := res(d[0x2CC:0x2D4])):
            out.setdefault(n, (q, "entra"))
    return out, gente


def pessoa(nome, gente):
    n = nome.lower().replace(" ", "")
    n = IGUAIS.get(n, n)
    return n if n in gente else None


def alcanca(ts, inicio, passos=60):
    """os estados desta conversa a partir de um"""
    seg = collections.defaultdict(set)
    for e, _g, _c, _a, _j, p, k in ts:
        if p == "=":
            seg[e].add(k)
    visto, fila = {inicio}, [inicio]
    while fila and len(visto) < passos:
        for k in seg[fila.pop()] - visto:
            visto.add(k)
            fila.append(k)
    return visto


def levantar(l):
    """{(pessoa, missao): {laco, conversas, vaga, lugares}}"""
    dlg, gente = recrutaveis(l)
    _linhas, _sem, m = missoes.levantar(l)
    de = {e: q for q, es in m.items() for e in es}
    onde, rot, ator = missoes.lugares(l)
    fala = collections.defaultdict(set)
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if d[:8] == b"CRE V1.0":
            fala[res(d[0x2CC:0x2D4])].add(c)
    areas = {n: {a for c in fala.get(n, ()) for a in onde.get(c, ())} | {a for a, _c in ator.get(n, ())} for n in l.nomes("dlg")}
    fatos = collections.defaultdict(lambda: {"laco": set(), "onde": set(), "vaga": set(), "areas": set()})

    def anota(q, missao, laco, n, e, texto=""):
        f = fatos[q, missao]
        f["laco"].add(laco)
        f["onde"].add(f"{n}:{e}")
        f["vaga"] |= {re.sub(r"\s", "", x) for x in VAGA.findall(texto)}
        f["areas"] |= areas.get(n, set())
    entrou = set()
    grava = collections.defaultdict(list)  # entrada do diario -> [quem precisa estar la para ela ser gravada por aqui]

    def dela(t):
        return {de[x] for x in [t[4], *(int(y) for y in re.findall(r"(?:AddJournalEntry|SetQuestDone)\(\s*(\d+)", t[3], re.I))] if x in de}
    com_entrada = {q for q, p in dlg.values() if p == "entra"}  # M'Khiin, Corwin e Glint entram pela mesma conversa em que esperam
    for n in l.nomes("dlg"):
        b = l.ler(n, "dlg")
        dono, papel = dlg.get(n, (None, ""))
        ts = [(e, gs, c, a, j, n if False else ("=" if p == n else p), k) for e, gs, c, a, j, p, k in transicoes(b)]
        for e, gs, c, a, j, _p, _k in ts:
            es = {de[x] for x in [j, *(int(y) for y in re.findall(r"(?:AddJournalEntry|SetQuestDone)\(\s*(\d+)", a, re.I))] if x in de}
            tudo = " ".join((gs, c, a))
            for x in ENTRA.finditer(a):
                q = pessoa(x[1], gente) if x[1] else dono
                if q and (papel != "espera" or q not in com_entrada):
                    ms = set(es)
                    perto = {v for v in range(max((t[0] for t in ts), default=0) + 1) if e in alcanca(ts, v)} if not es else set()
                    ms |= {de[t[4]] for t in ts if t[4] in de and t[0] in perto}
                    for mi in ms or {0}:
                        anota(q, mi, "entra", n, e, tudo)
                    entrou.add(q)
            for x in [j, *(int(y) for y in re.findall(r"(?:AddJournalEntry|SetQuestDone)\(\s*(\d+)", a, re.I))]:
                if x in de:
                    grava[x].append({pessoa(y, gente) for y in re.findall(r'"([^"]+)"', gs + c)} | {dono} - {None})
                    for q in grava[x][-1] - {None}:
                        fatos[q, de[x]].setdefault("entradas", set()).add(x)
            citados = {q for x in re.findall(r'"([^"]+)"', tudo) if (q := pessoa(x, gente))}
            for mi in es:
                if dono and papel == "equipe":
                    anota(dono, mi, "pede", n, e, tudo)
                    if SAI.search(a):
                        anota(dono, mi, "sai", n, e)
                elif dono:
                    anota(dono, mi, "entra" if papel == "entra" else "pede", n, e, tudo)
                for q in citados - {dono}:
                    age = re.search(r'ActionOverride\("' + "|".join(re.escape(x) for x in re.findall(r'"([^"]+)"', a) if pessoa(x, gente) == q) + r'"', a, re.I) if any(pessoa(x, gente) == q for x in re.findall(r'"([^"]+)"', a)) else None
                    sem_ela = any(t2[0] == e and mi in dela(t2) and q not in {pessoa(x, gente) for x in re.findall(r'"([^"]+)"', t2[2] + t2[3])} for t2 in ts)
                    nega = all(re.search(r"!\s*\w+\(\s*$", tudo[:x.start()]) for x in re.finditer(r'"([^"]+)"', tudo) if pessoa(x[1], gente) == q)
                    anota(q, mi, "leva" if age or not (sem_ela or nega) else "comenta", n, e, tudo)
    for n in l.nomes("bcs"):
        t = l.ler(n, "bcs").decode("latin-1")
        for b in re.split(r"(?m)^CR\r?$", t):
            es = {de[j] for j in missoes.entradas_bcs(b) if j in de}
            if es:
                for q in {q for x in re.findall(r'"([^"]+)"', b) if (q := pessoa(x, gente))}:
                    for mi in es:
                        anota(q, mi, "leva", n + ".bcs", 0)
                        fatos[q, mi]["areas"] |= rot.get(n, set())
            for j in missoes.entradas_bcs(b):
                if j in de:
                    grava[j].append({pessoa(y, gente) for y in re.findall(r'"([^"]+)"', b)})
    for (q, mi), f in fatos.items():
        es = f.pop("entradas", set())
        if mi and f["laco"] <= {"pede", "leva", "comenta", "sai"} and es and all(any(q not in x for x in grava[e]) for e in es):
            f["laco"] = {"comenta"}  # tudo o que ela grava tambem se grava sem ela
    for (q, mi), f in list(fatos.items()):
        if mi == 0 and any(k[0] == q and k[1] and "entra" in v["laco"] and v["onde"] & f["onde"] for k, v in fatos.items()):
            del fatos[q, mi]
    return fatos, gente, entrou


def jogos(f):
    out = {next((j for p, j in CAMPANHA if a.startswith(p)), "?") for a in f["areas"]}
    return sorted(out) or ["equipe"]


DECISOES = ("convidar", "acompanha", "nao")


def so_comenta(f):
    return set(f["laco"]) <= {"comenta", "leva"} and "comenta" in f["laco"]


def julgar(fatos, motivos):
    """([chave sem decisao], [decisao que sobrou], [decisao mal escrita])"""
    pede = {f"{q}|{m}" for (q, m), f in fatos.items() if not so_comenta(f)}
    return sorted(pede - set(motivos)), sorted(set(motivos) - pede), sorted(k for k, v in motivos.items() if v.get("decisao") not in DECISOES or len(v.get("motivo", "")) < 15)


def relatorio(l, fatos, motivos):
    quantos = collections.Counter(v["decisao"] for v in motivos.values())
    out = ["# Missões da saga em que um recrutável acompanha, é resgatado, espera ou vai embora (P227)", "",
           "Gerado por `missoes_com_recrutavel.py`; não editar à mão. Decisões em `missoes-convidado-motivos.json`.", "",
           f"**{len(motivos)} linhas com decisão:** {quantos['convidar']} para convidar, {quantos['acompanha']} em que ela já está no grupo e a missão tem de andar com ela convidada, {quantos['nao']} em que não faz sentido. "
           f"Outras {sum(so_comenta(f) for f in fatos.values())} são só palpite de quem está no grupo.", "",
           "`Vaga` é a condição que o jogo já escreve (`NumInParty...`); em branco, ele chama `JoinParty` sem conferir a vaga. `Área` é onde a ficha da pessoa ou de quem conversa aparece no jogo, não só o ponto do encontro.",
           "Icewind Dale I e II não têm recrutável próprio: lá os da saga acompanham o grupo e só dão palpite, salvo as linhas abaixo.", ""]
    for d, titulo in zip(DECISOES, ("Convidar quando a equipe estiver cheia", "Já está no grupo: a missão tem de andar com ela convidada", "Não faz sentido convidar")):
        out += [f"## {titulo}", "", "| Quem | Missão | Jogo | Área | Conversa e estado | Vaga | Motivo |", "|---|---|---|---|---|---|---|"]
        for (q, m), f in sorted(fatos.items()):
            v = motivos.get(f"{q}|{m}")
            if v and v["decisao"] == d:
                areas, onde = sorted(f["areas"]), sorted(f["onde"])
                out.append(f"| {q} | {' '.join(l.txt(m).split()) if m else 'recrutamento'} ({m}) | {', '.join(jogos(f))} | {', '.join(areas[:4]) or 'com o grupo'}{' e mais ' + str(len(areas) - 4) if len(areas) > 4 else ''} | {', '.join(onde[:4])}{' e mais ' + str(len(onde) - 4) if len(onde) > 4 else ''} | {' '.join(sorted(f['vaga']))} | {v['motivo']} |")
        out.append("")
    out += ["## Só dá palpite (decidido por regra)", "", "A missão anda sem a pessoa: outra resposta grava a mesma entrada, ou só o texto muda.", "", "| Quem | Missões |", "|---|---|"]
    for q in sorted({q for q, _m in fatos}):
        ms = [f"{' '.join(l.txt(m).split())} ({m})" for (p, m), f in sorted(fatos.items()) if p == q and so_comenta(f)]
        if ms:
            out.append(f"| {q} | {'; '.join(ms)} |")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    o = ap.parse_args(argv)
    l = Leitor(o.jogo)
    fatos, gente, entrou = levantar(l)
    motivos = json.loads(MOTIVOS.read_text(encoding="utf-8"))
    falta, sobra, ruim = julgar(fatos, motivos)
    print(f"{len(fatos)} pares de pessoa e missao, {len(gente)} recrutaveis; {sum(so_comenta(f) for f in fatos.values())} so comentam; decisoes: {dict(collections.Counter(v['decisao'] for v in motivos.values()))}")
    for titulo, xs in (("SEM DECISAO", falta), ("SOBROU", sobra), ("MAL ESCRITA", ruim), ("SEM ENTRADA ACHADA", sorted(gente - entrou))):
        for x in xs:
            print(f"  {titulo}: {x}")
    if o.md:
        o.md.write_text(relatorio(l, fatos, motivos), encoding="utf-8")
    if o.json:
        o.json.write_text(json.dumps([{"pessoa": q, "missao": m, "nome": l.txt(m) if m else "", "jogo": jogos(f), **{k: sorted(v) for k, v in f.items()}} for (q, m), f in sorted(fatos.items())], ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return int(bool(falta or sobra or ruim or gente - entrou))


if __name__ == "__main__":
    sys.exit(main())
