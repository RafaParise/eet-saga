#!/usr/bin/env python3
"""enxuga_efeitos.py - P391, componente 2780: tira o efeito que nunca age dos feiticos em uso e das fichas, conserta os que tinham conserto, acerta 2 textos e tira da override o .eff que ninguem chama. So le o jogo.

A regra e a do efeitos_certos.py; o que ele cobra e docs/efeitos-motivos.json nao manda ficar, sai. Depois do 2770. O .eff citado num save dele fica.
Uso: python3 ferramentas/enxuga_efeitos.py montar JOGO PASTA [--saves PASTA...]     PASTA/override, PASTA/enxuga.tph e PASTA/enxuga.json
     python3 ferramentas/enxuga_efeitos.py conferir JOGO [--saves PASTA...]         saida 0 = nada a tirar nem a consertar
Saida 2 = forma de arquivo que nao sabe mexer, e nao escreveu nada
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
import feiticos_repetidos as fr  # noqa: E402
import habilidades_originais as h  # noqa: E402
import itens_repetidos as ir  # noqa: E402

DE_TEXTO = ("2da", "ids", "lua", "menu", "sql", "ini")
INDICES = (0x2A0, 0x2A8, 0x2B0, 0x2B8, 0x2BC, 0x2C4)  # onde a ficha guarda o comeco de cada lista
# (feitico, op): o que muda nos 48 bytes do efeito
CONSERTO = {("effhist1", 111): lambda e: e[:20] + ex.campo("z0cwyut2") + e[28:] if fr.nome8(e[20:28]) == "00cwyut2" else e,  # a arma da forma Histachii veio do IWD2 com o prefixo novo
            ("ohdmask", 12): lambda e: e[:4] + bytes(4) + e[8:]}  # a mascara promete 6d6 de acido e causava 6d6+12
TEXTO = [("itm", 0x54, re.compile(r"(para sofrer 2d8)(?= de dano em vez de morrer)"), r"\g<1>+1"),  # a adaga soma 1, aqui e no IWD:EE comprado
         ("spl", 0x50, re.compile(r"(A pedra causa 1d4 de dano a seu alvo\.) As pedras são consideradas armas \+1 [^.]*\."), r"\1")]  # e magia de dano comum: nao olha encantamento


def do_feitico(b, n, efs, fica):
    out = []
    for e in efs:
        if f := CONSERTO.get((n, struct.unpack_from("<H", e)[0])):
            e = f(e)
        a = ec.sem_funcao(b, h.efeito(e, 0))
        if not a or fica(*a, n + ".spl"):
            out.append(e)
    return out


def da_ficha(b, n, d, fica):
    """a ficha sem os efeitos que nunca agem; as listas que vinham depois andam para tras"""
    sai = {i for i, e in enumerate(ec.da_ficha(d)) if (a := ec.sem_funcao(b, e, True)) and not fica(*a, n + ".cre")}
    if not sai:
        return d
    o, q = struct.unpack_from("<II", d, 0x2C4)
    passo = 264 if d[0x33] == 1 else 48
    fim, menos = o + passo * q, passo * len(sai)
    novo = bytearray(d[:o] + b"".join(d[o + passo * i:o + passo * (i + 1)] for i in range(q) if i not in sai) + d[fim:])
    for p in INDICES:
        x, = struct.unpack_from("<I", d, p)
        if o < x < fim:
            raise ex.NaoSei(f"{n}.cre: lista dentro da lista de efeitos")
        if x >= fim:
            struct.pack_into("<I", novo, p, x - menos)
    struct.pack_into("<I", novo, 0x2C8, q - len(sai))
    return bytes(novo)


def orfaos(b, usados, guardados):
    """.eff da override que nada do jogo chama, nem um texto cita"""
    fora = {n for n in b.eff if n not in usados and f"{n}.eff" in b.l.over}
    cita = set()
    for f, p in b.l.over.items():
        if fora and f.rsplit(".", 1)[-1] in DE_TEXTO:
            cita |= {x for x in re.findall(r"[^\s\"',;()]+", p.read_text("latin1").lower())} & fora
    return fora - cita - guardados


def planejar(jogo, motivos, saves):
    b, vivos, fichas, usados = ec.levantar(jogo)
    fica = lambda c, d, arq: (ec.decisao(c, d, arq, motivos) or "").startswith("fica")  # noqa: E731
    novos, textos = {}, {}
    # quem chama um .eff que nunca age perde a chamada: para o feitico, e recurso que falta
    vazios = {n for n in usados & b.eff.keys() if (a := ec.sem_funcao(b, b.eff[n], True)) and not fica(*a, n + ".eff")}
    b.tem = dict(b.tem, eff=set(b.tem["eff"]) - vazios)
    if preso := [n for n, d in b.itm.items() if any(ir.RECURSO.get(e["op"]) == ("eff",) and e["rec"].lower() in vazios for _, e in ir.efeitos(d))]:
        raise ex.NaoSei(f"item que chama .eff sem funcao {sorted(vazios)}: {preso[:5]}")
    for n in sorted(vivos & b.spl.keys()):
        if not fr.PINTURA.match(n) and (x := ex.com_efeitos(b.spl[n], 0x28, {}, set(), lambda efs: do_feitico(b, n, efs, fica))) != b.spl[n]:
            novos[f"{n}.spl"] = x
    for n, d in fichas:
        if (x := da_ficha(b, n, d, fica)) != d:
            novos[f"{n}.cre"] = x
    for ext, campo, velho, novo in TEXTO:
        for d in (b.itm if ext == "itm" else b.spl).values():
            ref = struct.unpack_from("<i", d, campo)[0]
            if ref > 0 and ref not in textos and velho.search(t := b.l.txt(ref) or ""):
                textos[ref] = velho.sub(novo, t)
    guardados = ex.citados(saves)
    sem_dono = sorted(orfaos(b, usados - vazios, guardados))
    return {"l": b.l, "troca": {}, "fora": sem_dono, "apaga": sem_dono, "novos": novos, "textos": textos, "nos_saves": sorted((b.eff.keys() - usados) & guardados),
            "no_bif": sorted(n for n in b.eff.keys() - usados if f"{n}.eff" not in b.l.over)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modo", choices=("montar", "conferir"))
    ap.add_argument("jogo", type=Path)
    ap.add_argument("pasta", type=Path, nargs="?")
    ap.add_argument("--saves", type=Path, nargs="*", default=ex.SAVES)
    ap.add_argument("--motivos", type=Path, default=ec.MOTIVOS)
    o = ap.parse_args(argv)
    if o.modo == "montar" and not o.pasta:
        ap.error("montar pede a PASTA")
    try:
        p = planejar(o.jogo, json.loads(o.motivos.read_text()), o.saves)
    except ex.NaoSei as e:
        print(f"PAROU: {e}")
        return 2
    print(f".eff sem dono a tirar da override {len(p['apaga'])}, no .bif comprado {len(p['no_bif'])}, citados em save {p['nos_saves']}; textos {len(p['textos'])}; arquivos a mudar {len(p['novos'])} {dict(collections.Counter(f.rsplit('.')[-1] for f in p['novos']))}")
    if o.modo == "conferir":
        print("\n".join(["  a mudar: " + f for f in sorted(p["novos"])[:20]] + ["  ainda na override: " + n for n in p["apaga"][:20]] + [f"  texto {r}" for r in sorted(p["textos"])[:20]]))
        return int(bool(p["novos"] or p["apaga"] or p["textos"]))
    ex.escrever(o.pasta, p, "enxuga_efeitos", "eff", p["l"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
