import struct
import tempfile
import unittest
from pathlib import Path

import saves_rapidos as s


def faz(pasta, relogios, nome="000000001-(Abdel)-Gravação-Rápida", enche=b""):
    for n, r in enumerate(relogios, 1):
        d = pasta / (nome if n == 1 else f"{nome}-{n}")
        d.mkdir(parents=True)
        (d / "BALDUR.gam").write_bytes(struct.pack("<8sI", b"GAMEV2.0", r) + enche + bytes([n]))
    return list(pasta.glob("*"))


class TestAnelCorrupcoes(unittest.TestCase):
    """Testes que passam com o código certo e reprovam com cada corrupção da linha."""

    def test_estrago_1_zip_v2_pula_adjacente(self):
        """Estrago 1: zip(v, v[2:]) em vez de zip(v, v[1:]).
        Compara elementos com distância 2, não adjacentes.
        Entrada: relógios [100, 10, 200, 210] (ordenados por número 1,2,3,4).
        Código certo: vê queda 100→10 (índice 1), v[-1]=210 > v[0]+2=102 → elif → ordena por relógio: [10,100,200,210].
        Corrompido: compara (100,200) e (10,210), nenhuma queda >2 → zero quedas → devolve por número: [100,10,200,210].
        """
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            pastas = faz(tmp, [100, 10, 200, 210])
            itens = [(s.numero(p), s.relogio(p), p) for p in pastas]
            resultado = s.anel(itens)
            esperados = [p for _, _, p in sorted(itens, key=lambda x: (x[1], x[0]))]  # por relógio, pois elif
            self.assertEqual(resultado, esperados)

    def test_estrago_2_maior_igual_folga_trata_empate_como_queda(self):
        """Estrago 2: >= FOLGA em vez de > FOLGA.
        Trata diferença == FOLGA (2) como queda.
        Entrada: relógios [100, 102, 103, 101] (números 1,2,3,4).
        Código certo: diferenças -2, -1, 2 → nenhuma >2 → zero quedas → devolve por número: [100,102,103,101].
        Corrompido: última diferença 2 >= 2 → queda no índice 3; v[-1]=101 <= v[0]+2=102 → rotação no 3: [101,100,102,103].
        """
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            pastas = faz(tmp, [100, 102, 103, 101])
            itens = [(s.numero(p), s.relogio(p), p) for p in pastas]
            resultado = s.anel(itens)
            # Código certo: zero quedas → ordem por número
            esperados = [p for _, _, p in sorted(itens, key=lambda x: x[0])]
            self.assertEqual(resultado, esperados)

    def test_estrago_3_menor_estrito_na_volta_do_anel(self):
        """Estrago 3: < em vez de <= na condição de volta do anel (linha 36).
        Entrada: relógios [100, 200, 50, 102] (números 1,2,3,4).
        Queda única em 200→50 (índice 2). v[-1]=102, v[0]=100, FOLGA=2.
        Código certo: 102 <= 102 → True → rota no índice 2: [50,102,100,200].
        Corrompido: 102 < 102 → False → elif → ordena por relógio: [50,100,102,200].
        """
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            pastas = faz(tmp, [100, 200, 50, 102])
            itens = [(s.numero(p), s.relogio(p), p) for p in pastas]
            resultado = s.anel(itens)
            # Código certo: rota no índice 2 (queda 200→50)
            # itens ordenados por número: [(1,100,p1), (2,200,p2), (3,50,p3), (4,102,p4)]
            # queda no índice 2 (base 1) = posição 2 da lista = p3
            # rota: v[2:] + v[:2] = [p3, p4, p1, p2]
            v_ordenado = sorted(itens, key=lambda x: x[0])
            esperados = [v_ordenado[2][2], v_ordenado[3][2], v_ordenado[0][2], v_ordenado[1][2]]
            self.assertEqual(resultado, esperados)


if __name__ == "__main__":
    unittest.main()
