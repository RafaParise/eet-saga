from PIL import Image

import provar_retratos_recrutaveis as q


def test_a_mesma_cena_em_duas_telas_nao_e_prova(tmp_path):
    f = {}
    for n, cor, linha in (("barra", 90, 0), ("salvar", 90, 3), ("ficha", 200, 0)):
        im = Image.new("RGB", (100, 100), (cor,) * 3)
        im.paste((255, 255, 255), (0, 0, 100, linha))
        f[n] = tmp_path / f"{n}.png"
        im.save(f[n])
    assert q.cobertas(f) == [("barra", "salvar")]


def test_a_equipe_nao_tem_quem_briga_ao_entrar():
    assert len(set(q.SEIS)) == 6 and not {"edwin", "neera"} <= {n.rstrip("0123456789") for n in q.SEIS}
