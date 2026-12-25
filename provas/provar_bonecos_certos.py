#!/usr/bin/env python3
"""provar_bonecos_certos.py [JOGO] - P126: instala o bonecos_certos.tph no WeiDU, num jogo em miniatura, e refaz a cobertura de bonecos com o resultado. Só lê o jogo.
Saída 0 = os três remendos pegaram, a cobertura perdeu as faltas deles e desinstalar devolve tudo; 1 = não."""
import contextlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
FERR = Path.home() / "Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas"
sys.path[:0] = [str(FERR), str(Path.home() / "Projetos/univo-unificado/entregas-eet")]
import cobertura_bonecos as c  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

ALVO = {"5617": "ini", "5625": "ini", "z1stafws": "itm", "z1ax1hho": "itm"}


def main():
    jogo = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "Jogos/_prova-iwd2ui").resolve()
    j, l = c.Jogo(jogo, FERR), Leitor(jogo)
    antes = {n: j.pega(n.upper(), c.INI) if t == "ini" else l.ler(n, "itm") for n, t in ALVO.items()}
    with tempfile.TemporaryDirectory(prefix="bonecos-certos-") as tmp:
        m = Path(tmp)
        for x in ("override", "certos", "lang/pt_BR", "lang/en_US"):
            (m / x).mkdir(parents=True)
        for x in ("chitin.key", "data"):
            (m / x).symlink_to(jogo / x)
        for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
            shutil.copyfile(jogo / x, m / x)
        shutil.copyfile(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
        for n, b in antes.items():
            (m / f"override/{n}.{ALVO[n]}").write_bytes(b)
        shutil.copyfile(AQUI / "bonecos_certos.tph", m / "certos/bonecos_certos.tph")
        (m / "certos/certos.tp2").write_text("BACKUP ~certos/backup~\nAUTHOR ~univo~\nBEGIN ~bonecos certos~\nINCLUDE ~certos/bonecos_certos.tph~\n", encoding="utf-8")

        def weidu(modo, certo):
            r = subprocess.run([str(jogo / "weidu"), "certos/certos.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                               cwd=m, capture_output=True, text=True, errors="replace", timeout=100, stdin=subprocess.DEVNULL)
            if certo not in r.stdout:
                raise SystemExit(r.stdout[-1500:])
            return {n: (m / f"override/{n}.{t}").read_bytes() for n, t in ALVO.items()}
        d = weidu("--force-install", "SUCCESSFULLY INSTALLED")
        ruins = [n for n in ALVO if d[n] == antes[n]] + [f"{n}: tamanho" for n in ALVO if len(d[n]) != len(antes[n])]
        if weidu("--force-uninstall", "SUCCESSFULLY REMOVED") != antes:
            ruins.append("desinstalar não devolveu")
    pega = c.Jogo.pega

    def conta(troca):
        def novo(self, nome, tipo, *a):
            n = nome.lower()
            return troca[n] if n in troca and {"ini": c.INI, "itm": c.ITM}[ALVO[n]] == tipo else pega(self, nome, tipo, *a)
        c.Jogo.pega = novo
        s = io.StringIO()
        with contextlib.redirect_stdout(s):
            c.main([str(jogo), "--ferramentas", str(FERR), "--originais", *(str(FERR.parent / x) for x in ("Baldur's Gate Enhanced Edition", "Baldur's Gate II Enhanced Edition", "Icewind Dale Enhanced Edition"))])
        return re.search(r"Sem motivo: .*?;", s.getvalue())[0], [x[:70] for x in s.getvalue().splitlines() if x.startswith("| FALTA")]
    um, dois = conta({}), conta(d)
    print("antes:", um[0], "\ndepois:", dois[0], *dois[1], *("ERRO " + x for x in ruins), sep="\n")
    return int(bool(ruins) or any(x in " ".join(dois[1]) for x in ("WPH", "Z1STAFWS", "Z1AX1HHO")))


if __name__ == "__main__":
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    sys.exit(main())
