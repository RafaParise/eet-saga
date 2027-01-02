"""Testes novos que detectam os estragos na ferramenta."""
import unittest
import cobertura_bonecos as c


class Falso:
    def __init__(self, r):
        self.r = r

    def nomes(self, t):
        return {n for (n, tipo), v in self.r.items() if tipo == t}

    def pega(self, n, t):
        return self.r[(n, t)]


def ini(altura, resref, esp="", velho=False, **k):
    return "\n".join(["[character_old]" if velho else "[character]", f"height_code={altura}", f"resref={resref}", "armor_max_code=1",
                      f"resref_armor_specific={esp}", *(f"{a}={b}" for a, b in k.items())])


def bam(ciclos, cheio=True, junto=False):
    import struct
    import zlib
    nf = 2
    b = b"BAM V1  " + struct.pack("<HBB3I", nf, len(ciclos), 0, 24, 0, 24 + 12 * nf + 4 * len(ciclos))
    b += struct.pack("<HHhhI", 20, 30, 0, 0, 0) + struct.pack("<HHhhI", 1, 1, 0, 0, 0)
    p, tab = 0, []
    for n in ciclos:
        b += struct.pack("<HH", abs(n), p)
        tab += [0 if n > 0 else 1] * abs(n)
        p += abs(n)
    b += struct.pack(f"<{len(tab)}H", *tab)
    return b"BAMCV1  " + struct.pack("<I", len(b)) + zlib.compress(b) if junto else b


class TestEstragoLinha158(unittest.TestCase):
    """Linha 158: 'and' virou 'or'. Com niveis==4 e esp vazio, o 'and' certo nao entra no if; o 'or' errado entra."""

    def test_niveis_4_sem_esp_nao_entra_no_if(self):
        # rr="C0MB", niveis=4, esp="" (vazio)
        # Correto (and): niveis==4 E esp E BAM -> esp vazio = False -> if NAO executa -> pre[3]="C0MB4"
        # Errado (or): niveis==4 OU (esp E BAM) -> niveis==4 = True -> if executa -> pre[3]="C0M4"
        r = {
            ("6000", c.INI): ini("WQL", "C0MB", armor_max_code=4).encode(),
            ("C0MB1G1", c.BAM): bam([4] * 9),
        }
        j = Falso(r)
        lista, _ = c.corpos(j)
        for item in lista:
            if item[1] == "novo" and item[2] == "WQL":
                # pre[3] deve ser "C0MB4" (do loop original), nao "C0M4" (que o bug produz)
                self.assertEqual(item[5][3], "C0MB4", "Estrago 1: com esp vazio, pre[3] deve ser C0MB4, nao C0M4")


class TestEstragoLinha160(unittest.TestCase):
    """Linha 160: 'or' virou 'and'. Com height_code_helmet vazio, o 'or' certo usa h; o 'and' errado deixa vazio."""

    def test_helmet_vazio_usa_altura_corpo(self):
        # height_code_helmet ausente -> v.get retorna "" -> "" or "WQL" = "WQL"
        # Mas "" and "WQL" = "" (falsy)
        r = {
            ("6000", c.INI): ini("WQL", "C0MB").encode(),
        }
        j = Falso(r)
        lista, _ = c.corpos(j)
        for item in lista:
            if item[1] == "novo" and item[2] == "WQL":
                # item[4] = height_code_helmet or h = "WQL" (correto)
                # item[4] = height_code_helmet and h = "" (errado)
                self.assertEqual(item[4], "WQL", "Estrago 2: altura do elmo deve ser WQL quando height_code_helmet ausente")


if __name__ == "__main__":
    unittest.main()
