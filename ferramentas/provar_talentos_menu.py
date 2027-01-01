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

import entrega_esquecida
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


def no_weidu(jogo, menu, tph, arquivos):
    """(uma vez, duas vezes, desinstalado): o ui.menu depois de o WeiDU passar o trecho do `tph` que mexe nele. arquivos = {nome em lib/: texto} que o trecho le"""
    t = (it.LIB / tph).read_text(encoding="utf-8")
    t = t[t.index("ACTION_BASH_FOR" if "ACTION_BASH_FOR" in t else "COPY_EXISTING ~ui.menu~"):]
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
        for n, x in arquivos.items():
            f = m / ("" if "/" in n else "univo_eet/lib") / n  # com barra = a partir da raiz do jogo
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(x, encoding="utf-8")
        (m / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~univo~\nBEGIN ~t~\n" + t, encoding="utf-8")

        def weidu(modo, certo):
            r = subprocess.run([str(jogo / "weidu"), "univo_eet/univo_eet.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                               cwd=m, capture_output=True, text=True, errors="replace", timeout=60, stdin=subprocess.DEVNULL)
            if certo not in r.stdout:
                raise SystemExit("weidu: " + r.stdout[-900:])
            return ui.read_bytes()
        poe = ("--force-install", "SUCCESSFULLY INSTALLED")
        return weidu(*poe), weidu(*poe), weidu("--force-uninstall", "SUCCESSFULLY REMOVED")


def provar(jogo, menu, arte):
    um, dois, fora = no_weidu(jogo, menu, "talentos.tph", {n: f() for n, f in it.ARQUIVOS.items()})
    s = um.decode("utf-8", "surrogateescape")
    dentro = lambda nome: s[s.index(f"name '{nome}'"):s.index("\n}", s.index(f"name '{nome}'"))]  # noqa: E731
    return {"um botao na ficha": dentro("CHARACTER").count("Infinity_PushMenu('UV_TALENTOS')") == 1, "um relogio, na barra": s.count("uvAparTick and uvAparTick()") == dentro("LEFT_SIDEBAR").count("uvAparTick and uvAparTick()") == 1,
            "uma janela, a certa": s.count("name 'UV_TALENTOS'") == 1 and arte in dentro("UV_TALENTOS"), "reinstalar nao soma": um == dois, "desinstalar devolve": fora == menu.encode("utf-8", "surrogateescape")}


def provar_entrega(jogo, menu):
    um, dois, fora = no_weidu(jogo, menu, "entrega_esquecida.tph", {})
    s = um.decode("utf-8", "surrogateescape")
    diz = {"Continuar e Carregar esquecem a entrega do jogo de antes": not entrega_esquecida.no_menu(s),
           "por cima: por de novo nao soma": um == dois, "por cima: desinstalar devolve": fora == menu.encode("utf-8", "surrogateescape")}
    if "UI2FICHA" in menu:
        pasta = Path(__file__).resolve().parent.parent / "mods/iwd2_ui"
        de_novo, _, _ = no_weidu(jogo, s, pasta / "iwd2_ui.tp2", {f"iwd2_ui/menus/{x.name}": x.read_text(encoding="utf-8") for x in (pasta / "menus").glob("*.menu")})
        diz["a interface posta de novo por cima nao o desfaz"] = not entrega_esquecida.no_menu(de_novo.decode("utf-8", "surrogateescape"))
        diz["o Carregar fica igual ao do projeto"] = (Path(__file__).resolve().parent.parent / "mods/iwd2_ui/menus/LOAD.menu").read_text(encoding="utf-8").strip() in s
    return diz


def main(argv):
    if len(argv) != 1:
        sys.exit(__doc__)
    jogo, ruim = Path(argv[0]).resolve(), 0
    for nome, (menu, arte) in telas(jogo).items():
        for diz, ok in {**provar(jogo, menu, arte), **provar_entrega(jogo, menu)}.items():
            print("ok" if ok else "ERRADO", nome, "|", diz)
            ruim |= not ok
    return int(ruim)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
