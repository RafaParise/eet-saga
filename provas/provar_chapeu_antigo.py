#!/usr/bin/env python3
"""provar_chapeu_antigo.py PASTA_DOS_BAM [JOGO] - P126: refaz a cobertura de bonecos da EET com os BAM do chapeu_antigo.py por cima do jogo. Só lê.
Saída 0 = nenhuma falta de MH nem de JC; 1 = sobrou alguma; 2 = uso errado"""
import contextlib
import io
import re
import sys
from pathlib import Path

FERR = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path[:0] = [str(FERR), str(Path.home() / "Projetos/univo-unificado/entregas-eet")]


def main():
    if len(sys.argv) < 2 or not Path(sys.argv[1]).is_dir():
        print(__doc__)
        return 2
    import cobertura_bonecos as c
    jogo = Path(sys.argv[2] if len(sys.argv) > 2 else Path.home() / "Jogos/_prova-iwd2ui").resolve()
    novos = {p.stem.upper(): p for p in Path(sys.argv[1]).glob("*.BAM")}
    pega, nomes = c.Jogo.pega, c.Jogo.nomes

    def conta(troca):
        c.Jogo.pega = lambda s, n, t, *a: troca[n.upper()].read_bytes() if t == c.BAM and n.upper() in troca else pega(s, n, t, *a)
        c.Jogo.nomes = lambda s, t: set(nomes(s, t)) | set(troca) if t == c.BAM else nomes(s, t)
        s = io.StringIO()
        with contextlib.redirect_stdout(s):
            c.main([str(jogo), "--ferramentas", str(FERR), "--originais", *(str(FERR.parent / x) for x in ("Baldur's Gate Enhanced Edition", "Baldur's Gate II Enhanced Edition", "Icewind Dale Enhanced Edition"))])
        t = s.getvalue()
        return (re.findall(r"Sem motivo: .*?;", t) or ["sem a linha 'Sem motivo'"])[0], [x for x in t.splitlines() if x.startswith("| FALTA")]
    (a, la), (b, lb) = conta({}), conta(novos)
    print(f"{len(novos)} BAM\nantes:  {a} ({len(la)} linhas)\ndepois: {b} ({len(lb)} linhas)", *(x[:150] for x in lb), sep="\n")
    return int(not novos or any(re.search(r"\bW\w\w(MH|JC)|\b(MH|JC)\b", x) for x in lb))


if __name__ == "__main__":
    sys.exit(main())
