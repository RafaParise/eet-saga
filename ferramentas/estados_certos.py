#!/usr/bin/env python3
"""estados_certos.py - P391, componente 2790: o estado que um roteiro ou uma barreira pergunta tem quem o ponha, e o que alguem poe tem quem pergunte. So le o jogo.

  1. estado perdido na juncao dos jogos (venceu o arquivo do BG2 de mesmo nome) ou no SCS volta ao feitico e ao item: docs/estados-fontes.json, "volta". Vale tambem para o irmao: mesmo nome na tela e o mesmo efeito
  2. a marca "ja vi que este alvo e imune" (X_IMMUNITY_SEEN), que o SCS poe DEPOIS da barreira 324: a barreira corta o resto do feitico, o imune nunca era marcado e o inimigo repetia o feitico para sempre. Vai para antes dela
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
import efeitos_certos as ec  # noqa: E402
import enxuga as ex  # noqa: E402
import itens_repetidos as ir  # noqa: E402

DADOS = Path(__file__).resolve().parent.parent / "docs/estados-fontes.json"
BIBLIOTECA = Path(__file__).with_name("pericias") / "pericias.c"
ESTADO, BARREIRA, PERGUNTA = 328, (318, 324), (318, 324, 326)
# IESDP, opcode 328: no modo 0 o tipo n e o bit 18 + n da EXTSTATE.IDS, e cada bit dela e um estado da SPLSTATE.IDS
DO_BIT = {0: 12, 1: 13, 2: 14, 3: 15, 4: 48, 5: 49, 6: 50, 7: 51, 8: 52, 9: 53, 10: 54, 11: 39, 12: 35, 13: 33, 14: 40, 15: 255, 16: 37, 17: 38, 18: 41, 19: 42, 20: 43, 21: 44, 22: 34, 23: 45, 24: 46, 25: 47, 26: 116, 27: 36}
DO_MOTOR = {3: "BERSERK_ALWAYS_ACTIVE", 39: "PRONE", 78: "DISEASED", 80: "DEAFENED", 330: "CYNICISM_EQUIPPED"}  # IESDP: o proprio efeito mantem o estado
IGUAL_ESTADO = "0x112"
MARCA = 144  # 24 rodadas, como o SCS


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


# --- o jogo --------------------------------------------------------------------------------------------------------------------------------------------------
def na_tela(b, d):
    return re.sub(r" \(lançado anteriormente\)$", "", b.l.txt(struct.unpack_from("<i", d, 8)[0])) if len(d) >= 0x72 else ""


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


def planejar(b, vivos, dados):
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
    return novos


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
        novos = planejar(b, vivos, dados)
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
