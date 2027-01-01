#!/usr/bin/env python3
"""efeitos_que_fecham.py - P391 e P168: efeito com valor que, pela IESDP, FECHA o jogo (ou que nunca faz o que o nome diz), em 100% dos feiticos, itens, fichas e .eff. So le (01/01/2027).

O efeitos_certos.py acha o efeito sem funcao; este acha o perigoso. Cada regra saiu da pagina do efeito na IESDP (commit 50e3d193, lida em 01/01/2027), nao de resumo.
Com --controle JOGO_ORIGINAL, o (regra, arquivo) que o jogo sem mods tambem tem sai marcado "igual no original": ali o valor ja roda ha anos, e o aviso vale menos.
Uso: python3 ferramentas/efeitos_que_fecham.py JOGO [--controle ORIGINAL] [--json ARQ]      (menos de 1 min)
Saida 0 = nada que fecha o jogo fora do original; 1 = ha. Os que so nao funcionam ("nao faz") sao informados e nao reprovam.
"""
import argparse
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import efeitos_certos as ec  # noqa: E402
import habilidades_originais as h  # noqa: E402
import itens_repetidos as ir  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

LOCAIS = {*range(0, 7), *range(16, 23), *range(32, 41), *range(48, 55), 255}  # IESDP 7, 8, 9, 50, 51 e 52: "Other values crash immediately or when opening or manipulating Inventory"
NAO_MAGICO = {2, 4, 5, 7, 9, 11}


def perigo(e, onde):
    """("fecha" ou "nao faz", porque) ou None; onde = "vestir" no efeito de item equipado"""
    op, p1, p2 = e["op"], e["p1"], e["p2"]
    if op in (25, 98) and p2 & 0xFFFF >= 5:
        return "fecha", f"{op} com tipo {p2}"
    if op == 41 and not 1 <= p1 & 0xFFFF <= 12:
        return "fecha", f"41 com a cor {p1 & 0xFFFF}"
    if op == 140 and 1 <= p2 <= 8:
        return "fecha", f"140 com tipo {p2}"
    if op == 111 and not e["rec"]:
        return "fecha", "111 sem item"
    if op == 308 and onde == "vestir" and e["tempo"] == 2:
        return "fecha", "308 enquanto vestido"
    if op == 233 and p2 & 0xFFFF == 99 and p2 >> 16 == 1:
        return "fecha", "233 soma ponto de alabarda"
    if op in (7, 8, 9, 50, 51, 52):
        lugar = p2 if op == 7 else p2 & 0xFF  # no 7 o lugar e o campo inteiro; nos outros, o primeiro byte
        if lugar not in LOCAIS and not (op == 7 and lugar == -1):
            return "fecha", f"{op} no lugar {lugar}"
    if op == 182:
        return "nao faz", "182 age com ou sem o item vestido"
    if op == 239:
        return "nao faz", "239 nao funciona no 2.5"
    if op == 345 and p2 in NAO_MAGICO:
        return "nao faz", f"345 com tipo {p2}"
    return None


def fontes(l):
    """(arquivo, [(onde, efeito)]) de tudo o que carrega efeito"""
    for n in l.nomes("spl"):
        if len(d := l.ler(n, "spl")) >= 0x72 and d[:4] == b"SPL ":
            m = h.magia(d)
            yield f"{n}.spl", [("", e) for e in m["globais"] + [e for *_, es in m["niveis"] for e in es]]
    for n in l.nomes("itm"):
        if len(d := l.ler(n, "itm")) >= 0x72 and d[:4] == b"ITM ":
            yield f"{n}.itm", ir.efeitos(d)
    for n in l.nomes("cre"):
        yield f"{n}.cre", [("", e) for e in ec.da_ficha(l.ler(n, "cre"))]
    for n in l.nomes("eff"):
        if len(d := l.ler(n, "eff")) >= 0x4C:
            yield f"{n}.eff", [("", h.efeito_v2(d))]


def levantar(jogo):
    """({(tipo, porque): {arquivo}}, quantos efeitos leu)"""
    out, total = collections.defaultdict(set), 0
    for nome, efs in fontes(Leitor(Path(jogo))):
        total += len(efs)
        for onde, e in efs:
            if a := perigo(e, onde):
                out[a].add(nome.lower())
    return out, total


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--controle", type=Path)
    ap.add_argument("--json", type=Path)
    o = ap.parse_args(argv)
    achou, total = levantar(o.jogo)
    antes = levantar(o.controle)[0] if o.controle else {}
    novos = {k: sorted(v - antes.get(k, set())) for k, v in achou.items()}
    print(f"{total} efeitos lidos")
    for (tipo, porque), v in sorted(achou.items()):
        n = novos[tipo, porque]
        print(f"  {tipo}: {porque}: {len(v)}, {len(v) - len(n)} igual no original: {' '.join(n[:12])}")
    fecha = sum(len(v) for (tipo, _), v in novos.items() if tipo == "fecha")
    print(f"fecha o jogo, fora do original: {fecha}")
    if o.json:
        o.json.write_text(json.dumps([[*k, v] for k, v in sorted(novos.items())], ensure_ascii=False, indent=0))
    return int(bool(fecha))


if __name__ == "__main__":
    sys.exit(main())
