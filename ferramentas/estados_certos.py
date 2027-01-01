#!/usr/bin/env python3
"""estados_certos.py - P391, componente 2790: o estado que um roteiro ou uma barreira pergunta tem quem o ponha, e o que alguem poe tem quem pergunte. So le o jogo.

  1. estado perdido na juncao dos jogos (venceu o arquivo do BG2 de mesmo nome) ou no SCS volta ao feitico e ao item: docs/estados-fontes.json, "volta". Vale tambem para o irmao: mesmo nome na tela e o mesmo efeito
  2. a marca "ja vi que este alvo e imune" (X_IMMUNITY_SEEN), que o SCS poe DEPOIS da barreira 324: a barreira corta o resto do feitico, o imune nunca era marcado e o inimigo repetia o feitico para sempre. Vai para antes dela
  3. o roteiro que pergunta pelo estado que so existe como ESTATISTICA (preso, teia, graxa, emaranhado, santuario: o motor guarda na STATS.IDS) pergunta pela estatistica, como os outros roteiros do jogo
  4. cada cancao poe o estado dela em quem canta, por um feitico a parte (uv + estado + duracao), como a do escaldo e a do bufao ja punham; e o bardo de Dragonspear deixa de so atacar o terceiro inimigo mais perto
  5. quem lanca petrificacao pergunta antes, na forma do SCS para as outras imunidades: OR(2) ainda nao vi que e imune, ou nao e imune
  6. a ficha que veste duas vezes o mesmo anel de regeneracao, porque o SCS deu um a quem ja tinha o seu, fica com um
  7. o feitico lancado num ponto do chao, sem projetil de area, traz a criatura: o efeito que a chama vai em quem lanca, como nos 69 do jogo; no alvo escolhido, que ali nao existe, ninguem vinha
Uso: python3 ferramentas/estados_certos.py montar JOGO PASTA      PASTA/override, PASTA/enxuga.tph e PASTA/enxuga.json
     python3 ferramentas/estados_certos.py conferir JOGO          0 = nada a por, e todo estado sem par tem motivo escrito em docs/estados-fontes.json, "fica"
Depois do 2780, antes do 1690.
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import efeitos_certos as ec  # noqa: E402
import enxuga as ex  # noqa: E402
import itens_repetidos as ir  # noqa: E402

DADOS = Path(__file__).resolve().parent.parent / "docs/estados-fontes.json"
BIBLIOTECA = Path(__file__).with_name("pericias") / "pericias.c"
ESTADO, BARREIRA, PERGUNTA = 328, (318, 324), (318, 324, 326)
# IESDP, opcode 328: no modo 0 o tipo n e o bit 18 + n da EXTSTATE.IDS, e cada bit dela e um estado da SPLSTATE.IDS
DO_BIT = {0: 12, 1: 13, 2: 14, 3: 15, 4: 48, 5: 49, 6: 50, 7: 51, 8: 52, 9: 53, 10: 54, 11: 39, 12: 35, 13: 33, 14: 40, 15: 255, 16: 37, 17: 38, 18: 41, 19: 42, 20: 43, 21: 44, 22: 34, 23: 45, 24: 46, 25: 47, 26: 116, 27: 36}
DO_MOTOR = {78: "DISEASED", 80: "DEAFENED"}  # o proprio efeito mantem o estado: medido em partida (medir_estados.py)
IGUAL_ESTADO = "0x112"
INVOCA = (67, 127, 331)
MARCA = 144  # 24 rodadas, como o SCS
VAZIO, EU = b'0 0 0 0 0 0 0 0 0 0 0 0 ""OB', b'0 0 0 0 0 0 0 1 0 0 0 0 ""OB'
ACAO = re.compile(rb'AC\n\d+OB\n[^\n]*OB\nOB\n([^\n]*OB)\nOB\n[^\n]*OB\n(-?\d+) [^"\n]*"([^"\n]*)" "[^"\n]*" ?AC')  # quem, em quem, onde, numero, texto
FAMILIA = {"sppr": 1, "spwi": 2, "spin": 3, "spcl": 4}  # SPELL.IDS: 2604 = SPWI604


def nomes(b):
    """{NOME: numero} da SPLSTATE.IDS deste jogo: os nossos mudam de numero"""
    return {x.split()[1].upper(): int(x.split()[0], 0) for x in b.l.ler("splstate", "ids").decode("latin1").splitlines()[1:] if len(x.split()) > 1}


def linhas(b):
    return [x.split() for x in b.l.ler("splprot", "2da").decode("latin1").splitlines()[3:] if x.strip()]


def linhas_do_estado(tab):
    """as linhas "tem o estado que o efeito diz": o jogo tem duas (76 e 110)"""
    return {i for i, x in enumerate(tab) if x[1:4] == [IGUAL_ESTADO, "-1", "1"]}


# --- os efeitos ----------------------------------------------------------------------------------------------------------------------------------------------
def op(e):
    return struct.unpack_from("<H", e)[0]


def numero(e):
    return struct.unpack_from("<i", e, 8)[0]


def poe(e):
    """o estado que este efeito de 48 bytes poe, ou None"""
    return numero(e) if op(e) == ESTADO and struct.unpack_from("<I", e, 44)[0] == 1 else None


def estado(molde, n, **muda):
    """o efeito 328 com alvo, tempo, duracao e salvaguarda do molde"""
    e = bytearray(molde)
    struct.pack_into("<H", e, 0, ESTADO)
    struct.pack_into("<ii", e, 4, 0, n)
    e[20:36] = bytes(16)  # recurso e dados
    struct.pack_into("<I", e, 44, 1)
    e[18], e[19] = 100, 0
    if "duracao" in muda:
        e[12] = 0
        struct.pack_into("<I", e, 14, muda["duracao"])
    if muda.get("certo"):  # nem salvaguarda nem resistencia: e so memoria
        e[13] = 0
        e[36:44] = bytes(8)
    return bytes(e)


def volta(efs, regra, num):
    """a lista com os estados da regra, logo depois do efeito que faz o servico (o que dura mais)"""
    moldes = [i for i, e in enumerate(efs) if op(e) == regra["op"] and regra.get("p2", numero(e)) == numero(e)]
    falta = [num[n] for n in regra["estados"] if num[n] not in {poe(e) for e in efs}]
    if not moldes or not falta:
        return efs
    i = max(moldes, key=lambda i: struct.unpack_from("<I", efs[i], 14)[0])
    extra = {"duracao": regra["duracao"]} if "duracao" in regra else {}
    return efs[:i + 1] + [estado(efs[i], n, **extra) for n in falta] + efs[i + 1:]


def marca_antes(efs, visto, perguntam):
    """a marca X_SEEN vai para antes da primeira barreira que pergunta por X; visto = {estado X: estado X_SEEN}"""
    out = list(efs)
    for x, seen in visto.items():
        i = next((i for i, e in enumerate(out) if op(e) in BARREIRA and numero(e) in perguntam and struct.unpack_from("<i", e, 4)[0] == x), None)
        if i is None or any(poe(e) == seen for e in out[:i]):
            continue
        out = out[:i] + [estado(out[i], seen, duracao=MARCA, certo=True)] + [e for e in out[i:] if poe(e) != seen]
    return out


def marca_no_comeco(efs, seen):
    """para a imunidade que nao tem barreira no feitico: a marca abre a lista de quem e inimigo no alcance"""
    alvo = next((i for i, e in enumerate(efs) if e[2] == 2), None)
    return efs if alvo is None or any(poe(e) == seen for e in efs) else efs[:alvo] + [estado(efs[alvo], seen, duracao=MARCA, certo=True)] + efs[alvo:]


def canta(efs, n):
    """o estado n em quem canta, pelo tempo que a cancao dura, posto por um feitico a parte: a onda da cancao pega tambem quem canta, chega DEPOIS do efeito em si
    mesmo, e o 321 dela limpa tudo o que veio deste feitico (31/12, em partida: o Eldoth cantando, 0 de 6 perguntas). A do bufao nao sofre disso porque a onda dela so vai a inimigo"""
    if any(poe(e) == n or op(e) == 326 and e[20:28].startswith(b"UV%03d" % n) for e in efs):
        return efs
    tempo = [struct.unpack_from("<I", e, 14)[0] for e in efs if e[12] == 0] + [-(-struct.unpack_from("<I", e, 14)[0] // 15) for e in efs if e[12] == 10]
    if not max(tempo, default=0):
        return efs
    e = bytearray(estado(efs[-1], 0, certo=True))  # linha 0 da SPLPROT: qualquer criatura
    struct.pack_into("<H", e, 0, 326)
    struct.pack_into("<I", e, 14, 0)
    struct.pack_into("<I", e, 44, 0)
    e[2], e[12], e[20:28] = 1, 1, portador(n, max(tempo))[0].upper().encode()
    return [*efs, bytes(e)]


def portador(n, tempo):
    """(nome, bytes) do feitico que so poe o estado n em quem o recebe; de novo antes do fim, recomeca a conta"""
    nome = f"uv{n:03d}{tempo:03d}"
    limpa = struct.pack("<HBBiiBBIBB8siiIiI", 321, 1, 0, 0, 0, 1, 0, 0, 100, 0, nome.upper().encode(), 0, 0, 0, 0, 0)
    return nome, cl.cabeca([(1, limpa + estado(limpa, n, duracao=tempo, certo=True))])


# --- os roteiros ---------------------------------------------------------------------------------------------------------------------------------------------
def gatilho(quem, n1, quer=0, n2=0, n3=0, alvo=VAZIO):
    return b"TR\n%d %d %d %d %d \"\" \"\" OB\n%s\nTR\n" % (quem, n1, quer, n2, n3, alvo)


def pela_estatistica(d, de_para):
    """CheckSpellState(X,HELD) vira CheckStatGT(X,0,HELD); o ! continua"""
    return re.sub(rb"(TR\r?\n)16610 (\d+) ([01]) 0 0 ", lambda m: b"%s16453 0 %s %d 0 " % (m[1], m[3], de_para[int(m[2])]) if int(m[2]) in de_para else m[0], d)


def sem_a_sobra(d, n):
    """a pergunta afirmativa pelo estado n que nao esta logo depois de um OR repete a de cima e fecha o bloco para quem nao canta: sai"""
    alvo = re.compile(rb"TR\r?\n16610 %d 0 0 0 [^\n]*\n[^\n]*\nTR\r?\n" % n)
    return alvo.sub(lambda m: m[0] if re.search(rb"TR\r?\n16521 [^\n]*\n[^\n]*\nTR\r?\n$", d[:m.start()]) else b"", d)


def troca_estado(d, de, para):
    return re.sub(rb"(TR\r?\n16610 )%d " % de, rb"\g<1>%d " % para, d)


def pergunta_antes(d, magias, imune, visto):
    """em cada bloco que lanca uma dessas magias em outro, no fim das condicoes: OR(2) !visto !imune, do mesmo alvo. So onde o roteiro ja escolhe o alvo nas condicoes: cena nao pergunta, alvo com nome ("Edwin") e enredo, e nenhum dos dois muda"""
    nl = b"\r\n" if b"\r\n" in d[:20] else b"\n"
    blocos = d.replace(b"\r\n", b"\n").split(b"CR\nCO\n")
    for i, bloco in enumerate(blocos):
        se, meio, entao = bloco.partition(b"CO\nRS\n")
        alvos = {a: 0 for a, n, rec in ACAO.findall(entao) if (int(n) in magias or rec.lower().decode("latin1") in magias) and a.endswith(b' ""OB') and a not in (VAZIO, EU) and a in se}
        for alvo in alvos:
            if gatilho(16610, visto, 1, alvo=alvo) not in se:
                se += gatilho(16521, 2) + gatilho(16610, visto, 1, alvo=alvo) + gatilho(16610, imune, 1, alvo=alvo)
        blocos[i] = se + meio + entao
    return b"CR\nCO\n".join(blocos).replace(b"\n", nl)


def roteiros(b, dados, num, faz):
    """{nome.bcs: bytes} dos roteiros que mudam. faz = {marca: feiticos que fazem aquilo em todo nivel}"""
    stats = {x.split()[1].upper(): int(x.split()[0], 0) for x in b.l.ler("stats", "ids").decode("latin1").splitlines()[1:] if len(x.split()) > 1}
    de_para = {num[n]: stats[n] for n in dados["estatistica"]["estados"]}
    marcas = []
    for seen, r in dados["pergunta_antes"].items():
        quais = faz[seen]
        marcas.append((quais | {FAMILIA[n[:4]] * 1000 + int(n[4:]) for n in quais if n[:4] in FAMILIA and n[4:].isdigit()}, num[r["imune"]], num[seen]))
    novos = {}
    for n in b.l.nomes("bcs"):
        d = velho = b.l.ler(n, "bcs")
        d = pela_estatistica(d, de_para)
        for r in dados["roteiro"]:
            if n in r["arquivos"]:
                d = sem_a_sobra(d, num[r["sobra"]])
                if "troca" in r:
                    d = troca_estado(d, num[r["sobra"]], num[r["troca"]])
        for m in marcas:
            d = pergunta_antes(d, *m)
        if d != velho:
            novos[f"{n}.bcs"] = d
    return novos


def um_so(d, item):
    """a ficha sem o segundo exemplar deste item vestido (os 10 primeiros lugares e as aljavas nao importam: so 0 a 9)"""
    lugares, itens, n = struct.unpack_from("<III", d, 0x2B8)
    nome = lambda i: d[itens + 20 * i:itens + 20 * i + 8].split(b"\0")[0].decode("latin1").lower()  # noqa: E731
    veste = [(k, i) for k in range(10) if 0 <= (i := struct.unpack_from("<h", d, lugares + 2 * k)[0]) < n and nome(i) == item]
    if len(veste) < 2:
        return d
    lugar, i = veste[1]
    out, corte = bytearray(d), itens + 20 * i
    struct.pack_into("<h", out, lugares + 2 * lugar, -1)
    for k in range(38):
        if (x := struct.unpack_from("<h", out, lugares + 2 * k)[0]) > i:
            struct.pack_into("<h", out, lugares + 2 * k, x - 1)
    for campo in (0x2A0, 0x2A8, 0x2B0, 0x2B8, 0x2BC, 0x2C4):
        if (x := struct.unpack_from("<I", out, campo)[0]) > corte:
            struct.pack_into("<I", out, campo, x - 20)
    struct.pack_into("<I", out, 0x2C0, n - 1)
    return bytes(out[:corte] + out[corte + 20:])


# --- o jogo --------------------------------------------------------------------------------------------------------------------------------------------------
def na_tela(b, d):
    return re.sub(r" \(lançado anteriormente\)$", "", b.l.txt(struct.unpack_from("<i", d, 8)[0])) if len(d) >= 0x72 else ""


def no_chao(d):
    """as invocacoes de um .spl lancado no chao (alvo 4) sem projetil (0 ou 1): o efeito de alvo 2 passa para quem lanca"""
    x = bytearray(d)
    heads, n, efs = struct.unpack_from("<IHI", d, 0x64)
    for h in range(heads, heads + 0x28 * n, 0x28):
        if d[h + 0x0C] == 4 and struct.unpack_from("<H", d, h + 0x26)[0] <= 1:
            q, j = struct.unpack_from("<HH", d, h + 0x1E)
            for z in range(efs + 48 * j, efs + 48 * (j + q), 48):
                if op(d[z:z + 48]) in INVOCA and d[z + 2] == 2:
                    x[z + 2] = 1
    return bytes(x)


def arquivos(b, vivos):
    yield from ((n, "spl", 0x28) for n in b.spl if n in vivos)
    yield from ((n, "itm", 0x38) for n in b.itm)


def donos(b, vivos, regra):
    """os arquivos da regra: os que ela diz e os irmaos (mesmo nome na tela; quem nao tem o efeito nao muda)"""
    ext, passo = regra["tipo"], 0x28 if regra["tipo"] == "spl" else 0x38
    out = {n for n in regra["arquivos"] if b.l.ler(n, ext)}
    if regra.get("irmaos"):
        quais = {na_tela(b, b.l.ler(n, ext)) for n in out} - {""}
        out |= {n for n, x, _ in arquivos(b, vivos) if x == ext and na_tela(b, b.l.ler(n, ext)) in quais}
    return sorted(out), ext, passo


def planejar(b, vivos, dados, fichas=()):
    """{arquivo.ext: bytes} do que muda"""
    num, perguntam, novos = nomes(b), linhas_do_estado(linhas(b)), {}
    visto = {num[n[:-5]]: v for n, v in num.items() if n.endswith("_SEEN") and n[:-5] in num}

    def muda(n, ext, passo, f):
        d = novos.get(f"{n}.{ext}") or b.l.ler(n, ext)
        if len(d) >= 0x72 and (x := ex.com_efeitos(d, passo, {}, frozenset(), f)) != d:
            novos[f"{n}.{ext}"] = x
    for r in dados["volta"]:
        if falta := [n for n in r["estados"] if n not in num]:
            raise ex.NaoSei(f"estado que este jogo nao tem: {falta}")
        ns, ext, passo = donos(b, vivos, r)
        for n in ns:
            muda(n, ext, passo, lambda efs, r=r: volta(efs, r, num))
    for n, ext, passo in arquivos(b, vivos):
        if ext == "spl" and na_tela(b, b.l.ler(n, ext)):
            muda(n, ext, passo, lambda efs: marca_antes(efs, visto, perguntam))
    for n, x in dados["marca_no_comeco"].items():
        if n in vivos:
            muda(n, "spl", 0x28, lambda efs, x=x: marca_no_comeco(efs, num[x]))
    for x, r in dados["canta"].items():
        for n in r["arquivos"]:
            if n in vivos:
                muda(n, "spl", 0x28, lambda efs, x=x: canta(efs, num[x]))
                achou = re.search(rb"UV%03d(\d{3})" % num[x], novos.get(f"{n}.spl") or b.l.ler(n, "spl"))
                if not achou:
                    raise ex.NaoSei(f"cancao sem duracao: {n}")
                nome, d = portador(num[x], int(achou[1]))
                if b.l.ler(nome, "spl") != d:
                    novos[f"{nome}.spl"] = d
    for n in b.spl:
        d = novos.get(f"{n}.spl") or b.l.ler(n, "spl")
        if len(d) >= 0x72 and (x := no_chao(d)) != d:
            novos[f"{n}.spl"] = x
    faz = {x: {n for n in b.spl if n in vivos and (ns := b.magia[n]["niveis"]) and all(any(e["op"] == r["efeito"] for e in es) for *_, es in ns)} for x, r in dados["pergunta_antes"].items()}
    for n, d in fichas:
        for item in dados["um_so"]:
            if len(d) > 0x2D4 and (x := um_so(d, item)) != d:
                novos[f"{n}.cre"] = x
    return novos | roteiros(b, dados, num, faz)


def pares(b, vivos, fichas, usados):
    """({estado: quem poe}, {estado: quem pergunta}, [linha pedida que nao existe]) de tudo o que esta em uso"""
    tab, num = linhas(b), nomes(b)
    tem, pede, fora = collections.defaultdict(set), collections.defaultdict(set), []
    fontes = [(f"{n}.spl", b.magia[n]["globais"] + [e for *_, es in b.magia[n]["niveis"] for e in es]) for n in b.spl if n in vivos]
    fontes += [(f"{n}.itm", [e for _, e in ir.efeitos(d)]) for n, d in b.itm.items()] + [(f"{n}.eff", [e]) for n, e in b.eff.items() if n in usados] + [(f"{n}.cre", ec.da_ficha(d)) for n, d in fichas]
    for nome, efs in fontes:
        for e in efs:
            if e["op"] == ESTADO:
                tem[e["p2"] if e["esp"] == 1 else DO_BIT.get(18 + e["p2"], -1)].add(nome)
            elif e["op"] == 335:  # IESDP: poe o estado e so vale se ele ainda nao estiver
                tem[e["p1"]].add(nome)
                pede[e["p1"]].add(nome)
            elif e["op"] == 232 and e["p2"] == 21:
                pede[e["esp"]].add(nome)
            elif e["op"] in PERGUNTA:
                fila, ja = [e["p2"]], set()
                while fila:
                    if (i := fila.pop()) in ja:
                        continue
                    ja.add(i)
                    if not 0 <= i < len(tab) or tab[i][1] == "*":
                        fora.append(f"{nome}: linha {i} da SPLPROT")
                    elif tab[i][1] in ("0x103", "0x104"):
                        fila += [int(x, 0) for x in tab[i][2:4]]
                    elif tab[i][1] == IGUAL_ESTADO:
                        pede[e["p1"] if tab[i][2] == "-1" else int(tab[i][2], 0)].add(nome)
            if e["op"] in DO_MOTOR and DO_MOTOR[e["op"]] in num:
                tem[num[DO_MOTOR[e["op"]]]].add(nome)
    for n in b.l.nomes("bcs"):
        d = b.l.ler(n, "bcs")
        for x in re.findall(rb"TR\r?\n16610 (\d+) ", d):
            pede[int(x)].add(f"{n}.bcs")
        for x in re.findall(rb"TR\r?\n16609 (\d+) ", d):
            for bit in DO_BIT:
                if int(x) >> bit & 1:
                    pede[DO_BIT[bit]].add(f"{n}.bcs")
    for n in b.l.nomes("dlg"):
        for x in re.findall(rb"CheckSpellState\([^,)]*,\s*(\w+)", b.l.ler(n, "dlg"), re.I):
            x = x.decode().upper()
            pede[int(x) if x.isdigit() else num.get(x, -1)].add(f"{n}.dlg")
    for x in re.findall(r"^#define\s+(?:ESCULPE_DADO|ESCULPE_TEMPO|CACA)\s+(\d+)", BIBLIOTECA.read_text(encoding="utf-8"), re.M):
        pede[int(x)].add("pericias.c")
    if any(x[1] == "0x109" for x in tab) and "EVASION" in num:  # a linha de evasao pergunta por ele dentro do motor
        pede[num["EVASION"]].add("splprot.2da")
    return tem, pede, fora


def sem_par(tem, pede, num, fica):
    """o que ninguem poe ou ninguem pergunta, sem motivo escrito"""
    nome = {v: k for k, v in num.items()}
    ruim = [f"{nome.get(k, k)} ({k}): perguntam {len(pede[k])} ({' '.join(sorted(pede[k])[:4])}) e ninguem poe" for k in sorted(pede.keys() - tem.keys()) if nome.get(k) not in fica["ninguem poe"]]
    return ruim + [f"{nome.get(k, k)} ({k}): poem {len(tem[k])} ({' '.join(sorted(tem[k])[:4])}) e ninguem pergunta" for k in sorted(tem.keys() - pede.keys()) if nome.get(k) not in fica["ninguem pergunta"]]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modo", choices=("montar", "conferir"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    o = ap.parse_args(argv)
    if o.modo == "montar" and not o.pasta:
        ap.error("montar pede a PASTA")
    dados = json.loads(DADOS.read_text(encoding="utf-8"))
    b, vivos, fichas, usados = ec.levantar(o.jogo)
    try:
        novos = planejar(b, vivos, dados, fichas)
    except ex.NaoSei as e:
        print(f"PAROU: {e}")
        return 2
    print(f"arquivos a mudar: {len(novos)} {dict(collections.Counter(f.rsplit('.')[-1] for f in novos))}")
    if o.modo == "montar":
        ex.escrever(o.pasta, {"novos": novos, "apaga": [], "troca": {}, "fora": [], "nos_saves": [], "no_bif": []}, "estados", "spl", b.l)
        return 0
    tem, pede, fora = pares(b, vivos, fichas, usados)
    ruim = [f"falta: {f}" for f in sorted(novos)] + fora + sem_par(tem, pede, nomes(b), dados["fica"])
    print(f"{len(tem)} estados postos, {len(pede)} perguntados; {len(ruim)} sem par ou por fazer", *(f"  {x}" for x in ruim), sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
