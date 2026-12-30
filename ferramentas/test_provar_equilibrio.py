import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_equilibrio as P  # noqa: E402

S = "Vara: {};Feitiço: {}"
CERTA = {"nada": {"salva": S.format(16, 17)}, "z0ring94": {"resiste": "Frio: 40"}, "z0ring88": {"resiste": "Frio: 60"}, "uring2b": {"resiste": "Projétil: 10", "ca": "10 // Classe de Armadura: 10;Projétil: -4"},
         "shld07": {"resiste": "Projétil: 10"}, "z0shld93": {"ca": "9 // Classe de Armadura: 10;Modificadores de Classe de Armadura:;Projétil: -5"}, "helm19": {"salva": S.format(15, 16)}, "hamm09": {"forca": "21"}, "ulbow5a": {"ataques": "3/2"}, "sbowebu": {"ataques": "3/2"},
         "z0bowc02": {"ataques": "3/2", "dano": "3-8 // Flecha: 1d6;Arco Longo Composto de Mestre: +1"}, "nada-ladrao": {"pericia": "Esconder-se nas Sombras=5;Mover-se em Silêncio=10;"}, "bootqui": {"pericia": "Esconder-se nas Sombras=5;Mover-se em Silêncio=35;"},
         "z5clck17": {"pericia": "Esconder-se nas Sombras=25;Mover-se em Silêncio=30;"}, "z5boot14": {"pericia": "Esconder-se nas Sombras=35;Mover-se em Silêncio=40;"},
         "z0ring97-antes": {"vida": "4"}, "z0ring97-depois": {"vida": "8"}, "z0ring89-antes": {"vida": "1"}, "z0ring89-depois": {"vida": "9"}}


class Testes(unittest.TestCase):
    def test_a_ficha_certa_passa(self):
        r = P.julgar(copy.deepcopy(CERTA))
        self.assertEqual([x for x in r if not x[3]], [])
        self.assertEqual({x[0] for x in r}, set(P.GUERREIRO) | set(P.LADRAO) | set(P.REGENERA))

    def test_o_numero_velho_reprova_em_cada_item(self):
        for i, campo, velho in (("z0ring94", "resiste", "Frio: 15"), ("uring2b", "ca", "10 // Classe de Armadura: 10"), ("z0shld93", "ca", "9 // Classe de Armadura: 10;Modificadores de Classe de Armadura:;Projétil: -3"), ("shld07", "resiste", "Zero"), ("hamm09", "forca", "25"),
                                ("helm19", "salva", S.format(16, 17)), ("ulbow5a", "ataques", "5/2"), ("bootqui", "pericia", "Mover-se em Silêncio=17;"), ("z0ring97-depois", "vida", "4")):
            f = copy.deepcopy(CERTA)
            f[i][campo] = velho
            self.assertTrue([x for x in P.julgar(f) if not x[3] and x[0] == i.split("-")[0]], i)

    def test_sem_ficha_nao_e_certo(self):
        self.assertFalse(any(x[3] for x in P.julgar({})))


if __name__ == "__main__":
    unittest.main()
