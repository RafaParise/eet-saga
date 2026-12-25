#!/usr/bin/env python3
"""asterisco.py - P80: '* ' a esquerda do nome de todo recrutavel que veio de MOD, e de nenhum original (24/12/2026). So le.

Recrutavel = nome de roteiro nas tabelas *dialog.2da ou com JoinParty() nos dialogos. De mod = nao era recrutavel em nenhum dos jogos comprados.
Olha TODAS as fichas da pessoa, e os dois nomes de cada uma (0x08 longo e 0x0C curto).

  python3 ferramentas/asterisco.py JOGO                  confere; saida 1 = falta ou sobra asterisco
  python3 ferramentas/asterisco.py JOGO --gerar ARQ.tpa  escreve o remendo do WeiDU que poe o que falta (texto NOVO: o antigo pode ser de outra ficha)
  python3 ferramentas/asterisco.py --pacotes [--doc ARQ] previsao: quem cada mod baixado (downloads/personagens) traz, com os casos duvidosos a parte
Rodar --gerar DEPOIS do ultimo mod de personagem e da traducao: o nome escrito e o que esta na tela.
"""
import argparse
import collections
import json
import re
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lojas_itens import Leitor, ler_tlk, res  # noqa: E402
from origem_override import TIPOS, Jogo  # noqa: E402
from retratos import simples  # noqa: E402
from unicos_repetidos import textos_dlg  # noqa: E402

RAIZ = Path(__file__).resolve().parent.parent
COMPRADOS = [RAIZ / "Baldur's Gate Enhanced Edition", RAIZ / "Baldur's Gate II Enhanced Edition", RAIZ / "Icewind Dale Enhanced Edition"]
PACOTES, TEXTOS = RAIZ / "downloads/personagens", Path.home() / ".cache/eet-asterisco"
TABELAS = ("pdialog", "bgdialog", "bddialog", "25dialog")
MARCA = "* "
JOIN = re.compile(r'(?:ActionOverride\(\s*"?([^",()]+)"?\s*,\s*)?JoinParty\w*\(', re.I)
SEM_NOME = {"", "none", "***", "*"}


def roteiro(d):
    return d[0x280:0x2A0].split(b"\0")[0].decode("latin-1").strip().lower()


def da_tabela(d):
    return {x.split()[0].lower() for x in d.decode("latin-1").splitlines()[3:] if x.split()} - SEM_NOME


def familiares(ler, cres, dlgs):
    """roteiros de quem o dialogo faz acompanhar sem entrar na equipe (AddFamiliar)"""
    donos = collections.defaultdict(set)
    for d in cres.values():
        donos[res(d[0x2CC:0x2D4])].add(roteiro(d))
    return {s for n in dlgs if n in donos and re.search(r"AddFamiliar\(", textos_dlg(ler(n, "dlg")), re.I) for s in donos[n]} - SEM_NOME


def recrutaveis(ler, cres, dlgs):
    """{roteiro: motivo}. ler(nome, ext) -> bytes; cres: {arquivo: bytes}"""
    achou = {}
    for t in TABELAS:
        for s in da_tabela(ler(t, "2da")):
            achou.setdefault(s, t)
    donos = collections.defaultdict(set)
    for d in cres.values():
        donos[res(d[0x2CC:0x2D4])].add(roteiro(d))
    for n in dlgs:
        for m in JOIN.finditer(textos_dlg(ler(n, "dlg"))):
            for s in {m[1].lower()} if m[1] else donos.get(n, ()):
                if s not in SEM_NOME:
                    achou.setdefault(s, f"JoinParty em {n}.dlg")
    return achou


def fichas(ler, nomes):
    out = {}
    for c in nomes:
        d = ler(c, "cre")
        if d[:8] == b"CRE V1.0" and len(d) >= 0x2D4:
            out[c] = d
    return out


