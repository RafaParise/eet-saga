import threading
from pathlib import Path

import prova_rapida as p
import provar_reforma as r

MENU = "".join(f"menu\n{{\n{nome}\n\tlabel\n\t{{\n\t\tarea 1 2 3 4\n\t\ttext lua \"uvAparNome()\"\n\t}}\n}}\n" for nome in p.GANCHOS)


def test_limpo_tira_so_o_gancho_mesmo_posto_duas_vezes():
    uma = r.gancho(MENU, p.GANCHOS)
    assert uma != MENU and p.limpo(uma) == MENU == p.limpo(r.gancho(uma, p.GANCHOS)) == p.limpo(MENU)


def test_segunda_prova_espera_a_primeira(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    ordem, avisos = [], []

    def segunda():
        with p.tranca(Path("_prova-x"), lambda *a, **k: avisos.append(a)):
            ordem.append("segunda")
    with p.tranca(Path("_prova-x")):
        t = threading.Thread(target=segunda)
        t.start()
        t.join(0.3)
        ordem.append("primeira")
    t.join(5)
    assert ordem == ["primeira", "segunda"] and avisos
