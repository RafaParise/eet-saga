#!/usr/bin/env python3
"""atos_morais.py - P333 e P182: que atos do jogador ja mexem na reputacao ou no alinhamento, com que peso, e quais deviam mexer e passam em branco (so le; 29/12/2026)

O que o motor faz sozinho (lido no executavel, CGameSprite::ApplyTriggers): so a MORTE pesa, e so de cinco classes (INNOCENT, FLAMING_FIST, CANDLEKEEP_WATCHER, AMNISH_SOLDIER, TOWN_GUARD), pela
reputati.2da, ou o peso escrito na propria ficha (byte 0x7f). As colunas STEAL, INJURE_INNOCENT, MONEY_BEGGAR e KILL_EVIL existem na tabela e o executavel nunca as le: roubar hoje nao pesa nada.
O resto vem das conversas e dos roteiros: ReputationInc, ReputationSet, ChangeAlignment e as contas Good e Law do Icewind Dale 2, que ninguem le.
O que devia pesar se acha por regra com precedente (campo "fonte" de cada REGRA): o proprio jogo, ou o mod Virtue v19 (SimDing0, https://www.pocketplane.net/virtue/).
Uso: python3 texto_do_jogo.py JOGO PASTA (25 s) e depois  python3 atos_morais.py JOGO PASTA [--json SAIDA] [--md docs/ATOS-MORAIS.md] [--ver REGRA N]        ~40 s; saida 0 = lido; 2 = nao deu
"""
import argparse
import collections
import json
import random
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import portas_do_mau as portas  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from matriz_mods import jogo_da_area  # noqa: E402

CLASSES = {155: "KILL_INNOCENT", 156: "KILL_FIST", 211: "KILL_WATCHER", 212: "KILL_AMNISH", 213: "KILL_GUARD"}
NAO_LIDAS = ("STEAL", "INJURE_INNOCENT", "MONEY_BEGGAR", "KILL_EVIL")
TESTE = {"bddebug", "bdcheat", "cheat", "botsmith"}
HUMANOIDE, NEUTRO, INIMIGO = 1, 128, 200  # GENERAL.IDS HUMANOID; EA.IDS NEUTRAL e EVILCUTOFF
RE_PESA = re.compile(r'(ReputationInc|ReputationSet)\((-?\d+)(?: 0 0 0 0"" "")?\)|(ChangeAlignment)\(([^)]*)\)|IncrementGlobalOnceEx\("[^"]*","GLOBAL(Good|Law)",(-?\d+)\)', re.I)
NEGA = r"n[ãa]o (?:quero|preciso|precisa|aceito|aceitarei|posso aceitar|h[áa] necessidade|[ée] necess[áa]ri[oa]|desejo|busco|procuro)"
PAGA = r"(?:ouro|recompensa|pagamento|pagar|dinheiro|moedas?)"
REGRAS = {  # nome: (peso, texto da resposta, o que a resposta tem de causar ou None, fonte)
    "recusa a paga": (1, rf"{NEGA}[^.!?]{{0,40}}\b{PAGA}|(?:fique|fica|guarde|mantenha|gaste)[^.!?]{{0,25}}\b{PAGA}|sem (?:cobrar|recompensa)|de gra[çc]a", None,
                      "jogo: aewimer1 f2 (ReputationInc 1 por recusar as moedas)"),
    "exige a paga": (-1, rf"(?:quero|exijo|preciso de|queremos|vai (?:me|nos) custar|custar[áa]|que tal|me d[êe]|nos d[êe]|passe|entregue)[^.!?]{{0,30}}(?:\b{PAGA}|adiantad)|{PAGA} (?:adiantad|primeiro|antes)|mais ouro|por um pre[çc]o",
                     None, "Virtue: UHMAY01 (-1 por exigir pagamento adiantado da vila em perigo)"),
    "ameaca e ataca": (-1, r"morr|mat(?:ar|o|arei|aremos|e)\b|sangue|cad[áa]ver|pele|cabe[çc]a|l[âa]mina|espada|entranhas|sofr|destru|acabar com|prepare-se|defenda|luta|atac|vida", "luta",
                       "Virtue: GORMAD1 e DELCIA (-1 por atacar quem nao e inimigo)"),
    "manda matar": (-2, r"mat[ae]|execut|morr|sacrif|queim|enforc|elimin", "morte", "Virtue: VICONI (-2 por deixar queimar), COR e ANOMENJ (-2 por mandar matar Saerk)"),
    "rouba": (-1, r"\broub|\bfurt|\bsaque|pilh", None, "jogo: reputati.2da, coluna STEAL (-10 = 1 ponto), que o motor nao le"),
    "solta ou poupa": (1, r"(?:est[áa]|s[ãa]o|es|sois|voc[êe]s? est[ãa]o) livres?|vou (?:te |lhe |os |as )?(?:soltar|libertar|poupar)|(?:te|lhe|os) (?:liberto|solto|poupo|pouparei)|pode ir (?:embora|em paz)|v[áa] em paz|poupar(?:ei)? (?:sua|tua) vida",
                       None, "jogo: ReputationInc por libertar (escravos do Copper Coronet); Virtue: DAGENIE (+1)"),
}
CAUSA = {"luta": re.compile(r"\bEnemy\(\)|\bAttack", re.I), "morte": re.compile(r"\bKill\(|\"[^\"]*(?:Death|Dead|Kill)[^\"]*\",\"[^\"]*\",1", re.I)}


