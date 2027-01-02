"""vigiar_trava: calou so trava quando o silencio ja passou do prazo"""
import unittest

import vigiar_trava as t


class TestCalou(unittest.TestCase):
    def test_calou_reprova_quando_silencio_igual_ao_prazo(self):
        # linha certa: >= ; estragada: > ; silencio igual ao prazo as separa
        self.assertTrue(t.calou(100, 55, [7], 45))


if __name__ == "__main__":
    unittest.main()