def do_comprado(pasta):
    """(recrutaveis, {ficha: roteiro}) de um jogo comprado, so pelo chitin.key (a pasta override dele pode ter mod)"""
    j = Jogo(pasta)

    def ler(n, e):
        return j.conteudo(n, TIPOS[e]) or b""
    cres = fichas(ler, [n for n, t in j.recursos if t == TIPOS["cre"]])
    return set(recrutaveis(ler, cres, [n for n, t in j.recursos if t == TIPOS["dlg"]])), {c: roteiro(d) for c, d in cres.items()}


def conferir(l, originais, conhecidas={}):
    """(de mod, faltas, sobras, duvidas). faltas: [(ficha, roteiro, longo, curto)]; sobras: [(ficha, roteiro, nome)]
    conhecidas: {ficha: roteiros} dos jogos comprados. O mod do Solaufein poe o roteiro dele na ficha do original (udsola01): ela fica como esta"""
    cres = fichas(l.ler, l.nomes("cre"))
    todos = recrutaveis(l.ler, cres, l.nomes("dlg"))
    acompanha = familiares(l.ler, cres, l.nomes("dlg")) - set(todos) - set().union(*conhecidas.values())
    de_mod = {s: m for s, m in todos.items() if s not in originais}
    faltas, sobras, duvidas, nomes = [], [], [], collections.defaultdict(set)
    gente = {}
    for c, d in cres.items():
        gente[c] = (roteiro(d), *(l.txt(x) for x in struct.unpack_from("<ii", d, 8)))
        if gente[c][0] in de_mod:
            nomes[simples(gente[c][1].removeprefix("*").strip())].add(gente[c][0])
    nomes.pop("", None)
    so_original = {s: all(c in conhecidas for c, g in gente.items() if g[0] == s) for s in de_mod}
    com_ficha = {g[0] for g in gente.values()}
    for c, (s, longo, curto) in sorted(gente.items()):
        marcado = [x.startswith("*") for x in (longo, curto) if x]
        if s in de_mod and c in conhecidas:
            if so_original[s]:
                duvidas.append(f"{c}.cre ({s}): o mod recruta a propria ficha do jogo original, sem ficha nova: {longo or curto}")
            elif any(marcado):
                sobras.append((c, s, longo or curto))
            else:
                duvidas.append(f"{c}.cre ({s}): ficha do jogo original de quem o mod torna recrutavel; fica sem asterisco: {longo or curto}")
        elif s in de_mod:
            if not marcado:
                duvidas.append(f"{c}.cre ({s}): recrutavel de mod sem nome nenhum")
            elif not all(marcado):
                faltas.append((c, s, longo, curto))
        elif s in todos and any(marcado):
            sobras.append((c, s, longo or curto))
        elif s in acompanha:
            if not all(marcado):
                duvidas.append(f"{c}.cre ({s}): nao entra na equipe, mas acompanha como familiar: {longo or curto}")
        elif s not in todos and simples(longo.removeprefix("*").strip()) in nomes:
            if not all(marcado):
                duvidas.append(f"{c}.cre ({s or 'sem roteiro'}): mesmo nome de um recrutavel de mod, mas nao entra na equipe: {longo}")
    duvidas += [f"{s}: esta em {m}, sem ficha .cre com esse roteiro" for s, m in sorted(de_mod.items()) if s not in com_ficha]
    return de_mod, faltas, sobras, duvidas


def remendo(faltas):
    out = ["// GERADO por ferramentas/asterisco.py --gerar: mudar la, nao aqui. '* ' no nome de quem veio de mod (P80)."]
    for c, s, longo, curto in faltas:
        out.append(f"COPY_EXISTING ~{c}.cre~ ~override~ // {s}")
        for campo, nome in (("0x8", longo), ("0xC", curto)):
            if nome and not nome.startswith("*"):
                if "~~~~~" in nome:
                    raise ValueError(f"{c}: nome que o WeiDU nao aceita: {nome}")
                aspas = "~" if "~" not in nome else "~~~~~"
                out.append(f"  SAY {campo} {aspas}{MARCA}{nome}{aspas}")
        out.append("BUT_ONLY")
    return "\n".join(out) + "\n"