def fichas(l):
    """{nome: dados} de cada CRE V1.0"""
    out = {}
    for n in l.nomes("cre"):
        d = l.ler(n, "cre")
        if d[:8] == b"CRE V1.0":
            s = d[0x2CC:0x2D4].split(b"\0")[0].decode("latin1").lower()
            out[n.lower()] = {"nome": l.txt(struct.unpack_from("<i", d, 8)[0]), "ea": d[0x270], "geral": d[0x271], "classe": d[0x273], "alinhamento": d[0x27B], "peso": struct.unpack_from("<b", d, 0x7F)[0],
                              "conversa": "" if s == "none" else s}
    return out


def gente_das_areas(l):
    """[(area, ficha, conversa posta no ator)]"""
    out = []
    for a in l.nomes("are"):
        d = l.ler(a, "are")
        if d[:8] != b"AREAV1.0":
            continue
        o, n = struct.unpack_from("<IH", d, 0x54)
        for i in range(n):
            p = o + 0x110 * i
            out.append((a.lower(), d[p + 0x80:p + 0x88].split(b"\0")[0].decode("latin1").lower(), d[p + 0x48:p + 0x50].split(b"\0")[0].decode("latin1").lower()))
    return out


def donos(fs, gente):
    """{conversa: (jogo, fichas que falam por ela)}"""
    quem, jogo = collections.defaultdict(set), collections.defaultdict(collections.Counter)
    for n, f in fs.items():
        if f["conversa"]:
            quem[f["conversa"]].add(n)
    for a, n, c in gente:
        for x in {c, fs.get(n, {}).get("conversa", "")} - {"", "none"}:
            jogo[x][jogo_da_area(a)] += 1
            if c == x:
                quem[x].add(n)
    return {x: (jogo[x].most_common(1)[0][0] if jogo[x] else None, quem[x]) for x in set(quem) | set(jogo)}


def causa(g, r, teto=4):
    """as acoes da resposta e das falas que vem em seguida sem o jogador escolher"""
    faz, vai = r[2], r[3]
    for _ in range(teto):
        q = g.get(vai) if vai else None
        if not q or any(x[1].strip() for x in q[2]) or not q[2]:
            break
        faz += " " + " ".join(x[2] for x in q[2])
        vai = q[2][0][3]
    return faz


def ja_pesam(g, roteiros):
    """[(onde, ato, peso, condicao, texto)]"""
    out = []
    for (c, f), (cond, fala, rs) in g.items():
        if c not in TESTE:
            for i, r in enumerate(rs, 1):
                out += [(f"{c} f{f} r{i}", *q, r[1].strip(), fala) for q in pesos(r[2])]
    for onde, bloco in roteiros:
        if onde.split(".")[0].lower() not in TESTE:
            out += [(onde, *q, "", bloco[:200]) for q in pesos(bloco)]
    return out


def pesos(t):
    out = []
    for m in RE_PESA.finditer(t):
        if m[1]:
            out.append((m[1], int(m[2])))
        elif m[3]:
            out.append((m[3], m[4]))
        else:
            out.append(("conta " + m[5].capitalize(), int(m[6])))
    return out


