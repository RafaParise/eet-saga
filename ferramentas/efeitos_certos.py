#!/usr/bin/env python3
"""efeitos_certos.py - P391: cada efeito de 100% dos feiticos, das fichas e dos .eff do jogo, contra o que o motor faz dele (regras de `itens_repetidos.sem_funcao`; os itens sao conferidos la). So le.

Acha o efeito que nunca age ou nao muda nada: codigo vazio, chance ou nivel impossivel, soma zero, recurso que falta, feitico vazio, nome que nao existe, alvo que ninguem e.
Cada achado conta uma vez por arquivo e motivo. O feitico que ninguem alcanca (feiticos_repetidos.py decide) e a tinta das roupas ficam fora.
Decisao escrita em docs/efeitos-motivos.json: {"classe\\|detalhe\\|arquivo (regex inteira)": "fica: motivo" ou "tirar: motivo"}.
Uso: python3 ferramentas/efeitos_certos.py JOGO [--json ARQ] [--classe NOME] [--motivos ARQ]      (~1 min)
Saida 0 = todo efeito sem funcao tem motivo escrito para ficar; 1 = falta
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import feiticos_repetidos as fr  # noqa: E402
import habilidades_originais as h  # noqa: E402
import itens_repetidos as ir  # noqa: E402

MOTIVOS = Path(__file__).resolve().parents[1] / "docs/efeitos-motivos.json"


def da_ficha(d):
    """todo efeito preso na ficha, com todos os campos, nas duas versoes (48 e 264 bytes)"""
    if len(d) < 0x2D4:
        return []
    o, n = struct.unpack_from("<II", d, 0x2C4)
    passo = 264 if d[0x33] == 1 else 48
    if o + passo * n > len(d):
        return []
    return [h.efeito_v2(b"EFF V2.0" + d[o + 264 * i:o + 264 * (i + 1)]) if passo == 264 else h.efeito(d, o + 48 * i) for i in range(n)]


def sem_funcao(b, e, solto=False):
    """a regra dos itens, com o que muda no .eff e na ficha (solto): la os dois campos de dado nao sao faixa de nivel (o Golpe Esmagador comprado, spcl909a a c, traz 2 e 10 e age em qualquer nivel).
    E o genero que so um efeito poe no alvo (o 66 do Aprisionamento) existe"""
    a = ir.sem_funcao(b, dict(e, dados=(0, 0)) if solto else e)
    return None if a and a[0] == "alvo que ninguem e" and e["p2"] == 7 and e["p1"] in b.genero_posto else a


def generos_postos(b):
    """os generos que um efeito 71 poe em alguem"""
    todos = [*b.eff.values(), *(e for m in b.magia.values() for e in m["globais"] + [e for *_, es in m["niveis"] for e in es])]
    return {e["p1"] for e in todos if e["op"] == 71 and e["p2"] == 1}


def eff_usados(b, fichas):
    """os .eff que um feitico, item, ficha ou outro .eff em uso chama"""
    def pede(efs):
        return {e["rec"].lower() for e in efs if ir.RECURSO.get(e["op"]) == ("eff",)}
    usa = set()
    for m in b.magia.values():
        usa |= pede(m["globais"] + [e for *_, es in m["niveis"] for e in es])
    for d in b.itm.values():
        usa |= pede(e for _, e in ir.efeitos(d))
    for _, d in fichas:
        usa |= pede(da_ficha(d))
    fila = list(usa)
    while fila:
        if (n := fila.pop()) in b.eff:
            novos = pede([b.eff[n]]) - usa
            usa |= novos
            fila += novos
    return usa


def levantar(jogo):
    """(b, feiticos em uso, fichas, .eff em uso)"""
    b = ir.Itens(jogo)
    b.pasta = jogo
    b.genero_posto = generos_postos(b)
    fichas = [(n, b.l.ler(n, "cre")) for n in b.l.nomes("cre")]
    return b, fr.alcancados(b, fr.quem_usa(b)), fichas, eff_usados(b, fichas)


def achados(b, vivos, fichas, usados):
    """{(classe, detalhe): {arquivo.ext}}; o .eff que ninguem chama nao age, e quem decide sobre ele e o enxuga_efeitos.py"""
    out = collections.defaultdict(set)
    fontes = [(f"{n}.spl", b.magia[n]["globais"] + [e for *_, es in b.magia[n]["niveis"] for e in es]) for n in b.spl if n in vivos and not fr.PINTURA.match(n)]
    fontes += [(f"{n}.eff", [e]) for n, e in b.eff.items() if n in usados] + [(f"{n}.cre", da_ficha(d)) for n, d in fichas]
    for nome, efs in fontes:
        for e in efs:
            if a := sem_funcao(b, e, not nome.endswith(".spl")):
                out[a].add(nome)
    return out


def decisao(classe, detalhe, arquivo, motivos):
    return next((m for k, m in motivos.items() if re.fullmatch(k, f"{classe}|{detalhe}|{arquivo}")), None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--classe")
    ap.add_argument("--motivos", type=Path, default=MOTIVOS)
    o = ap.parse_args(argv)
    b, vivos, fichas, usados = levantar(o.jogo)
    todos = achados(b, vivos, fichas, usados)
    motivos = json.loads(o.motivos.read_text()) if o.motivos.exists() else {}
    falta = {k: sorted(x for x in v if not (decisao(*k, x, motivos) or "").startswith("fica")) for k, v in todos.items()}
    falta = {k: v for k, v in falta.items() if v}
    classes = collections.Counter()
    for (c, _), v in falta.items():
        classes[c] += len(v)
    print(f"{len(vivos)} feiticos em uso, {len(b.eff)} .eff; sem funcao: {sum(map(len, todos.values()))}, sem motivo escrito: {sum(map(len, falta.values()))} {dict(classes)}")
    for (c, d), v in sorted(falta.items(), key=lambda x: (x[0][0], -len(x[1]))):
        if o.classe in (None, c):
            print(f"  {c}: {d}: {len(v)}: {' '.join(v[:8])}")
    if o.json:
        o.json.write_text(json.dumps([[*k, v] for k, v in sorted(falta.items())], ensure_ascii=False, indent=0))
    return int(bool(falta))


if __name__ == "__main__":
    sys.exit(main())
