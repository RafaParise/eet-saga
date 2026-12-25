#!/usr/bin/env python3
"""cobertura_componentes.py - P168: por qual prova em jogo cada componente instalado passou? (so le)

Um lado e o registro de cada mod: que arquivos o componente mudou ou criou. O outro e MEDIDO: que arquivos o jogo abriu em cada prova (abriu.c). A prova passou pelo componente quando o jogo
abriu um arquivo dele. Arquivo que toda prova abre (tabelas e listas gerais, menu) nao distingue nada: componente que so tem desses sai como GERAL, e precisa de motivo escrito.
Abrir nao e conferir: o resultado certo e da prova (saida 0 no placar); aqui se diz quais provas valem para ele.
Preparar: gcc -O2 -shared -fPIC -o ~/.cache/eet-p168/abriu.so ferramentas/abriu.c -ldl
Medir:    UVABRIU_SO=~/.cache/eet-p168/abriu.so UVABRIU=PASTA/NOME-DA-PROVA <a prova>      (a pasta tem de existir)
Uso: python3 cobertura_componentes.py JOGO --abertos PASTA [--placar PASTA] [--motivos docs/componentes-motivos.json] [--md SAIDA] [--conferir]
  --conferir: saida 1 se houver componente sem prova certa e sem motivo. Motivo: {"MOD:NUMERO": "por que"}, {"MOD:*": "..."} ou {"MOD:NUMERO": {"prova": NOME, "porque": "..."}}, que so vale com a prova em 0
"""
import argparse
import collections
import fnmatch
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matriz_mods as mm  # noqa: E402


def abertos(pasta):
    """{prova: arquivos abertos}"""
    out = {}
    for p in sorted(x for x in pasta.iterdir() if x.is_dir()):
        z = {y for f in p.glob("*.txt") for y in f.read_text(encoding="utf-8", errors="replace").split("\n") if y}
        if z:
            out[p.name] = z
    return out


def placar(*pastas):
    return {f.stem: f.read_text().strip() == "0" for pasta in pastas if pasta.is_dir() for f in pasta.glob("*.saida")}


def geral(provas):
    """o que TODA prova abre; com menos de 3 provas nao da para saber"""
    return set.intersection(*provas.values()) if len(provas) >= 3 else set()


def cruzar(comps, provas, certas):
    """[{mod, comp, nome, arquivos, vistos, provas: [(prova, quantos, certa)], estado}]; comps = [(mod, comp, nome, arquivos)]"""
    comum, out = geral(provas), []
    for mod, comp, nome, arquivos in comps:
        dele = {p: len(arquivos & z - comum) for p, z in provas.items()}
        passou = sorted(((p, n, certas.get(p)) for p, n in dele.items() if n), key=lambda x: (not x[2], -x[1], x[0]))
        vistos = len(arquivos & set().union(*provas.values()) if provas else ())
        estado = "SEM REGISTRO" if not arquivos else "certa" if any(c for *_, c in passou) else "sem placar" if passou else "GERAL" if arquivos & comum else "NENHUMA"
        out.append({"mod": mod, "comp": comp, "nome": nome, "arquivos": len(arquivos), "vistos": vistos, "provas": passou, "estado": estado})
    return out


def motivo(motivos, x, certas={}):  # noqa: B006 (so leitura)
    """o motivo escrito, ou None. {"prova": nome, "porque": texto} aponta uma prova que olha o componente sem abrir arquivo so dele: so vale enquanto ela tiver saida 0 no placar"""
    c = f"{x['mod']}:{x['comp']}"
    v = motivos.get(c) or next((v for k, v in motivos.items() if "*" in k and fnmatch.fnmatchcase(c, k)), None)
    if isinstance(v, dict):
        return f"**{v['prova']}**: {v['porque']}" if certas.get(v["prova"]) else None
    return v


def nome_legivel(t):
    """o WeiDU.log mistura duas codificacoes; o que veio em UTF-8 lido como Windows volta ao certo"""
    try:
        return t.encode("cp1252").decode("utf-8")
    except UnicodeError:
        return t


def componentes(jogo):
    out, pastas = [], {}
    for m in re.finditer(r"^~([^~]+)~ #\d+ #(\d+) // (.*)$", mm.decodificar((jogo / "WeiDU.log").read_bytes()), re.M):
        tp2, n, nome = m[1], int(m[2]), nome_legivel(re.sub(r": [^:]*$", "", m[3].strip()))
        if tp2 not in pastas:
            pastas[tp2] = mm.pasta_do_registro(jogo, tp2)
        p = pastas[tp2] and next((x for x in pastas[tp2].iterdir() if x.name == str(n)), None)
        out.append((tp2.replace("\\", "/").split("/")[0].upper(), n, nome, mm.tocados(p, n) if p else set()))
    return out


def texto(z, motivos, provas, certas={}):  # noqa: B006 (so leitura)
    t = ["# Cada componente e a prova que passou por ele (P168)", "",
         "Gerado por `ferramentas/cobertura_componentes.py`; não editar à mão. Motivos em `docs/componentes-motivos.json`.",
         f"{len(z)} componentes, {len(provas)} provas medidas. Prova em **negrito** tem saída 0 no placar; o número é quantos arquivos do componente o jogo abriu nela.", "",
         "| Mod | Comp. | Nome | Arquivos | Abertos | Provas | Resultado |", "|---|---|---|---|---|---|---|"]
    for x in z:
        ps = ", ".join((f"**{p}**" if c else p) + f" ({n})" for p, n, c in x["provas"][:4]) + (f" e mais {len(x['provas']) - 4}" if len(x["provas"]) > 4 else "")
        t.append(f"| {x['mod']} | {x['comp']} | {x['nome'][:70].replace('|', '/')} | {x['arquivos']} | {x['vistos']} | {ps or '-'} | {x['estado'] if x['estado'] == 'certa' else motivo(motivos, x, certas) or x['estado']} |")
    return "\n".join(t) + "\n"


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("jogo", type=Path)
    a.add_argument("--abertos", type=Path, required=True)
    a.add_argument("--placar", type=Path, action="append", help="pasta com NOME-DA-PROVA.saida; pode repetir. Sem isto: o portao final e as provas de estresse")
    a.add_argument("--motivos", type=Path, default=Path(__file__).resolve().parent.parent / "docs/componentes-motivos.json")
    a.add_argument("--md", type=Path)
    a.add_argument("--conferir", action="store_true")
    a = a.parse_args(argv)
    provas, motivos = abertos(a.abertos), json.loads(a.motivos.read_text(encoding="utf-8")) if a.motivos.exists() else {}
    certas = placar(*(a.placar or [Path.home() / ".cache" / x for x in ("eet-final", "eet-p168/placar")]))
    z = cruzar(componentes(a.jogo), provas, certas)
    aberto = [x for x in z if x["estado"] != "certa" and not motivo(motivos, x, certas)]
    print(f"{len(z)} componentes, {len(provas)} provas medidas:", dict(collections.Counter(x["estado"] for x in z)), f"; {len(aberto)} sem prova certa e sem motivo")
    print(*(f"  {x['estado']}: {x['mod']} #{x['comp']} {x['nome'][:70]} ({x['arquivos']} arquivos)" for x in aberto[:60]), sep="\n")
    if a.md:
        a.md.write_text(texto(z, motivos, provas, certas), encoding="utf-8")
    return int(a.conferir and bool(aberto))


if __name__ == "__main__":
    sys.exit(main())
