import contextlib
import io
import struct
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classe_dupla as D  # noqa: E402
from test_comparar_personagem import cre, gam  # noqa: E402


def ficha(classe, marca, niveis, xp=1000, pericias=()):
    b = bytearray(cre([]))
    struct.pack_into("<I", b, 0x10, 0x8800 | marca)
    struct.pack_into("<I", b, 0x18, xp)
    b[0x234:0x236], b[0x273] = bytes(niveis), classe
    struct.pack_into("<II", b, 0x2C4, len(b), len(pericias))
    for v in pericias:
        e = bytearray(264)
        struct.pack_into("<I", e, 8, 233)
        struct.pack_into("<I", e, 0x14, v)
        b += e
    return bytes(b)


def rodar(*a):
    with contextlib.redirect_stdout(io.StringIO()):
        return D.main([str(x) for x in a])


class Testes(unittest.TestCase):
    def test_nivel_antigo_e_novo_pela_marca(self):
        self.assertEqual(D.situacao(ficha(7, D.GUERREIRO, (8, 9))), (8, 9))
        self.assertEqual(D.situacao(ficha(7, D.MAGO, (9, 8))), (8, 9))
        self.assertIsNone(D.situacao(ficha(7, 0, (8, 9))))      # multiclasse de nascenca
        self.assertIsNone(D.situacao(ficha(2, D.GUERREIRO, (8, 0))))

    def test_converte_marca_xp_e_pericia(self):
        a = ficha(7, D.GUERREIRO, (8, 9), 135001, [0b011010, 0b000001, 0b101000])
        b = D.converter(a)
        self.assertEqual((len(b), struct.unpack_from("<II", b, 0x10)[0], struct.unpack_from("<I", b, 0x18)[0]), (len(a), 0x8800, 270002))
        self.assertEqual([struct.unpack_from("<I", b, len(cre([])) + 264 * i + 0x14)[0] for i in range(3)], [3, 1, 5])

    def test_fora_da_equipe_nao_converte(self):
        g = bytearray(gam("Imoen", ficha(13, D.LADRAO, (9, 8))))
        self.assertEqual(len(D.converter_gam(g)[1]), 1)
        g[0x30:0x38], g[0x20:0x28] = g[0x20:0x28], bytes(8)  # a mesma ficha na tabela de quem esta fora
        self.assertEqual(D.converter_gam(g)[1], [])

    def test_save_so_em_copia_e_so_quando_passou(self):
        with tempfile.TemporaryDirectory() as t:
            for nome, niveis, sai in (("empate", (8, 8), 0), ("passou", (8, 9), 3)):
                s = Path(t) / nome
                s.mkdir()
                original = gam("Fulana", ficha(7, D.GUERREIRO, niveis))
                (s / "BALDUR.gam").write_bytes(original)
                self.assertEqual(rodar(s), sai)
                self.assertEqual(rodar(s, "--aplicar", Path(t) / (nome + "2")), 0)
                self.assertEqual((Path(t) / (nome + "2")).exists(), sai == 3)
                self.assertEqual((s / "BALDUR.gam").read_bytes(), original)
            self.assertEqual(rodar(Path(t) / "passou2"), 0)  # rodar de novo nao dobra outra vez
            self.assertEqual(rodar(s, "--aplicar", s / "dentro"), 2)


    def test_vigia_acrescenta_um_save_e_nunca_toca_no_do_jogador(self):
        with tempfile.TemporaryDirectory() as t:
            saves, reg = Path(t) / "save", Path(t) / "reg.json"

            def grava(nome, niveis, xp=1000):
                s = saves / nome
                s.mkdir(parents=True, exist_ok=True)
                (s / "BALDUR.gam").write_bytes(gam("Fulana", ficha(7, D.GUERREIRO, niveis, xp)))
                (s / "BALDUR.SAV").write_bytes(b"x")
                return (s / "BALDUR.gam").read_bytes()

            def volta():
                return [d.name for d, _ in D.varrer(saves, reg, 0)]
            grava("000000007-Espera", (8, 8))
            b = grava("000000001-(Abdel)-Rapida", (8, 9))
            self.assertEqual(D.varrer(saves, reg, 60), [])  # acabou de ser gravado: espera
            novo = "000000100-Classes unidas (Abdel)-Rapida"
            self.assertEqual(volta(), [novo])
            self.assertEqual((saves / "000000001-(Abdel)-Rapida" / "BALDUR.gam").read_bytes(), b)
            self.assertEqual(volta(), [])  # nem de novo, nem o que ele mesmo escreveu
            grava("000000001-(Abdel)-Rapida", (8, 9), 2000)
            self.assertEqual(volta(), [novo])  # o dele, intocado, e refeito
            grava(novo, (8, 10), 3000)  # agora o jogador gravou por cima do nosso
            grava("000000001-(Abdel)-Rapida", (8, 9), 4000)
            depois = (saves / novo / "BALDUR.gam").read_bytes()
            self.assertEqual(sorted(x[:9] for x in volta()), ["000000101", "000000102"])  # um para cada, sem passar por cima do que ele gravou
            self.assertEqual((saves / novo / "BALDUR.gam").read_bytes(), depois)


if __name__ == "__main__":
    unittest.main()
