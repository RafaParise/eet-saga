import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import estilos_do_livro as m

STYL = "2DA V1.0\n0\n  A B C D E F G H\n" + "\n".join(
    f"{k} " + " ".join(map(str, v)) for k, v in m.CERTO.items()
)

FALAS = {0: "", 1: "+1 e -3 e -4", 2: "-2 -4", 3: "-1 -2", 4: "-2 -4 -2"}
WEAP = "2DA V1.0\n0\n ID N D X\n" + "\n".join(
    f"E{i} {110 + i} 0 {i} 0 2 1" for i in range(1, 5)
)


class TestEstragos(unittest.TestCase):
    """Prova que reprova estragos na função conferir."""

    def test_estrago_1_pega_mais_campos(self):
        """Linha 25: p[1:9] vs p[1:10] - estragado inclui mais um campo."""
        # CERTO: usa p[1:9] (8 campos) -> tuple de 8 valores
        # ESTRAGADO: usa p[1:10] (9 campos) -> tuple de 9 valores
        # Entrada: estilo com 9 valores numéricos, onde o 9º (índice 9) é 99
        # Original: 8 zeros. Novo: 8 zeros + 99 no final
        stylbonu = STYL.replace(
            "TWOHANDED-0 0 0 0 0 0 0 0", "TWOHANDED-0 0 0 0 0 0 0 0 0 99"
        )
        # CERTO: p[1:9] pega índices 1-8 = 8 zeros -> (0,0,0,0,0,0,0,0) == CERTO
        # ESTRAGADO: p[1:10] pega índices 1-9 = 8 zeros + 99 -> != CERTO
        resultado = m.conferir(stylbonu, WEAP, FALAS.get)
        self.assertEqual(resultado, [])

    def test_estrago_2_verifica_coluna_errada(self):
        """Linha 29: p[1].isdigit() vs p[2].isdigit() - verifica coluna errada."""
        # CERTO: verifica se p[1] (N da pericia) é dígito
        # ESTRAGADO: verifica se p[2] (valor após N) é dígito
        # Entrada: linha extra onde p[1] não é dígito mas p[2] é dígito em TEXTO
        # CERTO: p[1]="XYZ" não é dígito -> continue (ignora linha)
        # ESTRAGADO: p[2]="111" é dígito e 111 está em TEXTO -> processa
        def txt_errado(n):
            if n == 0:
                return "-5 e -6"  # errado para a linha extra (p[3]=0)
            return " ".join(m.TEXTO.get(110 + n, []))  # correto para as originais
        stylbonu = STYL
        weapprof = WEAP + "\nTESTE XYZ 111 0 0 0 0 0 0\n"
        # CERTO: ignora linha extra -> []
        # ESTRAGADO: processa linha extra, txt_errado(0) = "-5 e -6"
        # re.findall = ["-5", "-6"] != TEXTO[111] -> erro
        resultado = m.conferir(stylbonu, weapprof, txt_errado)
        self.assertEqual(resultado, [])

    def test_estrago_3_logica_e_vs_ou(self):
        """Linha 29: 'or' vs 'and' - lógica oposta."""
        # CERTO: len(p) < 5 OR not p[1].isdigit() -> continue
        # ESTRAGADO: len(p) < 5 AND not p[1].isdigit() -> continue
        # Entrada: linha extra com len >= 5 e p[1] não é dígito
        # CERTO: not p[1].isdigit() é True -> continue (ignora)
        # ESTRAGADO: len(p) < 5 é False, not p[1].isdigit() é True
        #           False AND True = False -> não continue
        #           Tenta int(p[1]) -> ValueError!
        stylbonu = STYL
        weapprof = WEAP + "\nTESTE ABC 111 0 0 0 0 0 0\n"
        falas = {0: "", 1: "+1 e -3 e -4", 2: "-2 -4", 3: "-1 -2", 4: "-2 -4 -2"}
        # CERTO: ignora linha extra -> []
        # ESTRAGADO: tenta int("ABC") -> ValueError -> teste quebra
        resultado = m.conferir(stylbonu, weapprof, falas.get)
        self.assertEqual(resultado, [])

    def test_estrago_4_pula_coluna_pontos(self):
        """Linha 33: p[4:] vs p[5:] - ignora a primeira coluna de pontos."""
        weapprof = WEAP.replace("E1 111 0 1 0 2 1", "E1 111 0 1 3 2 1")
        resultado = m.conferir(STYL, weapprof, FALAS.get)
        self.assertEqual(resultado, ["E1: aceita mais de 2 pontos"])


if __name__ == "__main__":
    unittest.main()
