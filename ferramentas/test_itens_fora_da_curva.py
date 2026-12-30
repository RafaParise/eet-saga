import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import itens_fora_da_curva as f  # noqa: E402


def item(n, ca, momento=1, **k):
    v = f.i.vazio()
    v["num"] = {"CA corte": ca}
    return {"arq": n, "nome": n, "lugar": "manto", "magico": True, "maldito": False, "momento": momento, "preco": 1, "peso": 1, "proibe": set(), "botoes": {}, "encanto": None, "classes": {"mago": v}, **k}


def test_quem_vence_muitos_e_so_ate_o_momento_dele():
    v = f.acima([item("fraco", 1), item("medio", 2), item("forte", 5), item("tardio", 9, momento=30), item("maldito", 9, maldito=True)])["manto"]
    por = {z[3]["arq"]: z[1:3] for z in v}
    assert por == {"tardio": (3, 3), "forte": (2, 2), "medio": (1, 2), "fraco": (0, 2)}