# ---------- previsao pelos pacotes baixados ----------
APPEND = re.compile(r'APPEND(?:_OUTER)?\s+[~"%]*(?:\w+dialog|\w*file\w*)(?:%?\.2da)?[~"%]*\s*([~"])([^~"]*)[~"]', re.I)
FALA = r'(@-?\d+|#\d+|~[^~]*~|"[^"]*")'
COPIA = re.compile(r'\b(?:COPY|COPY_EXISTING|COPY_EXISTING_REGEXP|CREATE)\b(?:\s+(?:GLOB|CRE))?((?:\s*[~"][^~"]*[~"])+)(.*?)(?=\b(?:COPY\w*|CREATE|BEGIN\s+[@~"])\b|\Z)', re.I | re.S)
TEXTO_TRA = re.compile(r'@(-?\d+)\s*=\s*(~~~~~.*?~~~~~|~[^~]*~|"[^"]*"|%[^%]*%)', re.S)


def sem_comentario(t):
    t = re.sub(r"/\*.*?\*/", " ", t, flags=re.S)
    return re.sub(r"(?m)(^|\s)//[^\n]*", r"\1", t)


def lido(p):
    b = p.read_bytes()
    try:
        return b.decode("utf-8")
    except UnicodeDecodeError:
        return b.decode("cp1252", "replace")


def nome_de_gente(v):
    """fala ou nome de item no lugar do nome = numero lido no .tra errado"""
    return 0 < len(v) <= 40 and v[0] != "<" and not re.search(r"[.!?,]|immunity|installed", v, re.I)


def do_pacote(pasta, strref=lambda n: ""):
    """{roteiro: {"nomes": set, "fichas": set}} de quem o mod registra como companheiro, e as acoes de acompanhar que os dialogos dele usam"""
    arqs = [p for p in pasta.rglob("*") if p.is_file()]
    por = collections.defaultdict(list)
    for p in arqs:
        por[p.suffix.lower()].append(p)
    ingles = [p for p in por[".tra"] if re.search(r"english|american|en_us", str(p.relative_to(pasta)), re.I)] or por[".tra"]
    tra = collections.defaultdict(dict)  # numero -> {arquivo: texto}
    for p in ingles:
        for n, t in TEXTO_TRA.findall(sem_comentario(lido(p))):
            tra[int(n)].setdefault(p.stem.lower(), t.strip("~\"%").strip())
    dono = {}
    for p in por[".cre"]:
        d = p.read_bytes()
        if d[:8] == b"CRE V1.0" and len(d) >= 0x2A0:
            dono[p.stem.lower()] = roteiro(d)
    gente = collections.defaultdict(lambda: {"nomes": collections.Counter(), "fichas": set()})
    codigo = {p: sem_comentario(lido(p)) for e in (".tp2", ".tpa", ".tph", ".tpp") for p in por[e]}
    declara = [m.lower() for t in codigo.values() for b in re.findall(r'\bLANGUAGE\s+((?:[~"][^~"]*[~"]\s*){3,})', t) for m in re.findall(r"([^/\\~\"]+)\.tra", b)]

    def texto(v, antes, arq):
        """@7 -> o texto em ingles, no .tra que o WITH_TRA de antes, o LANGUAGE ou o nome do arquivo dizem; varios possiveis = vazio"""
        if v[0] == "#":
            return strref(int(v[1:]))
        if v[0] != "@":
            return v
        op = tra.get(int(v[1:]), {})
        perto = re.findall(r"([^/\\~\"]+)\.tra", antes[-4000:].lower())[::-1]
        for n in [*perto, *declara, arq.removeprefix("setup-"), "setup", arq]:
            if n in op and nome_de_gente(op[n]):
                return op[n]
        return next(iter(op.values())) if len(set(op.values())) == 1 else ""
    for t in codigo.values():
        for a in APPEND.finditer(t):  # uma linha por pessoa
            for linha in a[2].splitlines():
                c = linha.split()
                if len(c) >= 3 and "%" not in c[0] and c[0].lower() not in SEM_NOME:
                    gente[c[0].lower()]
    for p, t in codigo.items():
        for m in COPIA.finditer(t):
            alvos = {re.split(r"[/\\]", x)[-1].lower()[:-4] for x in re.findall(r'[~"]([^~"]*)[~"]', m[1]) if x.lower().endswith(".cre")}
            if not alvos:
                continue
            escrito = re.search(r'WRITE_ASCIIE?\s+(?:DEATHVAR|SCRIPT\w*|0x280)\s+[~"]([^~"]+)[~"]', m[2], re.I)
            quem = {escrito[1].strip().lower()} if escrito else {dono[a] for a in alvos if a in dono}
            for campo in re.finditer(r'\b(?:SAY|SAY_EVALUATED)\s+(?:NAME[12]|0x0*8|0x0*c)\s+' + FALA, m[2], re.I):
                v = texto(campo[1], t[:m.start()], p.stem.lower()).strip("~\"").strip()
                for s in quem & set(gente):
                    if nome_de_gente(v):
                        gente[s]["nomes"][v] += 1
    for a, s in dono.items():
        if s in gente:
            gente[s]["fichas"].add(a)
    falas = "\n".join(lido(p) for e in (".d", ".baf") for p in por[e])
    return dict(gente), {a for a in ("JoinParty", "AddFamiliar") if re.search(r"\b" + a + r"\(", falas, re.I)}


