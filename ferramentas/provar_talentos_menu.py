#!/usr/bin/env python3
"""provar_talentos_menu.py JOGO - P89: a parte da tela do talentos.tph com o WeiDU, num jogo em miniatura (JOGO so e lido; precisa ter a interface do Icewind Dale 2 instalada).

Tres telas: a escura (a guardada pelo iwd2_ui), a do Icewind Dale 2 sem a janela e a mesma ja com ela. Em todas: um botao na ficha, um relogio na barra da esquerda, uma janela, a certa;
reinstalar nao soma e desinstalar devolve byte a byte. Saida 0 = certo.
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import iwd2_menus
import iwd2_talentos as it


def troca(s, nome, novo):
    p = re.search(rf"^[ \t]*name[ \t]+['\"]{nome}['\"]", s, re.M)
    if not p:
        return s + novo
    return s[:s.rindex("\nmenu", 0, p.start()) + 1] + novo + s[s.index("\n}", p.start()) + 2:]


def telas(jogo):
    ler = lambda p: p.read_text(encoding="utf-8", errors="surrogateescape")  # noqa: E731
    pedra = ler(next(x for x in (jogo / "override").iterdir() if x.name.lower() == "ui.menu"))
    menus = iwd2_menus.menus()
    ficha = menus["CHARACTER"]
    sem = troca(pedra, "UV_TALENTOS", "")
    sem = troca(sem, "CHARACTER", ficha[ficha.index("menu\n{"):])
    return {"escura": (ler(jogo / "iwd2_ui/backup/0/ui.menu"), "GUIJRNL"), "pedra": (sem, "UI2CGLIS"), "pedra com a janela": (troca(sem, "UV_TALENTOS", "\n" + menus["UV_TALENTOS"]), "UI2CGLIS")}


def provar(jogo, menu, arte):
    t = (it.LIB / "talentos.tph").read_text(encoding="utf-8")
    t = t[t.index("COPY_EXISTING ~ui.menu~"):]
    with tempfile.TemporaryDirectory(prefix="talentos-menu-", dir=Path.home() / ".cache") as pasta:
        m = Path(pasta)
        for x in ("override", "univo_eet/lib", "lang/pt_BR", "lang/en_US"):
            (m / x).mkdir(parents=True)
        for x in ("chitin.key", "data"):
            (m / x).symlink_to(jogo / x)
        for x in ("dialog.tlk", "lang/pt_BR/dialog.tlk", "engine.lua", "weidu.conf"):
            if (jogo / x).exists():
                shutil.copy(jogo / x, m / x)
        shutil.copy(jogo / "dialog.tlk", m / "lang/en_US/dialog.tlk")
        ui = m / "override/ui.menu"
        ui.write_text(menu, encoding="utf-8", errors="surrogateescape")
        antes = ui.read_bytes()
        for n, f in it.ARQUIVOS.items():
            (m / "univo_eet/lib" / n).write_text(f(), encoding="utf-8")
        (m / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~univo~\nBEGIN ~t~\n" + t, encoding="utf-8")

        def weidu(modo, certo):
            r = subprocess.run([str(jogo / "weidu"), "univo_eet/univo_eet.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                               cwd=m, capture_output=True, text=True, errors="replace", timeout=60, stdin=subprocess.DEVNULL)
            if certo not in r.stdout:
                raise SystemExit("weidu: " + r.stdout[-900:])
            return ui.read_bytes()
        um, dois = weidu("--force-install", "SUCCESSFULLY INSTALLED"), weidu("--force-install", "SUCCESSFULLY INSTALLED")
        s = um.decode("utf-8", "surrogateescape")
        dentro = lambda nome: s[s.index(f"name '{nome}'"):s.index("\n}", s.index(f"name '{nome}'"))]  # noqa: E731
        return {"um botao na ficha": dentro("CHARACTER").count("Infinity_PushMenu('UV_TALENTOS')") == 1, "um relogio, na barra": s.count("uvAparTick and uvAparTick()") == dentro("LEFT_SIDEBAR").count("uvAparTick and uvAparTick()") == 1,
                "uma janela, a certa": s.count("name 'UV_TALENTOS'") == 1 and arte in dentro("UV_TALENTOS"), "reinstalar nao soma": um == dois, "desinstalar devolve": weidu("--force-uninstall", "SUCCESSFULLY REMOVED") == antes}


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    jogo, ruim = Path(argv[0]).resolve(), 0
    for nome, (menu, arte) in telas(jogo).items():
        for diz, ok in provar(jogo, menu, arte).items():
            print("ok" if ok else "ERRADO", nome, "|", diz)
            ruim |= not ok
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
