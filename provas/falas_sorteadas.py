#!/usr/bin/env python3
"""falas_sorteadas.py - quem sorteia a fala, o que so sai por sorte e quem repete o que outra pessoa ja contou (P306 e P307; so le; parise-linux, 30/12/2026)

SORTEIO = as aberturas de uma conversa com RandomNum do mesmo tamanho e o mesmo resto de condicao ("RandomNum(10,1)" a "(10,10)" com o mesmo Global). De cada abertura se
segue a conversa inteira (outras conversas inclusive) e se anota o registro do diario, a loja, o item, a variavel e a briga que so acontecem por ela.
Classes, da mais grave para a mais leve:
  registro   alguma abertura poe no diario o que outra do mesmo sorteio nao poe: e preciso insistir ate a sorte dar
  servico    alguma abre loja, da item, muda variavel, faz andar a historia ou briga: nao pode sumir nem repetir a toa
  repete     so conversa: a mesma frase volta antes de as outras sairem
  condicao   uma fala so neste resto, mas a conversa tem outras do mesmo sorteio, cada uma com a condicao dela (quase sempre um companheiro que se mete)
  companheiro  conversa de quem entra e sai da equipe: a pergunta tem de voltar sempre que ele e chamado
  unica      sorteio de uma fala so, ou todas com o mesmo texto: nao ha o que girar
UMA VEZ = a propria conversa muda a variavel que a condicao dela exige: essa fala ja nao se repete, e sorteio feito so delas nao entra na conta do P306.
RESPOSTA = o sorteio esta na resposta, no meio da conversa: conta a parte, com o registro que so sai por sorte.
FINAL = ha abertura sem sorteio que vale na mesma hora (o resto da condicao dela cabe no do sorteio): e onde a frase final pode entrar sem mexer em nada.
Uso: python3 falas_sorteadas.py JOGO [--json ARQ] [--classe registro] [--conversa NOME] [--grupos]      ~10 s; o texto do jogo so sai na tela e no --json (fora do git)
Saida 0 = leu tudo; 1 = ha sorteio que esconde registro ou repete (o que o P306 quer em zero); 2 = nao e uma pasta do jogo
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path.insert(0, str(EET))

SORTE = re.compile(r"!?randomnum(?:lt|gt)?\(\d+,\d+\)")
DIARIO = re.compile(r"(?:AddJournalEntry|SetQuestDone)\s*\(\s*(\d+)", re.I)
SERVICO = re.compile(r"\b(StartStore|GiveItem\w*|CreateItem\w*|GiveGold\w*|GivePartyGold\w*|TakeParty\w+|DestroyItem|Enemy|Attack\w*|StartCutScene\w*|JoinParty|LeaveParty|AddexperienceParty\w*|AddXP\w*|EscapeArea\w*"
                     r"|DestroySelf|CreateCreature\w*|ReputationInc|SetGlobal\w*|IncrementGlobal\w*|RevealArea\w*|OpenDoor|Unlock|ActionOverride|StaticSequence|ForceSpell\w*|ReallyForceSpell\w*|SpawnPtActivate|MoveTo\w*|ChangeEnemyAlly|TriggerActivation"
                     r"|Kill|RestParty\w*|ClearAllActions|FadeToColor|LeaveArea\w*|AddSpecialAbility|SetInterrupt)\s*\(", re.I)
MUDA = re.compile(r"\b(?:SetGlobal\w*|IncrementGlobal\w*)\s*\(\s*\"([^\"]+)", re.I)
ORDEM = ("registro", "servico", "repete", "condicao", "companheiro", "unica")
VALEM = ORDEM[:3]  # o que o P306 quer em zero


def partes(condicao):
    """(o sorteio, o resto) de uma condicao, sem espaco nem maiuscula; o resto e a lista das outras linhas, na ordem"""
    linhas = [re.sub(r"//.*", "", x).replace(" ", "").replace("\t", "").lower() for x in (condicao or "").splitlines()]
    sorte, resto = [], []
    for x in filter(None, linhas):
        achou = SORTE.findall(x)
        sorte += achou
        x = SORTE.sub("", x)
        if x:
            resto.append(x)
    return sorte, tuple(resto)


def tamanho(sorte):
    return tuple(sorted({int(re.search(r"\((\d+)", s).group(1)) for s in sorte}))


def alcance(conversas, nome, estado):
    """tudo o que a partir de uma fala pode acontecer: (registros do diario, servicos, variaveis que mudam)"""
    visto, fila, diz, faz, muda = {(nome, estado)}, [(nome, estado)], set(), set(), set()
    while fila:
        n, i = fila.pop()
        estados, respostas = conversas[n][:2]
        primeira, quantas, _ = estados[i]
        for _f, j, _c, acao, vai, s in respostas[primeira:primeira + quantas]:
            if j:
                diz.add(j)
            diz |= {int(x) for x in DIARIO.findall(acao)}
            faz |= {x.lower() for x in SERVICO.findall(acao)}
            muda |= {x.lower() for x in MUDA.findall(acao)}
            if vai in conversas and s < len(conversas[vai][0]) and (vai, s) not in visto:
                visto.add((vai, s))
                fila.append((vai, s))
    return diz, faz, muda


def igual(texto):
    """o texto sem o som, sem o espaco e sem a maiuscula: a mesma frase escrita em dois numeros e a mesma frase"""
    return " ".join(re.sub(r"\[[^\]]*\]", " ", texto).lower().split())


def classificar(falas, textos, diario):
    """a classe de um sorteio; falas = [(estado, registros, servicos, variaveis)], diario = {numero: texto igual}"""
    if len({textos[f[0]] for f in falas}) < 2:
        return "unica"
    if all({"joinparty", "leaveparty"} & f[2] for f in falas):
        return "companheiro"
    vistos = [frozenset(diario[j] for j in f[1]) for f in falas]
    if len(set(vistos)) > 1:
        return "registro"
    return "servico" if any(f[2] for f in falas) else "repete"


def sorteios(conversas, txt):
    """[{conversa, tamanho, resto, falas, classe, final, sobra}] das conversas {nome: (estados, respostas, textos)}"""
    out = []
    for nome, (estados, _r, numeros) in sorted(conversas.items()):
        grupos, soltas = collections.OrderedDict(), []
        for i, (_p, _q, c) in enumerate(estados):
            if not c:
                continue
            sorte, resto = partes(c)
            if sorte:
                grupos.setdefault((tamanho(sorte), resto), []).append((i, sorte))
            else:
                soltas.append(set(resto))
        for (tam, resto), quais in grupos.items():
            falas = [(i, *alcance(conversas, nome, i)) for i, _ in quais]
            textos = {i: igual(txt(numeros[i])) for i, _ in quais}
            diario = {j: igual(txt(j)) for f in falas for j in f[1]}
            saem = {int(re.search(r",(\d+)", s).group(1)) for _, ss in quais for s in ss if s.startswith("randomnum(")}
            exige = {x for r in resto for x in re.findall(r'^!?(?:global|globallt|globalgt)\("([^"]+)"', r)}
            irmas = sum(k[0] == tam for k in grupos)
            classe = classificar(falas, textos, diario)
            out.append({"conversa": nome, "tamanho": list(tam), "resto": list(resto), "classe": "condicao" if classe == "unica" and len(falas) == 1 and irmas > 1 else classe, "final": any(s <= set(resto) for s in soltas),
                        "sobra": sorted(set(range(1, tam[0] + 1)) - saem) if len(tam) == 1 and all(len(s) == 1 and s[0].startswith("randomnum(") for _, s in quais) else [],
                        "falas": [{"estado": i, "texto": txt(numeros[i]), "diario": sorted(d), "faz": sorted(f), "uma_vez": bool(exige & m)} for i, d, f, m in falas]})
    return out


def so_por_sorte(todos, conversas, txt, pessoas):
    """({registro: conversas com gente que o dao por sorteio que esconde}, os que nenhuma outra conversa com gente da)"""
    sorte, da = collections.defaultdict(set), collections.defaultdict(set)
    for s in todos:
        if s["classe"] == "registro" and pessoas.get(s["conversa"]):
            for x in s["falas"]:
                for j in x["diario"]:
                    sorte[igual(txt(j))].add(s["conversa"])
    for n, (_e, respostas, _n) in conversas.items():
        if pessoas.get(n):
            for _f, j, _c, acao, *_ in respostas:
                for k in ([j] if j else []) + [int(x) for x in DIARIO.findall(acao)]:
                    da[igual(txt(k))].add(n)
    return dict(sorte), sorted(k for k in sorte if len(da[k]) == 1)


def mudos(todos):
    """{conversa: [(tamanho, resto, numeros)]}: numero do sorteio em que NENHUMA abertura vale (nem de outro sorteio com menos exigencia, nem sem sorteio): a pessoa fica calada"""
    da = collections.defaultdict(list)
    for s in todos:
        da[s["conversa"]].append(s)
    out = collections.defaultdict(list)
    for s in todos:
        if s["classe"] in VALEM and s["sobra"] and not s["final"]:
            resto = set(s["resto"])
            cobre = set()
            for o in da[s["conversa"]]:
                if o is not s and o["tamanho"] == s["tamanho"] and set(o["resto"]) <= resto:
                    cobre |= set(range(1, s["tamanho"][0] + 1)) - set(o["sobra"])
            falta = [k for k in s["sobra"] if k not in cobre]
            if falta:
                out[s["conversa"]].append((s["tamanho"][0], s["resto"], falta))
    return dict(out)


def conta_no_p306(s):
    return s["classe"] in VALEM and not all(f["uma_vez"] for f in s["falas"])


def nas_respostas(conversas, txt):
    """[{conversa, estado, ramos, escondido}]: estado cujas respostas sao sorteadas; escondido = registro que uma resposta da e outra nao"""
    out = []
    for nome, (estados, respostas, _n) in sorted(conversas.items()):
        for i, (p, q, _c) in enumerate(estados):
            ramos = []
            for _f, j, c, acao, vai, s in respostas[p:p + q]:
                if not partes(c)[0]:
                    continue
                d = ({j} if j else set()) | {int(x) for x in DIARIO.findall(acao)}
                if vai in conversas and s < len(conversas[vai][0]):
                    d |= alcance(conversas, vai, s)[0]
                ramos.append({igual(txt(x)) for x in d})
            if ramos:
                out.append({"conversa": nome, "estado": i, "ramos": len(ramos), "escondido": sorted(set.union(*ramos) - set.intersection(*ramos))})
    return out


def grupos_iguais(conversas, txt, pessoas):
    """P307: ({registro: conversas que o dao}, conversas SEM novidade: tudo o que elas poem no diario outra conversa de gente da mesma campanha tambem poe)
    So entra conversa com pelo menos um registro; a comparacao e pelo texto do registro, porque a saga repete a mesma linha em numeros diferentes"""
    da = {}
    for nome, (estados, respostas, _n) in conversas.items():
        diz = {j for _f, j, *_ in respostas if j} | {int(x) for r in respostas for x in DIARIO.findall(r[3])}
        if diz and pessoas.get(nome):
            da[nome] = {igual(txt(j)) for j in diz} - {""}
    quem = collections.defaultdict(set)
    for nome, d in da.items():
        for t in d:
            quem[t].add(nome)
    sem = {n: sorted(set.union(*(quem[t] for t in d)) - {n}) for n, d in da.items() if d and all(len(quem[t]) > 1 for t in d)}
    return {t: sorted(q) for t, q in quem.items() if len(q) > 1}, sem


def sem_nada_novo(alvo):
    """P307 pelas falas: {conversa: conversas que juntas ja dizem TODAS as falas sorteadas dela}, so entre conversas do P306; a frase curta (ate 3 palavras) nao prova nada e nao conta"""
    diz = collections.defaultdict(set)
    for s in alvo:
        diz[s["conversa"]] |= {igual(f["texto"]) for f in s["falas"]}
    quem = collections.defaultdict(set)
    for n, d in diz.items():
        for x in d:
            quem[x].add(n)
    out = {}
    for n, d in diz.items():
        longas = {x for x in d if len(x.split()) > 3}
        if longas and all(len(quem[x]) > 1 for x in longas):
            out[n] = sorted(set.union(*(quem[x] for x in longas)) - {n})
    return out


def ler_jogo(pasta):
    import missoes as m
    import missoes_exclusivas as mx
    import struct
    l = m.Leitor(pasta)
    conversas = {}
    for n in l.nomes("dlg"):
        d = l.ler(n, "dlg")
        es, rs = mx.ler_dlg(d)
        if es:
            o = struct.unpack_from("<I", d, 12)[0]
            conversas[n] = (es, rs, [struct.unpack_from("<i", d, o + 16 * i)[0] for i in range(len(es))])
    onde, _rot, ator = m.lugares(l)
    pessoas = collections.defaultdict(lambda: {"criaturas": set(), "areas": set()})
    for c in l.nomes("cre"):
        d = l.ler(c, "cre")
        if d[:8] == b"CRE V1.0":
            x = m.res(d[0x2CC:0x2D4])
            if x in conversas:
                pessoas[x]["criaturas"].add(c)
                pessoas[x]["areas"] |= set(onde.get(c, ()))
    for x, pares in ator.items():
        for a, c in pares:
            if x in conversas:
                pessoas[x]["criaturas"].add(c)
                pessoas[x]["areas"].add(a)
    return conversas, l.txt, {k: {a: sorted(b) for a, b in v.items()} for k, v in pessoas.items()}, m.jogo_da_area


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--classe", choices=ORDEM)
    ap.add_argument("--conversa")
    ap.add_argument("--grupos", action="store_true")
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file():
        print("nao e uma pasta do jogo")
        return 2
    conversas, txt, pessoas, campanha = ler_jogo(a.jogo.resolve())
    todos = sorteios(conversas, txt)
    respostas = nas_respostas(conversas, txt)
    iguais, sem = grupos_iguais(conversas, txt, pessoas)
    for s in todos:
        p = pessoas.get(s["conversa"], {"criaturas": [], "areas": []})
        s["criaturas"], s["areas"] = p["criaturas"], p["areas"]
        s["jogos"] = sorted({campanha(x) or "?" for x in p["areas"]})
    alvo = [s for s in todos if conta_no_p306(s)]
    ecos = sem_nada_novo([s for s in alvo if s["criaturas"]])
    if a.json:
        a.json.write_text(json.dumps({"sorteios": todos, "respostas": respostas, "registros_repetidos": iguais, "sem_novidade": sem, "falas_alheias": ecos}, ensure_ascii=False, indent=1), encoding="utf-8")
    conta = collections.Counter(s["classe"] for s in todos)
    nas = {c: len({s["conversa"] for s in todos if s["classe"] == c}) for c in ORDEM}
    print(f"{len(conversas)} conversas lidas; {len({s['conversa'] for s in todos})} sorteiam a abertura, em {len(todos)} sorteios com {sum(len(s['falas']) for s in todos)} falas")
    print("; ".join(f"{c}: {conta[c]} em {nas[c]} conversas" for c in ORDEM))
    print(f"P306, o que repete ou esconde: {len(alvo)} sorteios em {len({s['conversa'] for s in alvo})} conversas, {sum(len(s['falas']) for s in alvo)} falas; ja se dizem uma vez so: {sum(s['classe'] in VALEM for s in todos) - len(alvo)}")
    print(f"sorteio nas respostas: {len(respostas)} lugares em {len({r['conversa'] for r in respostas})} conversas; {sum(bool(r['escondido']) for r in respostas)} com registro que so sai por sorte")
    print(f"sem quem fale (nenhuma criatura usa): {len({s['conversa'] for s in todos if not s['criaturas']})} conversas; com frase fora do sorteio que serve de final: {sum(s['final'] for s in todos)} sorteios")
    print("por jogo:", dict(collections.Counter(j for s in alvo for j in (s["jogos"] or ["sem lugar"]))))
    print(f"registros que mais de uma conversa da: {len(iguais)}; conversas sem nenhum registro que so elas dao: {len(sem)} de {sum(1 for n in conversas if pessoas.get(n))} com gente")
    sorte, unicos = so_por_sorte(todos, conversas, txt, pessoas)
    print(f"registros do diario que saem por sorte: {len(sorte)}; {len(unicos)} deles uma conversa so da: quem nao insiste nao os ve")
    calados = mudos(todos)
    print(f"sorteio com numero sem fala nenhuma (a pessoa nao responde): {sum(map(len, calados.values()))} em {len(calados)} conversas: {', '.join(sorted(calados)[:12])}")
    print(f"conversas sorteadas em que TODA fala tambem e de outra conversa: {len(ecos)}")
    for s in todos:
        if (a.classe == s["classe"]) or (a.conversa and a.conversa.lower() == s["conversa"]):
            print(f"\n{s['conversa']} [{s['classe']}] sorteio de {s['tamanho']}; {'; '.join(s['resto']) or 'sem outra condicao'}; {', '.join(s['criaturas'][:4])}; {', '.join(s['areas'][:4])}")
            if a.conversa:
                for f in s["falas"]:
                    print(f"  {f['estado']}: {f['texto'][:90]!r} diario {f['diario']} {' '.join(f['faz'])}")
    if a.grupos:
        for n, outras in [*sorted(sem.items()), ("-- falas alheias", []), *sorted(ecos.items())]:
            print(f"{n}: {', '.join(outras[:8])}{' ...' if len(outras) > 8 else ''}")
    return int(bool(alvo))


if __name__ == "__main__":
    sys.exit(main())