def abrir(pacote, destino):
    """so os textos e as fichas, numa pasta nova; nada do mod e executado"""
    if not destino.exists():
        lista = subprocess.run(["bsdtar", "-tf", str(pacote)], capture_output=True, timeout=300).stdout.decode("utf-8", "replace").lower()
        padroes = []
        for e in ("tp2", "tpa", "tph", "tpp", "d", "tra", "cre", "baf"):
            if f".{e}\n" in lista + "\n":
                padroes += ["--include", f"*.{e}", "--include", f"*.{e.upper()}"]
        meio = destino.with_name(destino.name + ".meio")
        meio.mkdir(parents=True, exist_ok=True)
        subprocess.run(["bsdtar", "--no-same-owner", "--no-same-permissions", "-xf", str(pacote), "-C", str(meio)] + padroes, capture_output=True, timeout=600)
        meio.rename(destino)
    return destino


def nomes_originais(pastas, tlks):
    """{nome simples: exemplo de ficha} de toda pessoa dos jogos comprados, no texto em ingles (o dos mods)"""
    out = {}
    for p, tlk in zip(pastas, tlks):
        j = Jogo(p)
        for n, t in j.recursos:
            if t == TIPOS["cre"]:
                d = j.conteudo(n, t) or b""
                if d[:8] == b"CRE V1.0":
                    for x in struct.unpack_from("<ii", d, 8):
                        if 0 <= x < len(tlk) and tlk[x].strip():
                            out.setdefault(simples(tlk[x].strip()), f"{p.name}: {n}.cre")
    return out


def prever(indice, originais, nomes, textos=TEXTOS, tlks=((), ())):
    """[(mod, roteiro, nome, situacao, motivo)]; situacao: marcar | duvida"""
    out = []
    for mod, v in sorted(indice.items(), key=lambda x: x[0].lower()):
        if "arquivo" not in v:
            out.append((mod, "", "", "duvida", "o pacote não foi baixado: " + v["erro"][0].split(": ")[-1]))
            continue
        tlk = tlks["BG2" in mod.rpartition("[")[2]]  # os numeros #1234 do instalador sao do jogo a que o mod se destina
        gente, entra = do_pacote(abrir(PACOTES / v["arquivo"], textos / Path(v["arquivo"]).stem), lambda n: tlk[n] if n < len(tlk) else "")
        if not gente:
            out.append((mod, "", "", "duvida", "entra na equipe por JoinParty sem se registrar no pdialog.2da: conferir depois de instalar" if "JoinParty" in entra else
                        "ninguém entra na equipe: a pessoa acompanha como familiar (AddFamiliar)" if entra else "não traz ninguém que acompanhe a equipe: nada a marcar"))
        for s, g in sorted(gente.items()):
            nome = " / ".join(n for n, _ in g["nomes"].most_common(3))
            # sem nome lido, valem o roteiro e a primeira palavra do titulo do mod
            tentar = list(g["nomes"]) or [s, re.sub(r"NPC.*", "", mod).split()[0].strip(",'")]
            igual = next((nomes[simples(n)] for n in tentar if simples(n) in nomes), None)
            if s in originais:
                out.append((mod, s, nome, "duvida", "o jogo original já tem este recrutável, com o mesmo nome de roteiro: a conferência o trata como original"))
            elif igual:
                out.append((mod, s, nome, "duvida", f"o nome já é de alguém do jogo original ({igual}): o mod recruta ou repete essa pessoa; a ficha nova é marcada, a original não"))
            else:
                out.append((mod, s, nome, "marcar", "" if nome else "nome só conhecido depois de instalar"))
    return out


