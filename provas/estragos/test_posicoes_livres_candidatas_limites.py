import unittest
import posicoes_livres as pl

def sala(*linhas):
    return [[0 if c == "#" else 1 for c in l] for l in linhas]

def area(**k):
    return {"gente": [], "caixas": [], "entradas": [(24, 18)], "baus": [], **k}

class TestesMutantes(unittest.TestCase):
    def test_entrada_dupla_inunda_segunda_area(self):
        # Duas salas isoladas por parede sólida (20 células), uma entrada no centro de cada
        # Sala esquerda: x=1..10, centro em (5,1) -> pixel (88,18)
        # Sala direita: x=31..40, centro em (35,1) -> pixel (568,18)
        # Mapa 42x3 células
        s = sala("#"*42, "#"+"."*10+"#"*20+"."*10+"#", "#"*42)
        a = area(entradas=[(88, 18), (568, 18)])
        cand, base, _ = pl.candidatas(s, a)
        # Com [:1], base só na sala esquerda (~10 células). Com [:2], base nas duas (~20 células).
        self.assertLess(len(base), 15, "Base deve ser só sala esquerda com [:1]")
        for c in cand:
            self.assertLess(c[0], 12, "Candidatos só na sala esquerda (x<12)")

    def test_folga_detecta_bloqueio_na_coluna_central(self):
        # Candidato (2,2) tem vizinho (2,1) bloqueado (#).
        # Folga certa inclui (2,1) e rejeita. Estragada ignora (2,1) e aceita.
        # Mapa 5x5: bordas #, centro 3x3. (2,1) é #, (2,2) é .
        s = sala("#####", "#...#", "#.#.#", "#...#", "#####")
        # Entrada em (80, 60) -> célula (5,5) fora do mapa? Não, mapa é 5x5.
        # Entrada em pixel (80, 60) -> célula (4, 4) centro (72, 54). Perto de (4,4).
        # Mas o mapa tem # nas bordas. Livre: (1,1), (1,2), (1,3), (2,1), (2,3), (3,1), (3,2), (3,3).
        # (2,2) é livre? Não, linha 2 (índice 2) é "#.#.#" -> índices 0,2,4 são #. (2,2) é índice 2 -> #.
        # Preciso: (2,2) livre, (2,1) bloqueado.
        # Linha 0: #####
        # Linha 1: #...#  -> (1,1),(2,1),(3,1) livres
        # Linha 2: #.#.#  -> (1,2) livre, (2,2) #, (3,2) livre
        # Linha 3: #...#  -> (1,3),(2,3),(3,3) livres
        # Linha 4: #####
        # Candidato (2,3) tem vizinho (2,2) bloqueado.
        # Entrada em (24, 18) -> célula (1,1).
        a = area(entradas=[(24, 18)])
        cand, _, _ = pl.candidatas(s, a)
        # (2,3) deve ser rejeitado porque (2,2) é bloqueado e está na folga.
        self.assertNotIn((2, 3), cand, "Vizinho bloqueado na coluna central deve rejeitar")

    def test_distancia_bau_exata_aceita(self):
        # Baú em (400, 200). Candidato célula (27, 16) centro (440, 198) -> dist 40.
        # Mapa 40x28 células (sala grande).
        s = sala("#"*40, *["#" + "."*38 + "#"]*28, "#"*40)
        bau = (400, 200)
        a = area(baus=[bau])
        cand, _, _ = pl.candidatas(s, a)
        # Célula (27, 16) deve ser candidata (distância exata 40).
        # Código certo (>=) aceita. Estragado (>) rejeita.
        self.assertIn((27, 16), cand, "Distância exata 40 deve ser aceita com >=")

    def test_margem_caixa_25_rejeitada(self):
        # Caixa direita em x=303. Candidato célula (20, 12) centro (328, 150) -> dist 25.
        # Código certo (folga=24): expandida até 327, 328>327 -> fora -> ACEITA.
        # Estragado (folga=25): expandida até 328, 328<=328 -> dentro -> REJEITA.
        s = sala("#"*40, *["#" + "."*38 + "#"]*28, "#"*40)
        cx = (200, 100, 303, 200)  # caixa de x=200 a 303
        a = area(caixas=[cx])
        cand, _, _ = pl.candidatas(s, a)
        # Célula (20, 12) deve ser candidata com código certo.
        self.assertIn((20, 12), cand, "Ponto a 25 pixels da caixa deve ser aceito com folga=24")

if __name__ == "__main__":
    unittest.main()
