#!/usr/bin/env python3
"""missao_no_lugar.py - P151 da EET: de cada recrutável, onde ele está e como termina o encontro quando a equipe NÃO o leva.

Só lê. Uso: python3 missao_no_lugar.py JOGO PASTA_DESCOMPILADA [--json ARQ] [--md ARQ]
PASTA_DESCOMPILADA: .d e .baf do WeiDU, em qualquer subpasta (diálogo faltando é erro, nunca "não tem saída").
Fins: some (EscapeArea ou DestroySelf: perdido), muda (vai a outra área), inimigo, fica (a conversa acaba e ele continua no lugar).
Saída 0 = todos lidos e toda saída em que alguém some (BG1 e BG2) tem veredito; 1 = falta diálogo ou veredito; 2 = uso errado."""
import argparse
import collections
import json
import os
import re
import struct
import sys
from pathlib import Path

FERRAMENTAS = Path(os.environ.get("EET_FERRAMENTAS") or Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas")
sys.path.insert(0, str(FERRAMENTAS))
from saidas_da_equipe import DO, ESTADO, TRANS  # noqa: E402

FORA = re.compile(r"^(TT.*|IDIOT01|BDCAELAR|NONE)$")
VAR = re.compile(r'(?:SetGlobal|IncrementGlobal|SetGlobalTimer)\("([^"]+)","(GLOBAL|MYAREA|[A-Z]{2}\d{4})"', re.I)

# Dragonspear (BD*) e o Trono de Bhaal (*25A) não têm caminho até a estalagem: fora da tabela, aparecem só no JSON.
SEM_ESTALAGEM = re.compile(r"^BD|25A$")
# diálogo: (estados, destino, a missão, quando ela acaba, observação). Destinos:
#   espera  = trocar EscapeArea() pela ação do componente 620 (KickedOut=1, diálogo de volta, EscapeAreaMove ao lugar que a pessoa já tem)
#   continua = ela JÁ mora na estalagem: a mesma ação sem o EscapeAreaMove, senão some de lá
#   fica    = não mexer, com o motivo
VEREDITO = {
    "DYNAHE": [("4 23", "espera", "Cativa dos gnolls (BG5100)", "Solta e recusada: DynaheirGone=1 na mesma resposta", "No 4 com o Minsc na área, a mesma resposta manda o Minsc embora: ele também vai, com o par dele. O 28 já é do 620")],
    "XAN": [("3 4 6", "espera", "Prisioneiro do Mulahey, nas minas de Nashkel (BG5405)", "A própria conversa: ele pega a Lâmina da Lua (SW1H13) e sai. Não há variável", "Manter o TakePartyItem e o MoveToPoint antes")],
    "YESLIC": [("2", "espera", "Preso nas minas de Cloakwood (BG1804)", "A própria conversa; não há variável", "A outra saída dele já é EscapeAreaMove do jogo original")],
    "VICONI_": [("2 7 8", "espera", "Fugindo do Punho Flamejante (BG2400)", "7 e 8: depois da luta. 2: o jogador não quis ajudar, e ela foge; não há variável", "")],
    "SHARTE": [("6 7", "espera", "O duelo com um homem da equipe (BG3500)", "Duelo resolvido (BeatSharteel no roteiro BG3500) e recusada; sem duelo ela fica no lugar, e assim deve ser", "")],
    "GARRIC": [("3 6 7 12", "espera", "A trupe da Silke (BG3300)", "6, 7 e 12: SilkeFightOver=1. 3: o serviço foi recusado, e no original ele já some aí", "")],
    "ALORA": [("2 5 8", "espera", "O furto no Salão das Maravilhas (BG0130), à noite", "A própria conversa; não há variável", ""),
              ("11", "fica", "", "", "Ameaçada de morte, chama a guarda: é a escolha hostil, que o Rafael mandou deixar como no original (22/12)")],
    "NEERA_": [("15", "espera", "Os Magos Vermelhos em Beregost (BG3300)", "Depois da emboscada, recusada; não há variável", "")],
    "SKIE": [("2 4", "fica", "A mansão dos Escudo-Prateado (BG0102)", "SkieGone=1", "Grita pela guarda da casa: hostil, igual ao Skie 13 que já ficou de fora. Se o Rafael quiser, a ação do 620 serve")],
    "AJANTI": [("3 8", "continua", "Nenhuma: já mora no Braço Amigo (componente 400)", "", "Hoje, recusar na estalagem o faz sumir")],
    "MINSC": [("9", "continua", "Mora no Braço Amigo (400) e manda à fortaleza dos gnolls", "DynaheirGone=1", "Hoje some da estalagem. MinscByeBye=1 também o manda embora, pelo BALDUR")],
    "EDWIN_": [("5 6 7 12 23 29 30", "continua", "Mora no Braço Amigo (400) e pede a morte da Dynaheir", "DynaheirGone=1 ou Dynaheir morta", "Hoje some da estalagem em sete falas")],
    "CORAN": [("17", "continua", "As serpes de Cloakwood; mora no Braço Amigo desde o componente 1000", "CoranReward=1", "Manter a fala: ela conta da recompensa")],
    "ELDOTH": [("9", "continua", "O resgate da Skie; mora no Braço Amigo desde o componente 1000", "SkieGone=1 ou Skie na equipe", "Ver também o roteiro BG1600 abaixo")],
    "AERIE": [("6", "fica", "O circo (AR0607), ainda como ogra", "Dead(\"Kalah\")", "Com o Kalah vivo a missão dela não acabou, e AerieTransform=2 abre outra conversa (gatilho de peso 6). DECIDIR: ver em jogo se ela volta a aparecer")],
    "HAERDA": [("222", "espera", "A prisão planar e a trupe da Raelis", "A própria conversa, depois de solto", "")],
    "EDWIN": [("73", "espera", "Os serviços da Guilda (AR0304)", "EdwinJob no fim da sequência, e recusado", "")],
    "JAHEIRA": [("28 29 31 37", "espera", "A cela da masmorra do Irenicus (AR0602)", "JaheiraReleased=1", "JaheiraHunt=1 não é lida por NENHUM roteiro ou diálogo: no original ela só some")],
    "JAN": [("20", "espera", "A prisão por venda sem licença (AR1000)", "A própria conversa, depois de solto (JanFree)", "")],
    "MAZZY": [("52", "espera", "O Templo do Senhor das Sombras (AR1401)", "ShadowLordDead ou a soltura (MazzyFreed)", "")],
    "WILSON": [("16", "espera", "A arena de OH4100", "A própria conversa", "É um urso. Se for estranho no salão, a alternativa é ficar em OH4100")],
    "NEERA": [("15", "fica", "Os magos selvagens (OH6000)", "", "Não some: a fala revela OH6000 no mapa, e ela reaparece lá")],
    "NALIA": [("31 34 35 36 39 61", "fica", "O Castelo de'Arnise tomado pelos trolls", "NaliaMove=3", "A resposta marca SPRITE_IS_DEADNalia=1: ela volta sozinha e morre. É o enredo da escolha má")],
    "HEXXAT": [("142 162", "fica", "A tumba do Dragomir", "", "DECIDIR: é vampira presa à capa, e o diálogo de volta dela não tem o ramo KickedOut=1: ficaria muda")],
}
# quem não some, mas fica parado no lugar para sempre depois que a missão acaba: precisa de roteiro de área, não de fala
PARADOS = [
    ("Branwen", "BG4900", "Desfeita a pedra (o pergaminho) e recusada", 'NumTimesTalkedToGT(0) !InParty("Branwen")', "No próprio roteiro dela, quando a equipe sai da área"),
    ("Xzar e Montaron", "BG2700", "A ida a Nashkel. SOMEM: o roteiro BG2700 os apaga quando o capítulo passa de 2", 'GlobalGT("Chapter","GLOBAL",2) !InParty("Xzar") !BeenInParty("Xzar")',
     "Trocar o DestroySelf() dos dois blocos do BG2700 pela ação do 620; o do Montaron termina em Continue(). A condição é a do próprio jogo"),
    ("Kagain", "BG3353", "A caravana do filho de Entar", "nenhuma: a loja é dele", "Deixar na loja: não some nem fica em perigo. O 620 já cobre quando ele sai da equipe"),
    ("Rasaad", "BG4800", "A apresentação em Nashkel", 'Global("RASAAD_PLOT","GLOBAL",1)', "Continua lá para ser chamado: mover é opcional. Se mover, RASAAD_SPAWN_STOP=1 antes: o BG4800 o apaga e cria de novo mais forte conforme a XP, e haveria dois"),
]


def nome(b):
    return b.split(b"\0")[0].decode("latin-1").strip().upper()


def fim(acoes):
    """Como termina para QUEM fala: a ação dada a outra pessoa não conta."""
    a = re.sub(r"ActionOverride\((?!Myself)[^,]+,(?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)", "", acoes, flags=re.I)
    if re.search(r"\bEnemy\(\)", a, re.I):
        return "inimigo"
    if re.search(r"EscapeAreaMove\(|EscapeAreaObjectMove\(|MoveBetweenAreas|MoveGlobal\w*\((?:Myself|\"[^\"]*\"),?", a, re.I):
        return "muda"
    if re.search(r"EscapeArea\w*\(|DestroySelf\(\)", a, re.I):
        return "some"
    return "fica"


def fins(texto):
    """[(estado, condição, fim, ações)] das respostas que encerram a conversa e não põem a pessoa na equipe."""
    r, ms = [], list(ESTADO.finditer(texto))
    for i, m in enumerate(ms):
        corpo = texto[m.end():ms[i + 1].start() if i + 1 < len(ms) else len(texto)]
        for t in TRANS.finditer(corpo):
            if not re.search(r"\bEXIT\b", t[3]):
                continue
            acoes = " ".join(" ".join(DO.findall(t[3])).split())
            if re.search(r"(?<!Override\()\bJoinParty(?:Override)?\(\)", re.sub(r"ActionOverride\([^,]+,JoinParty\(\)\)", "", acoes)):
                continue
            r.append((m[2], " ".join((t[1] or t[2] or "").split()), fim(acoes), acoes))
    return r


def alcancaveis(texto):
    """Estados que a conversa alcança. Gatilho False() só se alcança por GOTO de outro estado alcançado."""
    ms = list(ESTADO.finditer(texto))
    vai, abre = {}, []
    for i, m in enumerate(ms):
        corpo = texto[m.end():ms[i + 1].start() if i + 1 < len(ms) else len(texto)]
        vai[m[2]] = re.findall(r"\b(?:GOTO|\+)\s+(\w+)\s*$", corpo, re.M) + re.findall(r"\bGOTO (\w+)", corpo)
        if m[1].strip() and not re.search(r"\bFalse\(\)", m[1], re.I):
            abre.append(m[2])
    visto, fila = set(), abre
    while fila:
        x = fila.pop()
        if x in visto or x not in vai:
            continue
        visto.add(x)
        fila = fila + vai[x]
    return visto


def ler_jogo(jogo):
    """{pessoa: {diálogo: [fichas]}} e {ficha: [áreas onde já está]}."""
    from lojas_itens import Leitor
    leitor = Leitor(jogo)
    quem = {x.split()[0].upper() for x in leitor.ler("pdialog", "2da").decode("latin-1").splitlines()[3:] if x.split()}
    quem = {q for q in quem if not FORA.match(q)}
    dono, pessoas = {}, collections.defaultdict(lambda: collections.defaultdict(list))
    for c in leitor.nomes("cre"):
        d = leitor.ler(c, "cre")
        if d[:8] == b"CRE V1.0" and nome(d[0x280:0x2A0]) in quem:
            dlg = nome(d[0x2CC:0x2D4])
            pessoas[nome(d[0x280:0x2A0])][dlg].append(c.upper())
            dono[c.upper()] = nome(d[0x280:0x2A0])
    onde = collections.defaultdict(set)
    for a in leitor.nomes("are"):
        d = leitor.ler(a, "are")
        o, n = struct.unpack_from("<IH", d, 0x54)
        for k in range(n):
            c = nome(d[o + 0x110 * k + 0x80:o + 0x110 * k + 0x88])
            if c in dono:
                onde[c].add(a.upper())
    g = leitor.ler("baldur", "gam")
    o, n = struct.unpack_from("<II", g, 0x30)
    for k in range(n):
        b = g[o + 0x160 * k:o + 0x160 * (k + 1)]
        onde[nome(b[0x0C:0x14])].add(nome(b[0x18:0x20]) + " (baldur.gam)")
    return pessoas, onde


def por_outros(textos, pessoas):
    """[(arquivo, pessoa, ação)]: roteiro ou diálogo que manda OUTRA pessoa embora."""
    r = set()
    for ext, ts in textos.items():
        for n, t in ts.items():
            for quem, acao in re.findall(r'ActionOverride\("([^"]+)",\s*((?:EscapeArea\w*|DestroySelf)\([^)]*\))', t, re.I):
                if quem.upper() in pessoas and "MOVE" not in acao.upper():
                    r.add((n + ("" if ext == ".baf" else ".dlg"), quem.upper(), acao))
    return sorted(r)


def sem_veredito(linhas):
    """Saídas em que a pessoa some e a tabela não diz o que fazer."""
    r = []
    for x in linhas:
        if SEM_ESTALAGEM.search(x["dialogo"]):
            continue
        ditos = {e for v in VEREDITO.get(x["dialogo"], ()) for e in v[0].split()}
        r += [f"{x['dialogo']} {e}" for e in sorted({s["estado"] for s in x["saidas"] if s["fim"] == "some"} - ditos)]
    return r


def montar(jogo, pasta):
    textos = {".d": {}, ".baf": {}}
    for p in Path(pasta).rglob("*"):
        if p.suffix.lower() in textos:
            textos[p.suffix.lower()][p.stem.upper()] = p.read_text(errors="replace")
    pessoas, onde = ler_jogo(jogo)
    nasce, muda = collections.defaultdict(set), collections.defaultdict(set)
    for n, t in list(textos[".baf"].items()) + list(textos[".d"].items()):
        for c in re.findall(r'CreateCreature\w*\("([^"]+)"', t, re.I):
            nasce[c.upper()].add(n)
        for v, _ in set(VAR.findall(t)):
            muda[v.upper()].add(n)
    linhas, faltam = [], []
    for q in sorted(pessoas):
        for dlg, fichas in sorted(pessoas[q].items()):
            if not dlg or dlg == "NONE" or dlg.endswith(("P", "P_", "J")) and dlg not in ("BDCORWIP",):
                continue
            t = textos[".d"].get(dlg)
            if t is None:
                faltam.append(f"{q}: {dlg}.dlg")
                continue
            if "JoinParty()" not in t:
                continue
            vivos = alcancaveis(t)
            saidas = [dict(estado=e, se=c, fim=f, acoes=a) for e, c, f, a in fins(t) if e in vivos]
            lidas = sorted({v.upper() for v in re.findall(r'Global(?:GT|LT|TimerExpired)?\("([^"]+)","GLOBAL"', t, re.I)} - {"CHAPTER"})
            linhas.append(dict(pessoa=q, dialogo=dlg, fichas=fichas, area=sorted({a for c in fichas for a in onde.get(c, ())}),
                               nasce_em=sorted({s for c in fichas for s in nasce.get(c, ())}), saidas=saidas,
                               variaveis={v: sorted(muda.get(v, ()))[:12] for v in lidas}))
    return linhas, faltam, por_outros(textos, set(pessoas))


def documento(linhas, outros):
    por = {x["dialogo"]: x for x in linhas}
    r = ["# Quem tem missão no lugar, e o que acontece depois (P151)", "",
         "Gerado por `missao_no_lugar.py` a partir dos diálogos e roteiros do jogo. Não editar à mão. NADA visto em jogo.", "",
         "O lugar de cada um na estalagem já existe na `TABELA` do `gerar_espera.py` (menos Jan e Wilson). O que falta é a conversa INICIAL: o 620 só trocou as de quem já esteve na equipe.",
         "`SetLeavePartyDialogueFile()` em quem nunca entrou na equipe: [Provável] que funcione, porque a tabela é pelo nome da pessoa. Provar com UMA (Xan) antes de aplicar em todas.", ""]
    for destino, titulo in (("espera", "Passa a esperar na estalagem"), ("continua", "Já mora na estalagem e some ao ser recusado"), ("fica", "Não mexer")):
        r += [f"## {titulo}", "", "| Diálogo | Estados | Onde | Missão | Acaba quando | Observação |", "|---|---|---|---|---|---|"]
        for d, vs in VEREDITO.items():
            for est, dest, missao, acaba, obs in vs:
                if dest == destino:
                    onde = ", ".join(por[d]["area"] or por[d]["nasce_em"]) if d in por else "?"
                    r.append(f"| {d} | {', '.join(est.split())} | {onde} | {missao} | {acaba} | {obs} |")
        r.append("")
    r += ["## Parado no lugar, ou apagado por roteiro", "", "| Quem | Onde | A missão | Condição para mover | Como |", "|---|---|---|---|---|"]
    r += [f"| {a} | {b} | {c} | `{d}` | {e} |" for a, b, c, d, e in PARADOS]
    r += ["", "## Mandados embora por outro roteiro ou diálogo", "", "| Arquivo | Quem | Ação |", "|---|---|---|"] + [f"| {a} | {b} | `{c}` |" for a, b, c in outros]
    return "\n".join(r) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--md", type=Path)
    a = ap.parse_args(argv)
    if not (a.jogo / "chitin.key").is_file() or not a.pasta.is_dir():
        ap.error("faltou o jogo (com chitin.key) ou a pasta descompilada")
    linhas, faltam, outros = montar(a.jogo, a.pasta)
    for x in linhas:
        c = collections.Counter(s["fim"] for s in x["saidas"])
        print(f"{x['pessoa']:10} {x['dialogo']:9} some {c['some']:2} muda {c['muda']:2} inimigo {c['inimigo']:2} fica {c['fica']:2} | {', '.join(x['area'])[:60] or '-'} | nasce por {', '.join(x['nasce_em'])[:70] or '-'}")
    print(f"{len(linhas)} diálogos de {len({x['pessoa'] for x in linhas})} pessoas; faltam {len(faltam)}: {faltam[:6]}")
    if a.json:
        a.json.write_text(json.dumps({"dialogos": linhas, "veredito": VEREDITO, "parados": PARADOS, "por_outros": outros}, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.md:
        a.md.write_text(documento(linhas, outros), encoding="utf-8")
    novos = sem_veredito(linhas)
    print(f"sem veredito: {len(novos)} {novos[:8]}")
    return int(bool(faltam or novos))


if __name__ == "__main__":
    sys.exit(main())
