#!/usr/bin/env python3
"""Inventário de um WeiDU.log (só lê): mod, versão, quantos componentes e exemplos.

Uso: python3 ferramentas/inventario_weidu.py PASTA_DO_JOGO [--md]
Serve para comparar o BG:EE modificado (referência do gosto do Rafael) com a lista de
compatibilidade do EET. Nunca escreve na pasta do jogo.
"""
import re
import sys
from collections import OrderedDict
from pathlib import Path

LINHA = re.compile(r"^~(?P<tp2>[^~]+)~\s+#(?P<lang>\d+)\s+#(?P<comp>\d+)\s*(?://\s*(?P<nome>.*))?$")


def ler_log(texto):
    """Devolve OrderedDict mod -> {'versao', 'componentes': [(num, nome)], 'idioma'} na ordem de instalação."""
    mods = OrderedDict()
    for bruta in texto.splitlines():
        m = LINHA.match(bruta.strip())
        if not m:
            continue
        pasta = m["tp2"].replace("\\", "/").split("/")[0]
        chave = pasta.upper()
        nome = (m["nome"] or "").strip()
        versao = ""
        if ":" in nome:
            nome, versao = (p.strip() for p in nome.rsplit(":", 1))
        d = mods.setdefault(chave, {"pasta": pasta, "versao": versao, "idioma": m["lang"], "componentes": []})
        if versao and not d["versao"]:
            d["versao"] = versao
        d["componentes"].append((int(m["comp"]), nome))
    return mods


def decodificar(dados):
    """WeiDU grava no código de página do idioma (pt-BR = cp1252); tenta UTF-8 primeiro."""
    try:
        return dados.decode("utf-8")
    except UnicodeDecodeError:
        return dados.decode("cp1252", errors="replace")


def tabela_md(mods):
    linhas = ["| Ordem | Mod (pasta) | Versão | Componentes | Exemplos |", "|---|---|---|---|---|"]
    for i, d in enumerate(mods.values(), 1):
        ex = "; ".join(n for _, n in d["componentes"][:2])
        linhas.append(f"| {i} | {d['pasta']} | {d['versao'] or '?'} | {len(d['componentes'])} | {ex} |")
    return "\n".join(linhas)


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    pasta = Path(argv[0])
    log = next((p for p in (pasta / "WeiDU.log", pasta / "weidu.log") if p.is_file()), None)
    if log is None:
        print(f"sem WeiDU.log em {pasta}", file=sys.stderr)
        return 1
    mods = ler_log(decodificar(log.read_bytes()))
    if "--md" in argv:
        print(tabela_md(mods))
    else:
        for d in mods.values():
            print(f"{d['pasta']:24} {d['versao'] or '?':12} {len(d['componentes']):3} componentes")
    total = sum(len(d["componentes"]) for d in mods.values())
    print(f"\n{len(mods)} mods, {total} componentes", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
