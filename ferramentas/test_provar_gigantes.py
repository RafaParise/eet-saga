import json
from pathlib import Path

import provar_gigantes as g


def test_todo_gigante_aparece_ao_lado_de_um_comum():
    sim = set(json.loads((Path(g.__file__).resolve().parent.parent / "docs/itens-gigantes.json").read_text(encoding="utf-8"))["sim"])
    vistos = {i for gente in g.CASOS.values() for z in gente for i in z[3]}
    assert sim <= vistos
    for gente in g.CASOS.values():
        assert len(gente) == 5 and any(not sim & set(z[3]) for z in gente)