def em_branco(g, dono, fs):
    """as respostas que casam com uma REGRA e nao pesam nada hoje: {regra: [(jogo, onde, fala, resposta, nota da consequencia)]}"""
    out = collections.defaultdict(list)
    comp = {k: re.compile(v[1], re.I) for k, v in REGRAS.items()}
    for (c, f), (_, fala, rs) in g.items():
        if c in TESTE:
            continue
        jogo, quem = dono.get(c, (None, ()))
        maus = [fs[n]["alinhamento"] & 3 == 3 or fs[n]["ea"] >= INIMIGO for n in quem if n in fs]
        for i, r in enumerate(rs, 1):
            t = r[1].strip()
            if not t:
                continue
            faz = None
            for k, (peso, _, efeito, _) in REGRAS.items():
                if not comp[k].search(t):
                    continue
                faz = causa(g, r) if faz is None else faz
                if pesos(faz) or efeito and not CAUSA[efeito].search(faz) or k == "ameaca e ataca" and maus and all(maus):
                    continue
                nota = "a conversa termina em luta, e " + ("ele é mau ou já era inimigo" if maus and all(maus) else "ele não era inimigo") if CAUSA["luta"].search(faz) else ""
                out[k].append((jogo, f"{c} f{f} r{i}", fala, t, nota))
                break
    return out


def neutros_sem_peso(fs, gente):
    """gente posta nas areas que se pode matar sem que nada pese: neutra, humanoide, nao ma, fora das cinco classes e sem peso proprio"""
    com, sem = collections.defaultdict(set), collections.defaultdict(set)
    for a, n, _ in gente:
        f = fs.get(n)
        if f and f["ea"] == NEUTRO and f["geral"] == HUMANOIDE and f["nome"]:
            (com if f["classe"] in CLASSES or f["peso"] else sem)[jogo_da_area(a), f["alinhamento"] & 3 == 3].add(n)
    return com, sem


def ler_roteiros(pasta):
    """[(arquivo, linha)] dos roteiros que mexem em peso; o texto ja sai um bloco por linha"""
    out = []
    for x in open(pasta / "bcs.txt", encoding="utf-8", errors="replace"):
        if RE_PESA.search(x):
            out.append((x.split(" ", 1)[0], x.strip()))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("texto", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--ver", nargs=2)
    a = ap.parse_args(argv)
    if not (a.texto / "dlg.txt").exists():
        print("falta o dlg.txt: rode o texto_do_jogo.py")
        return 2
    l = Leitor(a.jogo)
    fs, gente = fichas(l), gente_das_areas(l)
    g = portas.ler(open(a.texto / "dlg.txt", encoding="utf-8", errors="replace").read().splitlines())
    dono = donos(fs, gente)
    pesa, branco = ja_pesam(g, ler_roteiros(a.texto)), em_branco(g, dono, fs)
    com, sem = neutros_sem_peso(fs, gente)
    respostas = sum(bool(r[1].strip()) for x in g.values() for r in x[2])
    print(f"{respostas} respostas; {len(pesa)} atos ja pesam: {dict(collections.Counter(x[1] for x in pesa))}; fichas com peso proprio na morte: {sum(bool(f['peso']) for f in fs.values())}")
    for k, v in branco.items():
        print(f"em branco, {k} ({REGRAS[k][0]:+d}): {len(v)} respostas, {len({(x[2], x[3]) for x in v})} textos; por jogo {dict(collections.Counter(x[0] for x in v))}")
    for j in sorted({str(k[0]) for k in list(com) + list(sem)}):
        q = lambda d, m: len({n for (x, mau), s in d.items() if str(x) == j and mau == m for n in s})  # noqa: E731
        print(f"neutros em {j}: matar pesa em {q(com, False)} + {q(com, True)} maus; nao pesa em {q(sem, False)} + {q(sem, True)} maus")
    if a.ver:
        random.seed(1)
        for x in random.sample(branco[a.ver[0]], min(int(a.ver[1]), len(branco[a.ver[0]]))):
            print(f"[{x[0]}] {x[1]} | {x[2][-160:]} >> {x[3][:220]}")
    if a.json:
        a.json.write_text(json.dumps({"pesa": pesa, "branco": branco, "sem_peso": {f"{k[0]}{' mau' if k[1] else ''}": sorted(v) for k, v in sem.items()}}, ensure_ascii=False, indent=0), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
