#!/usr/bin/env python3
"""fala_que_nao_abre.py - P82: o roteiro de um companheiro manda falar e nenhuma fala dele abre: ele para, vira para alguem e nada acontece, para sempre. So le o jogo, ~15 s.

O relato publico e do Dorn (Beamdog 976296, sete jogadores): o roteiro pedia so a Kryll morta; a fala pedia tambem a marca KRYLLDEAD. Aqui a mesma pergunta vale para todos os companheiros:
em cada bloco que comeca conversa e nao muda nada do que ele mesmo pergunta (senao nao repete), procura valores das variaveis que o bloco aceita e nenhuma fala que fala do assunto aceita.
So entram variavel, morto, area e item, que duram. O que passa sozinho (combate, distancia, descanso) conta como cumprido, e o que esta num OR() tambem: erra para o lado de calar.
Uso: python3 ferramentas/fala_que_nao_abre.py JOGO      uma linha por bloco, com os valores que prendem. Saida 0 = nenhum sem motivo; 1 = ha. Motivo lido a mao: docs/fala-que-nao-abre-motivos.json
"""
import itertools
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import respostas_gemeas as g  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402
from quem_recebe_conversa import FALA  # noqa: E402

MOTIVOS = Path(__file__).resolve().parent.parent / "docs/fala-que-nao-abre-motivos.json"
TR = re.compile(r'TR\n(\d+) (-?\d+) (-?\d+) (-?\d+) (-?\d+) ?(?:\[[^\]]*\] )?"([^"]*)" "([^"]*)" (.*?)TR\n', re.S)
TEXTO = re.compile(r'(!?)\s*(\w+)\s*\(((?:"[^"]*"|[^()"]|\([^()]*\))*)\)')
CONTA = {"global": "=", "globalgt": ">", "globallt": "<"}
TETO = 20000  # combinacoes por bloco


def ids(l, nome):
    out = {}
    for x in l.ler(nome, "ids").decode("latin-1").splitlines():
        if m := re.match(r"\s*(0x[0-9a-f]+|\d+)\s+(\w+)", x, re.I):
            out.setdefault(int(m[1], 0), m[2].lower())
    return out


def literal(nega, nome, s, n):
    """(variavel, conta, valor, vale) de um gatilho que dura; None para o resto"""
    if nome in CONTA and len(s) > 1:
        return ("v " + s[0].lower() + " " + s[1].lower(), CONTA[nome], n, not nega)
    if nome in ("dead", "partyhasitem", "areacheck"):
        return ("area", "=", s[0].lower(), not nega) if nome == "areacheck" else (nome + " " + s[0].lower(), ">", 0, not nega)
    return None


NORTE = "v party_in_icewind_dale global"  # a guarda do IWD1_EET nas falas; no roteiro ela e !AreaType(IWDAREA): a mesma pergunta, feita de outro jeito


def sem_or(tr):
    """([gatilho fora de OR], [os n gatilhos de cada OR(n)])"""
    out, ous, pula = [], [], 0
    for t in tr:
        if pula:
            pula -= 1
            ous[-1].append(t)
        elif t[1] == "or":
            pula = t[3]
            ous.append([])
        else:
            out.append(t)
    return out, ous


def da_fala(cond):
    tr = []
    for nega, nome, args in TEXTO.findall(cond):
        s = re.findall(r'"([^"]*)"', args)
        n = re.findall(r"(?:^|,)\s*(-?\d+)\s*(?=,|$)", re.sub(r'"[^"]*"', "", args))
        tr.append((nega == "!", nome.lower(), s, int(n[-1]) if n else 0))
    fora = {x[0] for t in tr if t[2] and (x := literal(*t))}
    return [x for t in sem_or(tr)[0] if t[2] and (x := literal(*t)) and x[0] != NORTE], fora


def do_roteiro(texto, trig):
    tr = []
    for i, n, nega, _, _, a, b, ob in TR.findall(texto):
        nome = trig.get(int(i), "")
        if nome == "dead" and not a:
            a = (re.findall(r'"([^"]*)"', ob) or [""])[0]
        s = [a[6:], a[:6]] if nome in CONTA else [a] if a else []
        tr.append((nega == "1", nome, s, int(n)))
    so, ous = sem_or(tr)
    ous = [[literal(*t) if t[2] else None for t in o] for o in ous]
    return [x for t in so if t[2] and (x := literal(*t))], [o for o in ous if all(o)]  # OR com algo que passa sozinho: pode ser por ele


def aceita(lits, v):
    return all(({"=": v[k] == n, ">": k != "area" and v[k] > n, "<": k != "area" and v[k] < n}[c]) == vale for k, c, n, vale in lits)


