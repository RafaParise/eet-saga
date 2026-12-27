import importlib.util
import sys
from pathlib import Path

import guardas_das_fadas as g
import pytest
from lojas_itens import Leitor

JOGO, ENTREGA = Path.home() / "Jogos/_prova-pccand", Path.home() / "Projetos/univo-core/entregas-eet"
TPH = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/encanto_das_fadas.tph"


def test_a_lista_entra_no_lugar_da_varredura_e_so_nela():
    t = TPH.read_text(encoding="utf-8")
    n = g.trocar(t, ["a.spl", "b.itm"])
    assert g.VARRE not in n and n.replace("COPY_EXISTING\n  ~a.spl~ ~override~\n  ~b.itm~ ~override~", g.VARRE) == t
    with pytest.raises(SystemExit):
        g.trocar(t, [])
    with pytest.raises(SystemExit):
        g.trocar(t.replace("GLOB", ""), ["a.spl"])


@pytest.mark.skipif(not (JOGO / "chitin.key").exists() or not (ENTREGA / "test_encanto_das_fadas.py").exists(), reason="precisa do jogo")
def test_toda_guarda_conhecida_esta_na_lista():
    sys.path.insert(0, str(ENTREGA))
    s = importlib.util.spec_from_file_location("t_fadas", ENTREGA / "test_encanto_das_fadas.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    achados = set(g.achar(Leitor(JOGO)))
    assert set(m.GUARDAS) <= achados and not {x for x in achados if g.FORA.match(x[:-4])}
