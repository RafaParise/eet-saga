import re
import struct

import provar_desarme_jogos as j

BOM = ["nada - 1 2", "acerta Shelf 1 34 10", "fim Shelf 1 1 34", "nada Shelf 3 3 4", "resistiu Shelf 3 3 8", "desfez Shelf 3 15 8"]


def test_quatro_provas_por_area_e_cada_falta_aparece():
    assert j.comparar("ar2207", {"Shelf 1": 0, "Shelf 3": 0}, BOM) == []
    assert len(j.comparar("ar2207", {"Shelf 1": 1, "Shelf 3": 1}, BOM)) == 2
    assert len(j.comparar("ar2207", {"Shelf 1": 1, "Shelf 3": 1}, [])) == 4
    assert j.comparar("ar2207", {}, BOM)[0].startswith("SEM PROVA")


def test_passos_seguem_as_fases():
    c = (10, 10, 20, 20)
    n = len(j.fases("ar2207", c, c)) * len(j.AREAS)
    f = [int(x) for x in re.findall(r"fase\.(\d+)", " ".join(j.passos(list(j.AREAS))))]
    assert f == sorted(f) and f[-1] == n + 1 and len([x for x in j.passos(list(j.AREAS)) if x.startswith("saves:")]) == len(j.AREAS)


def test_escudo_tem_um_efeito_por_protecao():
    s = j.escudo()
    assert struct.unpack_from("<H", s, 0x72 + 0x1E)[0] == 2 + len(j.PRENDE) and len(s) == 0x9A + 0x30 * (2 + len(j.PRENDE))
    efeitos = [struct.unpack_from("<H", s, 0x9A + 0x30 * i)[0] for i in range(2 + len(j.PRENDE))]
    contra = [struct.unpack_from("<i", s, 0x9A + 0x30 * i + 8)[0] for i in range(2, 2 + len(j.PRENDE))]
    assert s[0x9A + 0x30 + 0x14:0x9A + 0x30 + 0x1C] == b"SPPR205\0"
    assert efeitos == [208, 321] + [101] * len(j.PRENDE) and contra == list(j.PRENDE)


def test_corte_com_armadilha_revelada_de_fabrica():
    vale = ["acerta Container 1 34 10", "fim Container 1 -1 34", "nada - 2190 1071", "nada Container 12 507 1052", "desfez Container 12 6 8"]
    assert j.cortar(["ar2207", "id6006"], BOM + vale) == [BOM, vale]
    assert j.cortar(["id6006", "ar2207"], vale + BOM) == [vale, BOM]
    assert j.comparar("id6006", {"Container 1": 0, "Container 12": 0}, vale) == []
    assert j.cortar(["ar2207", "id6006"], BOM)[1] == []
