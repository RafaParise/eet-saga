#!/usr/bin/env python3
"""interface_escondida.py - em que roteiros a interface está escondida quando uma conversa abre? (P82; pc-linux, 26/12/2026)

O motor anota uma dívida quando uma conversa abre com a interface escondida, e só a desconta se ela fecha fora de cena (lido e medido pelo univo-core, 26/12). A sobra some com a interface na
conversa ou despausa seguinte. Aqui cada HideGUI é seguido, no mesmo bloco e nas cenas que o bloco chama, até o UnhideGUI.
  CONVERSA  abre conversa com ela escondida: a trava pode nascer aqui
  ABERTO    o caminho acaba com ela escondida, sem conversa: outro bloco ou roteiro continua (o ID1006 é assim); olhar à mão
  certo     devolve antes de qualquer conversa
Limite: não segue o que outro bloco da mesma área faz depois, nem conversa puxada por personagem; "certo" vale para o caminho lido.
Uso: python3 interface_escondida.py JOGO [--so CONVERSA,ABERTO]     ~10 s, só lê. Saída 0 sempre que leu tudo
"""
import argparse
import re
import sys
from pathlib import Path

import roteiro_consertado as rc

sys.path.insert(0, str(Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"))
FALA = re.compile(r"(?i)\b(StartDialog\w*|Dialogue\w*|StartDialogue\w*|Interact|PlayerDialogue)\(")
CENA = re.compile(r'(?i)\bStartCutScene(?:Ex)?\("([^"]+)"')


def blocos(texto):
    """[[ação, ...]] de cada resposta de cada bloco"""
    out = []
    for b in re.split(r"(?m)^END\s*$", texto):
        if "THEN" in b:
            for r in re.split(r"RESPONSE #\d+", b.split("THEN", 1)[1])[1:]:
                out.append([re.sub(r"\s*//.*", "", x).strip() for x in r.splitlines() if x.strip() and not x.strip().startswith("//")])
    return out


def segue(acoes, textos, visto=()):
    """('certo'|'ABERTO'|'CONVERSA', por onde) a partir de um ponto com a interface escondida"""
    for a in acoes:
        if re.search(r"(?i)\bUnhideGUI\(", a):
            return "certo", ""
        if FALA.search(a):
            return "CONVERSA", a
        if (m := CENA.search(a)) and (c := m[1].lower()) not in visto and c in textos:
            fins = [segue(b, textos, (*visto, c)) for b in blocos(textos[c])]
            pior = next((f for q in ("CONVERSA", "ABERTO") for f in fins if f[0] == q), ("certo", ""))
            if pior[0] != "ABERTO":
                return pior[0], f"{c}: {pior[1]}" if pior[1] else ""
    return "ABERTO", ""


def casos(textos, nomes):
    """{(roteiro, resultado, por onde)}"""
    out = set()
    for n in nomes:
        for b in blocos(textos[n]):
            for i, a in enumerate(b):
                if re.search(r"(?i)\bHideGUI\(", a) and not re.search(r"(?i)\bUnhideGUI\(", a):
                    out.add((n, *segue(b[i + 1:], textos, (n,))))
    return out


def main(argv=None):
    from lojas_itens import Leitor
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--so", default="CONVERSA,ABERTO,certo")
    o = ap.parse_args(argv)
    x = Leitor(o.jogo)
    esconde = [n for n in x.nomes("bcs") if re.search(rb"\n286OB", x.ler(n, "bcs") or b"")]
    ler, textos = set(esconde), {}
    vazio = Path(__file__).with_name("test_interface_escondida.py").parent / ".vazio.tph"
    vazio.write_text("")
    try:
        while ler - set(textos):  # as cenas chamadas entram na leitura
            falta = sorted(ler - set(textos))
            textos |= {n: t for n, (_b, t) in rc.consertar(o.jogo, vazio, falta).items()}
            ler |= {c for n in falta for c in map(str.lower, CENA.findall(textos[n])) if x.ler(c, "bcs")}
    finally:
        vazio.unlink()
    r = casos(textos, esconde)
    for q in o.so.split(","):
        z = sorted(c for c in r if c[1] == q)
        print(f"== {q}: {len({c[0] for c in z})} roteiros", *(f"   {n}  {por}" for n, _q, por in z), sep="\n")
    falas = [n for n in x.nomes("dlg") if re.search(rb"(?i)(?<!un)hidegui\(", x.ler(n, "dlg") or b"")]
    print(f"{len(esconde)} roteiros escondem a interface; conversas que a escondem por ação própria: {falas or 'nenhuma'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
