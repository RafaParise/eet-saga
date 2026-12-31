#!/usr/bin/env python3
"""conferir_textos_luth.py - P290 a P293: os textos do Luth que o Rafael aprovou estão na cópia montada, cada página no lugar dela do livro? (parise-linux, 30/12/2026)

Os testes do univo_vidente conferem o pacote; este confere o JOGO, depois de montado: o número que o override/m_uvlivp.lua dá a cada página, o texto que o dialog.tlk
tem nesse número, e o caso e o papel aprovados (FALAS-LUTH.md, seções 11 e 12). Também cobra as narrações da seção 12 (matar o Luth) e as falas novas da seção 13.
Só lê, por Python. O WeiDU não entra: ele regrava o weidu.conf da cópia dos outros.
Uso: python3 conferir_textos_luth.py JOGO      0 = tudo certo; 1 = falta ou difere, com a lista; 2 = o Luth não está neste jogo
"""
import re
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI / "univo_vidente")]
from gerar_itens_iwd2 import ler_tlk  # noqa: E402


def do_livro(lua):
    """{número: papel sem espaços} das páginas do mago"""
    parte = lua.split("-- univo_vidente", 1)
    return {int(n): p.replace(" ", "") for n, p in re.findall(r"uvLivroPaginas\[(\d+)\] = \{([^}]*)\}", parte[1])} if len(parte) == 2 else {}


def paginas(livro, tlk, textos, papeis, junto):
    """(erros, casos achados)"""
    erros, vistos = [], set()
    for n, papel in sorted(livro.items()):
        t = junto(tlk[n]) if n < len(tlk) else ""
        casos = {c for c, ts in textos.items() if t in ts}
        if not casos:
            erros.append(f"página {n}: o texto não é nenhuma das aprovadas: {t[:70]!r}")
        elif not (certos := {c for c in casos if papeis.get(c) == papel}):
            erros.append(f"página {n}, caso {' '.join(sorted(casos))}: está como {{{papel}}}, a tabela pede {' / '.join(sorted({papeis.get(c, '?') for c in casos}))}")
        else:
            vistos |= certos
    return erros + [f"caso {c}: a página aprovada não está no livro" for c in sorted(set(textos) - vistos)], vistos


def falas_aprovadas(doc):
    """{onde: texto} das narrações da seção 12 e das falas novas da seção 13, sem as respostas do jogador"""
    s12 = doc.split("\n## 12.")[1].split("\n## 13.")[0].split("### Narrações novas")[1].split("\n### ")[0]
    s13 = doc.split("\n## 13.")[1].split("\n## 14.")[0]
    out = {f"12 {m[1]}": m[2] for m in re.finditer(r"(?m)^- \*\*\(([^*]+)\)\*\* (.+)$", s12)}
    return out | {f"13 {m[1]}": m[2] for m in re.finditer(r"(?m)^- \*\*([^*]*(?:nov[ao]|troca)[^*]*):\*\* (.+)$", s13)}


def main(argv):
    if len(argv) != 1 or not (jogo := Path(argv[0]).expanduser()).joinpath("chitin.key").is_file():
        print(__doc__)
        return 2
    lua = jogo / "override/m_uvlivp.lua"
    livro = do_livro(lua.read_text(encoding="utf-8", errors="replace")) if lua.is_file() else {}
    if not livro:
        print("o Luth não está neste jogo (sem páginas do univo_vidente no m_uvlivp.lua)")
        return 2
    from test_paginas import FALAS, aprovado, junto
    textos, papeis = aprovado()
    falas = falas_aprovadas(FALAS.read_text(encoding="utf-8"))
    if len(textos) < 20 or len(falas) < 5:
        print(f"li só {len(textos)} páginas e {len(falas)} falas do documento: o formato dele mudou, nada foi conferido")
        return 2
    s = 0
    for f in sorted((jogo / "lang/pt_BR").glob("dialog*.tlk")):
        tlk = ler_tlk(f)
        erros, vistos = paginas(livro, tlk, textos, papeis, junto)
        tem = "\n".join(junto(t) for t in tlk)
        faltam = [k for k, t in falas.items() if junto(t) not in tem]
        erros += [f"fala {k}: não está no jogo: {junto(falas[k])[:70]!r}" for k in faltam]
        print(f"{f.name}: {len(livro)} páginas no livro, {len(vistos)} de {len(textos)} casos certos; {len(falas) - len(faltam)} de {len(falas)} falas das seções 12 e 13")
        for e in erros:
            print("  ERRADO:", e)
        s |= bool(erros)
    return s


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
