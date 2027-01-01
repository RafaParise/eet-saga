#!/usr/bin/env python3
"""textos_da_base.py BASE COPIA [--ate N] [--voltar 1,2,3 --aplicar] - o que mudou de texto entre a montagem auditada (BASE) e a nova (COPIA), posicao por posicao.

Repor componente de baixo da pilha pode devolver descricao em ingles ou sem o remendo de outro componente (28/12: 10 kits do 970). So compara as posicoes de antes dos nossos mods (--ate 306370).
Sem --voltar: lista (saida 1 se houver diferenca; "ingles" vem primeiro). --sem-os-de-cima: compara com o texto que a BASE tinha logo depois do 970, antes do 975 em diante (o WeiDU guarda, em UNSETSTR.N.TEXT, o texto que cada componente achou). E o que serve para retomar uma montagem parada nesse ponto.
--voltar POSICOES|todas|ingles --aplicar: escreve nelas o texto da BASE, no dialog.tlk e no dialogf.tlk; so numa _prova-*.
"""
import argparse
import difflib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import consertar_tlk_eet as C  # noqa: E402


def texto(e):
    b = e[-1] if isinstance(e, (tuple, list)) else e
    return b.decode("utf-8", "replace") if isinstance(b, bytes) else str(b)


def ingles(t):
    return bool(re.search(r"\b(the|and|with|you|of)\b", t)) and not re.search(r"\b(que|uma?|dos?|para|com)\b", t)


def sobrou_ingles(t):
    """texto em ingles mesmo com nome proprio ja em portugues no meio ("wyverns infest the caves of Olho do Dragao"): 46 do Icewind Dale 2 na montagem do zero de 01/01/2027, que o ingles() nao via"""
    en = len(re.findall(r"\b(the|and|of|with|your|you|is|this|was|STATISTICS|Weight|Damage)\b", t))
    return en >= 3 and en > 2 * len(re.findall(r"\b(de|que|uma?|do|da|para|com|não|você|os|as|em)\b", t))


def norma(t):
    return re.sub(r"\s+", " ", t).strip()


def antes_dos_de_cima(base):
    """{posicao: (texto, texto feminino)} do primeiro componente do 975 em diante que mexeu nela"""
    out = {}
    for n in re.findall(r"(?mi)^~univo_eet/univo_eet\.tp2~ #0 #(\d+)", (base / "WeiDU.log").read_text(encoding="utf-8", errors="replace")):
        q = base / f"univo_eet/backup/{n}/UNSETSTR.{n}.TEXT"
        if int(n) < 975 or not q.exists():
            continue
        s = q.read_text(encoding="utf-8", errors="surrogateescape")
        achados = re.findall(r"(?ms)^#(\d+) ~~~~~(.*?)~~~~~ \[[^\]]*\](?: ~~~~~(.*?)~~~~~ \[[^\]]*\])?", s)
        if len(achados) != len(re.findall(r"(?m)^#\d+ ~~~~~", s)):
            raise ValueError(f"{q}: formato novo")
        for i, m, f in achados:
            out.setdefault(int(i), (m, f or m))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("base", type=Path); ap.add_argument("copia", type=Path)
    ap.add_argument("--ate", type=int, default=306370); ap.add_argument("--voltar"); ap.add_argument("--sem-os-de-cima", action="store_true"); ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    if a.aplicar and not a.copia.resolve().name.startswith("_prova-"):
        print("so numa copia _prova-*"); return 2
    total = 0
    cima = antes_dos_de_cima(a.base) if a.sem_os_de_cima else {}
    for nome in ("dialog.tlk", "dialogf.tlk"):
        _, b = C.ler(a.base / "lang/pt_BR" / nome); lingua, c = C.ler(a.copia / "lang/pt_BR" / nome)
        for i, par in cima.items():
            if i < len(b):
                b[i] = (b[i][0], par[nome == "dialogf.tlk"].encode("utf-8", "surrogateescape"))
        dif = [i for i in range(min(a.ate, len(b), len(c))) if norma(texto(b[i])) != norma(texto(c[i]))]
        if a.voltar:
            quais = dif if a.voltar == "todas" else [i for i in dif if sobrou_ingles(texto(c[i])) and not sobrou_ingles(texto(b[i]))] if a.voltar == "ingles" else [i for i in map(int, a.voltar.split(",")) if i in set(dif)]
            for i in quais:
                c[i] = b[i]
            print(nome, len(quais), "voltam ao texto da base")
            if a.aplicar and quais:
                C.gravar(a.copia / "lang/pt_BR" / nome, lingua, c)
            continue
        total += len(dif); print(f"{nome}: {len(dif)} diferentes")
        for i in sorted(dif, key=lambda i: (not ingles(texto(c[i])), i)) if nome == "dialog.tlk" else []:
            L = [x for x in difflib.unified_diff(texto(b[i]).splitlines(), texto(c[i]).splitlines(), lineterm="", n=0) if x[0] in "+-" and x[:3] not in ("+++", "---")]
            print(i, "INGLES" if ingles(texto(c[i])) else "", " | ".join(x[:90] for x in L[:4]))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