def documento(linhas, resumo):
    marcar, duvida = [x for x in linhas if x[3] == "marcar"], [x for x in linhas if x[3] == "duvida"]
    out = ["# Asterisco no nome de quem veio de mod (P80)", "", "Gerado por `ferramentas/asterisco.py --pacotes --doc`. Não editar à mão.", "", *resumo, "",
           f"## Casos duvidosos ({len(duvida)})", "", "| Mod | Roteiro | Nome (inglês) | Por quê |", "|---|---|---|---|"]
    out += [f"| {m} | {s} | {n} | {r} |" for m, s, n, _, r in duvida]
    out += ["", f"## Recebem o asterisco quando instalados ({len(marcar)})", "", "| Mod | Roteiro | Nome (inglês) | Observação |", "|---|---|---|---|"]
    out += [f"| {m} | {s} | {n} | {r} |" for m, s, n, _, r in marcar]
    return "\n".join(x.replace("\n", " ") for x in out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path, nargs="?")
    ap.add_argument("--gerar", type=Path)
    ap.add_argument("--pacotes", action="store_true")
    ap.add_argument("--doc", type=Path)
    ap.add_argument("--comprados", type=Path, nargs="+", default=COMPRADOS)
    a = ap.parse_args(argv)
    if not a.jogo and not a.pacotes:
        ap.error("diga o JOGO ou --pacotes")
    lidos = [do_comprado(p) for p in a.comprados]
    originais, conhecidas = set().union(*(x[0] for x in lidos)), collections.defaultdict(set)
    for _, x in lidos:
        for c, s in x.items():
            conhecidas[c].add(s)
    if len(originais) < 40 and a.comprados == COMPRADOS:
        print(f"so {len(originais)} recrutaveis nos jogos comprados: leitura errada, parei")
        return 2
    resumo, ruim = [], 0
    if a.jogo:
        de_mod, faltas, sobras, duvidas = conferir(Leitor(a.jogo), originais, conhecidas)
        ruim = bool(faltas or sobras)
        resumo = [f"{a.jogo.name}: {len(de_mod)} recrutáveis de mod, {len(faltas)} fichas deles sem asterisco, {len(sobras)} fichas originais com asterisco, {len(duvidas)} dúvidas."]
        print(resumo[0])
        for c, s, longo, curto in faltas:
            print(f"  FALTA {c}.cre ({s}): {longo or curto}")
        for c, s, nome in sobras:
            print(f"  SOBRA {c}.cre ({s}): {nome}")
        for x in duvidas:
            print("  DUVIDA", x)
        if a.gerar:
            a.gerar.write_text(remendo(faltas), encoding="utf-8")
            print("escrito:", a.gerar, "|", len(faltas), "fichas")
    if a.pacotes:
        tlks = [ler_tlk(p / "lang/en_US/dialog.tlk") for p in a.comprados]
        linhas = prever(json.loads((PACOTES / "INDICE.json").read_text()), originais, nomes_originais(a.comprados, tlks), tlks=tlks)
        n = collections.Counter(x[3] for x in linhas)
        print(f"mods baixados: {n['marcar']} recrutaveis a marcar ({sum(x[3] == 'marcar' and not x[2] for x in linhas)} sem nome lido), {n['duvida']} casos duvidosos")
        if a.doc:
            a.doc.write_text(documento(linhas, resumo), encoding="utf-8")
            print("escrito:", a.doc)
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main())
