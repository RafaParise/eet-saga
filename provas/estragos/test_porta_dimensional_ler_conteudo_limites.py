import unittest
import struct
import porta_dimensional as pd

class TestLerConteudoBugs(unittest.TestCase):
    """Testa os 4 estragos em ler_conteudo.

    Cada teste usa uma entrada binária que faz a linha certa e a linha
    estragada darem resultado diferente.
    """

    def make_d_gente(self, num=2):
        """Cria dados para o loop de 'gente' (linhas 48-53)."""
        d = bytearray(5000)
        # Header gente: p=0x54 (IH), offset 0x54
        struct.pack_into("<IH", d, 0x54, 0x100, num)
        for i in range(num):
            r = 0x100 + 272 * i  # linha certa: p + 272*i
            # x,y em r + 0x20
            struct.pack_into("<HH", d, r + 0x20, 0, 0)
            # nome em r
            d[r:r+5] = f"gen{i}".encode("latin1")
            # res(d[r + 0x80:r + 0x88]) - o que o bug altera (r+0x80 vs r-0x80)
            d[r + 0x80:r + 0x84] = f"txt{i}".encode("latin1")
        return d

    def make_d_tipo(self, num=2):
        """Cria dados para o teste de tipo (linha 65)."""
        d = bytearray(5000)
        struct.pack_into("<HI", d, 0x5A, num, 0x200)
        for i in range(num):
            r = 0x200 + 196 * i
            # tipo em r + 0x20
            struct.pack_into("<H", d, r + 0x20, 0)  # tipo 0 = gatilho
            # x1,y1,x2,y2 em r + 0x22
            struct.pack_into("<4H", d, r + 0x22, 0, 0, 10, 10)
            # nome em r
            d[r:r+5] = f"item{i}".encode("latin1")
            # res(d[r + 0x7C:r + 0x84]) - usado se tipo bater
            d[r + 0x7C:r + 0x80] = b"text0"
        return d

    def make_d_bau(self, num=2):
        """Cria dados para o loop de baus (linhas 71-78)."""
        d = bytearray(5000)
        struct.pack_into("<IH", d, 0x70, 0x200, num)
        for i in range(num):
            r = 0x200 + 192 * i  # linha certa
            struct.pack_into("<HH", d, r + 0x34, 10, 10)
            struct.pack_into("<I", d, r + 0x44, 1)
            d[r:r+5] = f"bau{i}".encode("latin1")
            d[r + 0x38:r + 0x3C] = b"btxt{i}"
        return d

    def test_bug_offset_gente(self):
        """Bug 2: linha 57, r = p + 196 * i vs r = p + 196 + i.

        Com o certo (p + 196 * i), i=0->r=p, i=1->r=p+196.
        Com o errado (p + 196 + i), i=0->r=p+196, i=1->r=p+197.
        A entrada tem 2 itens; só o primeiro fica minimamente certo.
        """
        d = self.make_d_gente(2)
        out = pd.ler_conteudo(d, None)
        # Com o certo, temos 2 gente; com o estrago, só 1 ou nenhum
        self.assertEqual([x[1] for x in out if x[0] == 'gente'], ['txt0', 'txt1'])

    def test_bug_tipo_zero(self):
        """Bug 3: linha 65, tipo == 0 vs tipo == 1.

        O codigo original testa `if tipo == 0 and res(...)`.
        Se o estrago mudar para `tipo == 1`, itens do tipo 0 sao ignorados.
        """
        d = self.make_d_tipo(1)
        out = pd.ler_conteudo(d, None)
        # Com o certo (tipo==0), o gatilho aparece. Com o estrago (tipo==1), ele nao aparece.
        gatilhos = [x for x in out if x[0] == "gatilho"]
        self.assertGreaterEqual(len(gatilhos), 1, "Esperava pelo menos 1 gatilho com o teste certo")

    def test_bug_bau_offset(self):
        """Bug 4: linha 73, r = p + 192 * i vs r = p + 192 + i.

        Testa especificamente que o segundobau e processado.
        """
        d = self.make_d_bau(2)
        out = pd.ler_conteudo(d, None)
        baus = [x for x in out if x[0] == "bau"]
        self.assertEqual(len(baus), 2, f"Esperava 2 baus, got {len(baus)}: {baus}")

    def test_bug_res_offset(self):
        """Bug 1: linha 53, r + 0x80 vs r - 0x80.

        O codigo usa `res(d[r + 0x80:r + 0x88])`. O estrago muda para r - 0x80.
        Testa que o texto e lido do offset certo.
        """
        d = self.make_d_gente(1)
        out = pd.ler_conteudo(d, None)
        # O primeiro item deve ter texto
        gente = [x for x in out if x[0] == "gente"]
        self.assertGreaterEqual(len(gente), 1, "Esperava pelo menos 1 gente com o teste certo")
        # O texto deve ser o que colocamos em r + 0x80
        self.assertEqual(gente[0][1], "txt0", f"Texto esperava 'txt0', got '{gente[0][1]}'")

if __name__ == "__main__":
    unittest.main()
