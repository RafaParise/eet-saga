"""Testes da montagem da prova (nenhuma partida, nenhum arquivo de jogo)."""
import re

import provar_folha_p129 as f


def test_cada_item_vai_ao_lugar_dele_e_escudo_e_elmo_levam_espada():
    g = f.montar()
    de = f.copias()
    assert all(len(v) == 5 for v in g.values()) and len(de) == 20 == len(set(de.values())) and all(len(k) <= 8 for k in de)
    for caso, gente in g.items():
        t = " ".join(x for _, x in f.fases(gente, 100, 100))
        for *_x, itens, _pele in gente:
            r = itens[-1]
            lugar = re.search(rf'XEquipItem\("{r}",Myself,(\w+),', t)[1]
            assert lugar == ("SLOT_SHIELD" if "SHLD" in de[r] or de[r] == "REVENAN" else "SLOT_HELMET" if "HELM" in de[r] else "SLOT_WEAPON")
            assert (len(itens) == 2) == (lugar != "SLOT_WEAPON" or "BOW" in de[r]) and ("BOW" not in de[r] or itens[0] == "AROW01")


def test_pinta_todos_depois_das_fotos_da_cor_comum(monkeypatch):
    monkeypatch.setattr(f, "TINTA", {"P": 0x2E, "M": 3})
    ls = [x for _, x in f.fases(f.montar()["armas"], 100, 100)]
    pinta = [i for i, x in enumerate(ls) if "UVK" in x]
    assert len(pinta) == 10 and ls.index("uvLog('mapapintada')") > max(pinta) > min(pinta) > next(i for i, x in enumerate(ls) if "comum5" in x)
    assert any('"UVKP2E"' in x for x in ls) and any('"UVKM03"' in x for x in ls)


def test_toda_foto_pedida_tem_a_marca_que_a_dispara():
    ls = " ".join(x for _, x in f.fases(f.montar()["armas"], 100, 100))
    marcas = re.findall(r"log:UVREF\.(\w+)", f.passos())
    assert len(marcas) == 13 and all(f"uvLog('{m}')" in ls for m in marcas)
    assert re.findall(r"foto:([\w-]+)", f.passos()) == [v + n for v in ("comum", "pintada") for n in ("", "-1s", "1", "2", "3", "4", "5")]
