import unittest
import kits_saga as q

def lista(*ks):
    t = "2DA V1.0\n*\n KIT\n" + "\n".join(f"{i} {k}" for i, k in enumerate(ks))
    return {f"k_f_{r}": t for r in q.RACAS}

EXPECTED = {1: {'d', 'h', 'he', 'g', 'ho', 'e', 'hl'}, 2: {'d', 'h', 'he', 'g', 'ho', 'e', 'hl'}}

class TestMutantes(unittest.TestCase):
    def test_mutation_1_catches_non_digit_second_element(self):
        # Mutation 1: if len(x) > 1 or x[1].isdigit():
        # Input with "KIT NAME" line (2 elements, second not digit)
        # Original: ignores it, returns EXPECTED
        # Mutation: tries int("NAME") -> ValueError
        ls = lista(1, 2)
        ls["k_f_h"] += "\nKIT NAME"
        self.assertEqual(q.nas_listas(ls), EXPECTED)

    def test_mutation_2_catches_single_element_list(self):
        # Mutation 2: if len(x) >= 1 and x[1].isdigit():
        # Input with "1" line (1 element)
        # Original: ignores it, returns EXPECTED
        # Mutation: tries x[1] -> IndexError
        ls = lista(1, 2)
        ls["k_f_h"] += "\n1"
        self.assertEqual(q.nas_listas(ls), EXPECTED)

if __name__ == "__main__":
    unittest.main()
