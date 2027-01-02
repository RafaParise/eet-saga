import unittest
import fichas_iwd2 as F

class TesteMutante(unittest.TestCase):
    
    def test_damage_type_rot_invertida(self):
        # Bug 1: linha 94 - rot == "damage type" vira rot != "damage type"
        # Correto: com rot="damage type" retorna 'Corte', com rot="outro" retorna None
        # Bug: inverte - com rot="damage type" retorna None, com rot="outro" retorna 'Corte'
        self.assertEqual(F.corpo('slashing.', 'damage type'), 'Corte')
        self.assertIsNone(F.corpo('slashing.', 'outro'))
        
    def test_gains_passive_ability_operador_invalido(self):
        # Bug 2: linha 117 - "+ ponto" vira "- ponto" (TypeError: unsupported operand for str - str)
        # Correto: retorna 'Ganha a habilidade passiva Abençoar.'
        # Bug: levanta TypeError
        resultado = F.corpo('Gains Bless passive ability.')
        self.assertEqual(resultado, 'Ganha a habilidade passiva Abençoar.')
        
    def test_immunity_to_silence_indice_errado(self):
        # Bug 3: linha 128 - m[1] vira m[2] (IndexError: no such group)
        # Correto: retorna 'imunidade a magias de silêncio.'
        # Bug: levanta IndexError
        resultado = F.corpo('Immunity to silence.')
        self.assertEqual(resultado, 'imunidade a magias de silêncio.')
        
    def test_chance_casting_indice_errado(self):
        # Bug 4: linha 131 - m[2] vira m[3] (IndexError: no such group)
        # Correto: retorna '50% de chance de lançar Bola de Fogo no alvo.'
        # Bug: levanta IndexError
        resultado = F.corpo('50% chance of casting Fireball on target.')
        self.assertEqual(resultado, '50% de chance de lançar Bola de Fogo no alvo.')

if __name__ == '__main__':
    unittest.main()
