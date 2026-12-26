"""Testes da régua do provar_pintura_bolsa.py: o lugar da vaga na foto e o limiar."""
from pathlib import Path

import numpy as np
import provar_pintura_bolsa as x
from PIL import Image


def test_a_vaga_segue_a_escala_da_tela(tmp_path):
    (tmp_path / "override").mkdir()
    (tmp_path / "override/ui.menu").write_text("""name 'INVENTORY'
	slot { name "s" area 321 383 46 46 bam UI2SLOT slotinfo "characters[id].equipment.group0" }""")
    assert [round(v) for v in x.vagas(tmp_path)["group0"]] == [461, 359]  # medido na foto de 1280x720


def test_o_recorte_traz_a_vaga_inteira_no_tamanho_da_mascara(tmp_path):
    im = Image.new("RGB", (100, 100))
    im.paste((200, 0, 0), (10, 10, 10 + 43, 10 + 43))
    im.save(tmp_path / "f.png")
    r = x.recorte(tmp_path / "f.png", (10, 10))
    assert r.shape == (46, 46, 3) and (r[1:44, 1:44, 0] > 190).all()


def test_o_inventario_se_abre_pelo_motor_e_a_foto_do_mapa_nao_conta():
    b = type("B", (), {"d": {"A": {"orig": {0: 1}}}, "item": {"X": "A", "Y": "A"}})()
    t = " ".join(c for _, c in x.fases_tinta(b, (["X"], ["Y"])))
    assert "SelectEngine(inventoryScreen)" in t and "Infinity_ActivateInventory" not in t and "fora do inventario" in t


def test_tinta_escura_conta_como_mudanca():
    assert np.abs(np.array([97, 84, 77]) - np.array([79, 84, 57])).max() > x.MUDOU
