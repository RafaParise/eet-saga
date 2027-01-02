import struct
import sys
import tempfile
import time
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


class TestVarrerEstragos(unittest.TestCase):
    """Testes que pegam os estragos na função varrer (linha 102)."""

    def test_varrer_pula_save_sem_baldur_sav(self):
        """
        Estrago 1: '==' vira '!=' na verificacao de baldur.sav.
        Codigo certo: pula se NAO tem baldur.sav.
        Estragado: nao pula se tem algum arquivo diferente de baldur.sav (ex: baldur.gam).
        Entrada: save com apenas baldur.gam, sem baldur.sav, personagem de classe dupla que precisa converter.
        Esperado: codigo certo nao processa (feitos = []), estragado processa (feitos tem 1 item).
        """
        with tempfile.TemporaryDirectory() as t:
            saves = Path(t) / "saves"
            saves.mkdir()
            reg = Path(t) / "reg.json"
            reg.write_text("{}")

            save_dir = saves / "000000001-Teste"
            save_dir.mkdir()

            # Save com apenas baldur.gam, sem baldur.sav
            g = gam("Fulano", ficha(7, D.GUERREIRO, (8, 9)))
            (save_dir / "baldur.gam").write_bytes(g)

            # parado=0: qualquer mtime >= 0 processa (codigo certo pula por nao ter baldur.sav)
            feitos = D.varrer(saves, reg, parado=0)

            # Codigo certo: nao tem baldur.sav, pula
            self.assertEqual(len(feitos), 0)

    def test_varrer_processa_quando_tempo_exatamente_parado(self):
        """
        Estrago 2: '< parado' vira '<= parado'.
        Codigo certo: processa se tempo >= parado (ja parou de gravar).
        Estragado: pula se tempo <= parado (inclui o limite).
        Entrada: save com baldur.gam + baldur.sav, parado calculado para ser exatamente o tempo desde a gravacao.
        Esperado: codigo certo processa (feitos tem 1 item), estragado pula (feitos = []).
        """
        with tempfile.TemporaryDirectory() as t:
            saves = Path(t) / "saves"
            saves.mkdir()
            reg = Path(t) / "reg.json"
            reg.write_text("{}")

            save_dir = saves / "000000001-Teste"
            save_dir.mkdir()

            g = gam("Fulano", ficha(7, D.GUERREIRO, (8, 9)))
            (save_dir / "baldur.gam").write_bytes(g)
            (save_dir / "baldur.sav").write_bytes(b"x")

            # mtime maximo dos arquivos (como o varrer calcula)
            mtime_max = max(f.stat().st_mtime for f in save_dir.iterdir())
            # parado = tempo desde a gravacao: time.time() - mtime_max == parado
            parado = time.time() - mtime_max

            feitos = D.varrer(saves, reg, parado=parado)

            # Codigo certo: time.time() - mtime_max == parado, logo NAO < parado, processa
            # Estragado: time.time() - mtime_max == parado, logo <= parado -> True -> pula
            self.assertEqual(len(feitos), 1)


if __name__ == "__main__":
    unittest.main()
