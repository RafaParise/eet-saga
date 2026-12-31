#!/usr/bin/env python3
"""enxuga_itens.py - P394, componente 2770: quem tinha a copia de um item passa a ter o que ficou, a copia sai da override, e cada efeito de item sem funcao e tirado ou consertado. So le o jogo.

As decisoes sao as do itens_repetidos.py (docs/itens-repetidos-motivos.json). O item troca em: ficha, loja, bau, efeito que cria ou tira item, item que vira outro ao quebrar, tabela, e acao de roteiro ou conversa que ENTREGA item.
Item que um roteiro procura pelo nome nunca entra (o itens_repetidos.py o protege). Fica na pasta, sem uso, o que mora no .bif comprado e o que um save dele cita.
Uso: python3 ferramentas/enxuga_itens.py montar JOGO PASTA [--saves PASTA...]     PASTA/override, PASTA/enxuga.tph e PASTA/enxuga.json
     python3 ferramentas/enxuga_itens.py conferir JOGO [--saves PASTA...]         saida 0 = nada a trocar, a tirar nem a consertar
Saida 2 = achou uso que nao sabe trocar, e nao escreveu nada
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enxuga as ex  # noqa: E402
import feiticos_repetidos as fr  # noqa: E402
import itens_repetidos as ir  # noqa: E402
from unicos_repetidos import ACOES_BCS, ACOES_DLG  # noqa: E402

FEITICO_QUE_LANCA = {146, 326, 148, 232}
PROTEGE_DE = {206, 318, 321, 324}
TEXTO = {"ohbrew02": (r"Habilidades Especiais: Mata demônios e diabos instantaneamente em 50% dos golpes\s*", ""),  # o golpe que mata nunca funcionou, nem no jogo comprado; sai a promessa, fica o dano dobrado (lei do equilibrio, P341)
         "ohdarmor": (r"(Resistência à Magia: \+)25%", r"\g<1>15%")}  # o item da 15%, aqui e no BG2:EE comprado


# --- efeitos sem funcao ----------------------------------------------------------------------------------------------------------------------------------------
def conserta(n, e, vazio, existe):
    """o efeito (48 bytes) como deve ficar, ou None para tirar. vazio(feitico) = nao faz nada; existe(feitico)"""
    op, p1, p2 = struct.unpack_from("<H", e)[0], *struct.unpack_from("<ii", e, 4)
    tempo, dur, rec = e[12], struct.unpack_from("<i", e, 14)[0], fr.nome8(e[20:28])
    if op in PROTEGE_DE and rec and not existe(rec):
        return None  # protege de um feitico que nao existe
    if op in FEITICO_QUE_LANCA and (not existe(rec) or vazio(rec)):
        return None
    if n == "ohbrew02" and op == 177 and not rec:
        return None
    if n in ("handgf", "dwchan02", "ohbscrl3") and op == 0 and p1 == 0:
        return None  # +0 na armadura
    if (n, op) in (("plat17", 126), ("j#janxbo", 1), ("sengua04", 20)) and tempo == 0 and dur == 0:
        return None  # dura zero segundo: nunca valeu
    if n in ("dntshd2", "uvj057") and tempo == 0 and dur == 120:  # 17 rodadas e 15%, como a descricao e o IWD:EE comprado
        e = e[:14] + struct.pack("<i", 102) + e[18:]
        if op == 89 and p1 == 0:
            e = e[:4] + struct.pack("<i", 15) + e[8:]
    return e


def igual(e):
    """o efeito sem a grafia do nome: o Lamento das Virgens trazia 'spwi205' e 'SPWI205'"""
    return e[:20] + ex.campo(fr.nome8(e[20:28])) + e[28:]


def lista(n, efs, muda, vazio, existe):
    out = []
    for e in efs:
        op, rec = struct.unpack_from("<H", e)[0], fr.nome8(e[20:28])
        if op in ir.DE_ITEM and rec in muda:
            e = e[:20] + ex.campo(muda[rec]) + e[28:]
        if (e := conserta(n, e, vazio, existe)) is None:
            continue
        if op in PROTEGE_DE | {101} and igual(e) in map(igual, out):
            continue  # protecao e sim ou nao
        out.append(e)
    return out


# --- quem tem o item -------------------------------------------------------------------------------------------------------------------------------------------
def nas_vagas(d, o, q, passo, muda):
    """troca o nome no comeco de cada registro de `passo` bytes"""
    d = bytearray(d)
    for p in range(o, o + q * passo, passo):
        if (n := fr.nome8(d[p:p + 8])) in muda:
            d[p:p + 8] = ex.campo(muda[n])
    return bytes(d)


def ficha(d, muda):
    d = bytearray(nas_vagas(d, *struct.unpack_from("<II", d, 0x2BC), 20, muda))
    o, n = struct.unpack_from("<II", d, 0x2C4)
    v2 = d[0x33] == 1
    for i in range(n):
        p = o + (264 if v2 else 48) * i
        op, q = struct.unpack_from("<I" if v2 else "<H", d, p + (8 if v2 else 0))[0], p + (0x28 if v2 else 20)
        if op in ir.DE_ITEM and (r := fr.nome8(d[q:q + 8])) in muda:
            d[q:q + 8] = ex.campo(muda[r])
    return bytes(d)


def roteiro(d, muda):
    def um(m):
        k = ACOES_BCS.get(int(m[1]))
        if k is None:
            return m[0]
        a, b = m[5], re.fullmatch(rb'( ?")([^"]*)(" ?AC\n)', m[6])
        if k == 0 and a.decode("latin1").lower() in muda:
            a = muda[a.decode("latin1").lower()].upper().encode()
        meio = b[2] if k == 0 or b[2].decode("latin1").lower() not in muda else muda[b[2].decode("latin1").lower()].upper().encode()
        return m[1] + m[2] + m[3] + m[4] + b'"' + a + b'"' + b[1] + meio + b[3]
    d2 = d.replace(b"\r\n", b"\n")
    novo = fr.ACAO.sub(um, d2)
    return d if novo == d2 else novo


def falado(t, muda):
    def um(m):
        vez, k = [-1], ACOES_DLG[m[1].lower()]

        def aspas(a):
            vez[0] += 1
            return f'"{muda[a[1].lower()].upper()}"' if vez[0] == k and a[1].lower() in muda else a[0]
        return re.sub(r'"([^"]*)"', aspas, m[0])
    return re.sub(r"\b(" + "|".join(ACOES_DLG) + r")\s*\([^)]*", um, t, flags=re.I)


# --- o jogo inteiro --------------------------------------------------------------------------------------------------------------------------------------------
TIPO = {"ficha": "cre", "loja": "sto", "recipiente": "sto", "bau": "are", "feitico": "spl", "item": "itm", "efeito": "eff", "tabela": "2da", "roteiro": "bcs", "conversa": "dlg"}
NA_MAO = "uvusar.txt"
NADA = {"nota", "cita"}  # lista de consulta, e o nome escrito num roteiro que nao entrega o item


def sem_os_que_sairam(d, apaga):
    """a lista do 2380 (item, figura, gesto: o que aparece na mao) sem o item que saiu do jogo"""
    return b"".join(x for x in d.splitlines(True) if not x.split() or x.split()[0].decode("latin1").lower() not in apaga)


def planejar(jogo, motivos, saves):
    r = ir.levantar(jogo)
    b, l, usa = r["base"], r["base"].l, r["usa"]
    dec = ir.decidir_todos(r, motivos)
    muda = {n: q for n, (d, q) in dec.items() if d == "junta"}
    fora = {n for n, (d, _) in dec.items() if d == "sai"}
    if ruim := {q for q in muda.values() if q in fora or q in muda or q not in b.itm}:
        raise ex.NaoSei(f"o que ficaria tambem sai: {sorted(ruim)}")
    guardados, bif = ex.citados(saves), {n for n in dec if r["origem"][n] == "BG2"}
    apaga = {n for n in fora | muda.keys() if n not in bif and n not in guardados}
    donos = collections.defaultdict(set)
    for n in muda:
        for tipo, dono in usa.get(n, ()):
            if tipo == "tira":
                for x in ("spl", "itm", "cre", "eff"):
                    donos[x].add(dono)
            elif tipo in TIPO:
                donos[TIPO[tipo]].add(dono)
            elif tipo not in NADA:
                raise ex.NaoSei(f"{n} usado por {tipo} {dono}")
    existe, vazio = b.spl.__contains__, lambda n: fr.faz(b, n) == "nada"
    donos["itm"] |= {n for v in r["sem"].values() for n in v}
    ef = lambda passo: lambda n, d: ex.com_efeitos(d, passo, {}, set(), lambda efs: lista(n, efs, muda, vazio if passo == 0x38 else lambda _: False, existe if passo == 0x38 else lambda _: True))  # noqa: E731

    def item(n, d):
        d = ef(0x38)(n, d)
        return d[:0x10] + ex.campo(muda[x]) + d[0x18:] if (x := fr.nome8(d[0x10:0x18])) in muda and x != n else d

    def solto(_, d):
        op = struct.unpack_from("<I", d, 0x10)[0]
        return d[:0x30] + ex.campo(muda[x]) + d[0x38:] if op in ir.DE_ITEM and (x := fr.nome8(d[0x30:0x38])) in muda else d
    faz = {"cre": lambda _, d: ficha(d, muda), "sto": lambda _, d: nas_vagas(d, *struct.unpack_from("<II", d, 0x34), 28, muda), "itm": item, "spl": ef(0x28), "eff": solto,
           "are": lambda _, d: nas_vagas(d, struct.unpack_from("<I", d, 0x78)[0], struct.unpack_from("<H", d, 0x76)[0], 20, muda), "2da": lambda n, d: tabela(n, d, muda),
           "bcs": lambda _, d: roteiro(d, muda), "dlg": lambda _, d: ex.conversa(d, muda, {}, falado)}
    novos = {}
    for ext, f in faz.items():
        for n in donos[ext] - (apaga | muda.keys() if ext == "itm" else set()):
            d = l.ler(n, ext)
            if len(d) >= 0x72 or d and ext in ("2da", "bcs", "dlg", "sto"):
                if (x := f(n, d)) != d:
                    novos[f"{n}.{ext}"] = x
    figuras = []  # o desenho na mao que so os itens que sairam mostravam
    if (p := l.over.get(NA_MAO)) and (x := sem_os_que_sairam(d := p.read_bytes(), apaga)) != d:
        novos[NA_MAO] = x
        mostra = lambda y: {c[1].lower() + b".bam" for c in map(bytes.split, y.splitlines()) if len(c) > 1 and c[1] != b"-"}  # noqa: E731
        figuras = sorted(f for f in (y.decode("latin1") for y in mostra(d) - mostra(x)) if f in l.over)
    textos = {}
    for n, (velho, novo) in TEXTO.items():
        if n in b.itm:
            ref = struct.unpack_from("<i", b.itm[n], 0x54)[0]
            if (t := re.sub(velho, novo, l.txt(ref))) != l.txt(ref):
                textos[ref] = t
    return {"l": l, "troca": muda, "fora": sorted(fora), "apaga": sorted(apaga), "novos": novos, "textos": textos, "figuras": figuras, "nos_saves": sorted((fora | muda.keys()) & guardados - bif), "no_bif": sorted((fora | muda.keys()) & bif)}


def tabela(nome, d, muda):
    """tabela de tesouro guarda o item com quantidade ou em lista: 'SCRL3H*2', 'A,B'"""
    if nome in ir.SO_NOTA:
        return d
    return re.sub(rb"[^\s*,]+", lambda m: muda[x].upper().encode() if (x := m[0].decode("latin1").lower()) in muda else m[0], d)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modo", choices=("montar", "conferir"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--saves", type=Path, nargs="*", default=ex.SAVES)
    ap.add_argument("--motivos", type=Path, default=ir.MOTIVOS)
    o = ap.parse_args(argv)
    if o.modo == "montar" and not o.pasta:
        ap.error("montar pede a PASTA")
    try:
        p = planejar(o.jogo, json.loads(o.motivos.read_text()), o.saves)
    except ex.NaoSei as e:
        print(f"PAROU: {e}")
        return 2
    print(f"juntar {len(p['troca'])}, sem uso {len(p['fora'])}; tirar da override {len(p['apaga'])}; textos {len(p['textos'])}; arquivos a mudar {len(p['novos'])} {dict(collections.Counter(f.rsplit('.')[-1] for f in p['novos']))}")
    print(f"ficam sem ninguem usar: {len(p['no_bif'])} no .bif comprado, {len(p['nos_saves'])} citados em save {p['nos_saves']}")
    if o.modo == "conferir":
        print("\n".join(["  a mudar: " + f for f in sorted(p["novos"])[:20]] + ["  ainda na override: " + n for n in p["apaga"][:20]]))
        return int(bool(p["novos"] or p["apaga"] or p["textos"]))
    ex.escrever(o.pasta, p, "enxuga_itens", "itm", p["l"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