def prende(bloco, falas, ous=()):
    """{variavel: valor} que o bloco aceita e nenhuma das falas do assunto aceita; None se sempre ha fala; 'sem par' se nenhuma fala toca no assunto"""
    assunto = {k for k, *_ in itertools.chain(bloco, *ous) if k != "area"}
    falas = [f for f, cita in falas if cita & assunto]
    if not falas:
        return "sem par"
    valores = {}
    for k, c, n, _ in itertools.chain(bloco, *ous, *falas):
        valores.setdefault(k, set()).update({n, "outra"} if k == "area" else {0, 1} if c == ">" and k[:2] != "v " else {n - 1, n, n + 1} - {-1})
    for k in valores:  # so o que o bloco aceita, variavel por variavel: a conta fica pequena
        so = [x for x in bloco if x[0] == k]
        valores[k] = sorted((x for x in valores[k] if aceita(so, {k: x})), key=str)
    nomes = sorted(valores, key=lambda k: (k not in assunto, k))
    for combo in itertools.islice(itertools.product(*(valores[k] for k in nomes)), TETO):
        v = dict(zip(nomes, combo))
        if all(any(aceita([x], v) for x in o) for o in ous) and not any(aceita(f, v) for f in falas):
            culpa = min(falas, key=lambda f: sum(not aceita([x], v) for x in f))
            return {k: v[k] for k in dict.fromkeys(x[0] for x in culpa if not aceita([x], v))}
    return None


def blocos(d):
    for b in re.findall(r"CR\nCO\n(.*?)CR\n", d, re.S):
        cond, _, resto = b.partition("CO\nRS\n")
        yield cond, re.findall(r'AC\n(\d+)(OB\n.*?)AC\n', resto, re.S), resto


def companheiros(l):
    """({roteiro: {conversa de quem esta na equipe}}, {roteiro: {conversa de quem esta fora}}), pela PDIALOG e pelas fichas de mesmo nome interno"""
    fala, sai, fora = {}, {}, {}
    for x in l.ler("pdialog", "2da").decode("latin-1").splitlines()[3:]:
        c = x.lower().split()
        if len(c) > 2:
            fala.setdefault(c[0], set()).update(y for y in c[2::3] if y not in ("none", "multig", "***"))
            sai.setdefault(c[0], set()).update(y for y in c[1::3] if y not in ("none", "multig", "***"))
    quem = {}
    for n in l.nomes("cre"):
        b = l.ler(n, "cre")
        if b[:8] == b"CRE V1.0" and (dv := b[0x280:0x2A0].split(b"\0")[0].decode("latin-1").lower()) in fala:
            for o in range(0x248, 0x270, 8):
                if (r := res(b[o:o + 8]).lower()) not in ("", "none"):
                    quem.setdefault(r, set()).update(fala[dv])
                    fora.setdefault(r, set()).update(sai[dv] | ({res(b[0x2CC:0x2D4]).lower()} - {"", "none"}))
    return {r: f for r, f in quem.items() if len(f) < 4}, fora  # roteiro de todo mundo nao diz de quem e a fala


def levantar(l):
    trig, lidas, achados, vistos = ids(l, "trigger"), {}, [], 0
    equipe, fora = companheiros(l)
    dentro = next(i for i, n in trig.items() if n == "inparty")
    for r, da_equipe in sorted(equipe.items()):
        d = l.ler(r, "bcs").decode("latin-1").replace("\r\n", "\n")
        for i, (cond, acoes, resto) in enumerate(blocos(d)):
            fala = [(a, c) for a, c in acoes if int(a) in FALA and not re.match(r'OB\n[^"]*"[^"]+"', c)]
            bloco, ous = do_roteiro(cond, trig)
            if not fala or not (bloco or ous):
                continue
            if any(f'"{k.split()[2]}{k.split()[1]}"' in resto.lower() for k, *_ in itertools.chain(bloco, *ous) if k[:2] == "v "):
                continue  # mexe no que pergunta: nao repete
            # InParty(Myself): so a conversa de dentro; !InParty(Myself): so a de fora; sem dizer: qualquer uma das duas serve
            diz = re.search(rf'TR\n{dentro} \d+ ([01]) .*?OB\n[^"]*\b1 0 0 0 0 ""OB', cond)
            dlgs = da_equipe if diz and diz[1] == "0" else fora[r] if diz else da_equipe | fora[r]
            outra = [s for _, c in fala if (s := re.search(r'"([^"]*)" "[^"]*" ?$', c)[1])]
            for dlg in outra or dlgs:
                if dlg.lower() not in lidas:
                    lidas[dlg.lower()] = [da_fala(c) for _, c, _ in g.conversa(l.ler(dlg, "dlg")) if c.strip()]
            vistos += 1
            ruim = [prende(bloco, lidas[x.lower()], ous) for x in outra or dlgs]
            if all(ruim):
                achados.append((r, i, "/".join(sorted(outra or dlgs)), next((x for x in ruim if isinstance(x, dict)), "sem par"), list(itertools.chain(bloco, *ous))))
    return achados, vistos


def main(argv=None):
    argv = argv or sys.argv[1:]
    if len(argv) != 1:
        print(__doc__)
        return 2
    achados, vistos = levantar(Leitor(Path(argv[0])))
    lido = json.loads(MOTIVOS.read_text(encoding="utf-8")) if MOTIVOS.exists() else {}
    novos = 0
    for r, i, d, v, bloco in achados:
        chave = f"{r} " + " ".join(sorted({f"{k.split(' ', 1)[-1]}{c}{n}" for k, c, n, _ in bloco}))
        novos += chave not in lido
        print(f"{'lido ' if chave in lido else 'VER  '} {chave} | bloco {i} -> {d}: prende com {v}{' | ' + lido[chave] if chave in lido else ''}")
    print(f"{vistos} blocos que mandam falar, {len(achados)} podem nao abrir fala nenhuma, {novos} sem motivo escrito")
    return 1 if novos else 0


if __name__ == "__main__":
    sys.exit(main())
