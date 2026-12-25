#!/usr/bin/env python3
"""provar_louro.py [JOGO] - P126: instala o louro_sune.tph com o WeiDU num jogo em miniatura. So le o JOGO.
Confere: so as duas letras mudam, ficam iguais ao IWD1 comprado, reinstalar nao muda, desinstalar devolve o byte. Saida 0 = certo."""
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

E = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)"
sys.path.insert(0, str(E / "ferramentas"))
from chave_jogo import K  # noqa: E402


def item(raiz):
    k = K(Path(raiz))
    if not (Path(raiz) / "override").is_dir():
        k.ov = {}
    return k.pega("HELMSUN", 0x3ED)


def main():
    jogo = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "Jogos/_prova-final-pclx").resolve()
    antes, original = item(jogo), item(E / "Icewind Dale Enhanced Edition")
    with tempfile.TemporaryDirectory(prefix="louro-") as tmp:
        m = Path(tmp)
        for x in ("override", "louro", "lang/pt_BR", "lang/en_US"):
            (m / x).mkdir(parents=True)
        for x in ("chitin.key", "data"):
            (m / x).symlink_to(jogo / x)
        for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
            if (jogo / x).exists():
                shutil.copy(jogo / x, m / x)
        shutil.copy(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")  # sem o ingles o WeiDU nao aceita o pt_BR
        alvo = m / "override/helmsun.itm"
        alvo.write_bytes(antes)
        (m / "louro/louro.tp2").write_text("BACKUP ~louro/backup~\nAUTHOR ~univo~\nBEGIN ~louro~\n" + Path(__file__).with_name("louro_sune.tph").read_text(encoding="utf-8"), encoding="utf-8")

        def weidu(modo, certo):
            r = subprocess.run([str(jogo / "weidu"), "louro/louro.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"], cwd=m, capture_output=True, text=True, errors="replace", timeout=60, stdin=subprocess.DEVNULL)
            if certo not in r.stdout:
                sys.exit("weidu: " + r.stdout[-1500:])
            return next(p for p in (m / "override").iterdir() if p.name.lower() == "helmsun.itm").read_bytes()
        um = weidu("--force-install", "SUCCESSFULLY INSTALLED")
        dois = weidu("--force-install", "SUCCESSFULLY INSTALLED")
        fim = weidu("--force-uninstall", "SUCCESSFULLY REMOVED")
    provas = {"so as duas letras mudam": um == antes[:0x22] + b"JB" + antes[0x24:], "letras do IWD1 comprado": um[0x22:0x24] == original[0x22:0x24], "reinstalar nao muda": dois == um, "desinstalar devolve": fim == antes}
    print(*(f"{'certo' if v else 'ERRADO'}: {n}" for n, v in provas.items()), sep="\n")
    return int(not all(provas.values()))


if __name__ == "__main__":
    sys.exit(main())
