"""Lê CADA arquivo de uma pasta até o fim e grava um manifesto (tamanho e SHA-256 por arquivo). Só lê a pasta.
Acusa: erro de leitura, arquivo com tamanho > 0 todo de zeros (sintoma de cópia interrompida) e sobra de cópia (.part).
Uso:
  python3 ferramentas/conferir_pasta.py PASTA --manifesto ARQ            lê tudo e grava o manifesto
  python3 ferramentas/conferir_pasta.py PASTA --comparar ARQ             lê tudo e compara com um manifesto de antes
  python3 ferramentas/conferir_pasta.py PASTA --comparar ARQ --prefixo P compara só a parte do manifesto que começa em P/
Sai 1 se achou problema ou diferença. Testes: ferramentas/test_conferir_pasta.py.
Uso típico: antes de mover (manifesto), depois de mover (comparar). 19/12/2026: a ida ao SSD Kodak não teve manifesto de antes."""
import argparse
import hashlib
import os
import sys
from pathlib import Path

BLOCO = 4 * 1024 * 1024


def ler(caminho):
    """(tamanho, sha256, todo_zero) lendo o arquivo inteiro."""
    h = hashlib.sha256()
    tam, algum = 0, False
    with open(caminho, "rb") as f:
        while bloco := f.read(BLOCO):
            h.update(bloco)
            tam += len(bloco)
            algum = algum or bloco.count(0) != len(bloco)
    return tam, h.hexdigest(), tam > 0 and not algum


def varrer(pasta, ignorar=()):
    """{caminho relativo: (tamanho, sha256)} e a lista de problemas [(tipo, caminho, detalhe)]."""
    pasta = Path(pasta)
    tabela, problemas = {}, []
    for raiz, dirs, nomes in os.walk(pasta):
        dirs[:] = sorted(d for d in dirs if d not in ignorar)
        for nome in sorted(nomes):
            p = Path(raiz) / nome
            rel = p.relative_to(pasta).as_posix()
            if p.is_symlink():
                continue
            if nome.endswith(".part"):
                problemas.append(("SOBRA", rel, "arquivo .part de cópia interrompida"))
            try:
                tam, soma, zero = ler(p)
            except OSError as e:
                problemas.append(("ILEGIVEL", rel, str(e)))
                continue
            if tam != p.stat().st_size:
                problemas.append(("TAMANHO", rel, f"li {tam}, o disco diz {p.stat().st_size}"))
            if zero:
                problemas.append(("ZERADO", rel, f"{tam} bytes, todos zero"))
            tabela[rel] = (tam, soma)
    return tabela, problemas


def gravar(tabela, arquivo):
    with open(arquivo, "w", encoding="utf-8") as f:
        for rel in sorted(tabela):
            tam, soma = tabela[rel]
            f.write(f"{soma}  {tam}  {rel}\n")


def ler_manifesto(arquivo, prefixo=""):
    tabela = {}
    for linha in Path(arquivo).read_text(encoding="utf-8").splitlines():
        soma, tam, rel = linha.split("  ", 2)
        if prefixo:
            if not rel.startswith(prefixo + "/"):
                continue
            rel = rel[len(prefixo) + 1:]
        tabela[rel] = (int(tam), soma)
    return tabela


def comparar(antes, agora):
    """Diferenças [(tipo, caminho)]: FALTA (estava antes), NOVO (só agora), MUDOU (tamanho ou soma)."""
    dif = [("FALTA", r) for r in sorted(antes.keys() - agora.keys())]
    dif += [("NOVO", r) for r in sorted(agora.keys() - antes.keys())]
    dif += [("MUDOU", r) for r in sorted(antes.keys() & agora.keys()) if antes[r] != agora[r]]
    return dif


def principal(argv):
    ap = argparse.ArgumentParser(prog="conferir_pasta.py")
    ap.add_argument("pasta")
    ap.add_argument("--manifesto")
    ap.add_argument("--comparar")
    ap.add_argument("--prefixo", default="")
    ap.add_argument("--ignorar", action="append", default=[], help="nome de subpasta a pular (repete)")
    a = ap.parse_args(argv)
    tabela, problemas = varrer(a.pasta, tuple(a.ignorar))
    total = sum(t for t, _ in tabela.values())
    print(f"{len(tabela)} arquivos lidos até o fim, {total / 1e9:.2f} GB, "
          f"{sum(1 for t, _ in tabela.values() if t == 0)} de 0 byte, {len(problemas)} problema(s)")
    for tipo, rel, det in problemas:
        print(f"  {tipo:8} {rel}: {det}")
    if a.manifesto:
        gravar(tabela, a.manifesto)
        print(f"manifesto: {a.manifesto}")
    dif = []
    if a.comparar:
        dif = comparar(ler_manifesto(a.comparar, a.prefixo), tabela)
        print(f"comparado com {a.comparar}: {len(dif)} diferença(s)")
        for tipo, rel in dif[:200]:
            print(f"  {tipo:6} {rel}")
    return 1 if problemas or dif else 0


if __name__ == "__main__":
    sys.exit(principal(sys.argv[1:]))
