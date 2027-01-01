"""Testes do provas_de_fora.py: so o julgamento, com textos no formato que as provas imprimem. Nao abre o jogo."""
import tempfile
import unittest
from pathlib import Path

import provas_de_fora as f

LUTA = "vaga as 16:43:45\n174 feiticos; sairam do lado A 174, do lado B 174; 2 sem ninguem atingido\ngente que a luta deixou na area: {}\n"
CERTA = LUTA + "tudo certo\nsaida 0 as 16:50:50\n"
FALTOU = LUTA + "lado A: 66 feitico(s) nao sairam: OHPMYS5\nsaida 1 as 19:27:44\n"
PRESO = LUTA + "lado A: 66 feitico(s) nao sairam: OHPMYS5\nvenceu: (sem nome) efeito 312 venceu e ficou em 1 pessoa(s)\nsaida 1 as 19:27:44\n"
CAIU = "vaga as 16:43:45\nSEM PROVA: a partida nao chegou em 'venceu'\nsaida 2 as 16:50:50\n"


class Julgar(unittest.TestCase):
    def pasta(self, **troca):
        d = Path(tempfile.mkdtemp(prefix="fora-"))
        t = {f"{q}-{n}": "saida 0 as 10:00:00\n" for n in f.PARADAS for q in ("saga", "foto")}
        t |= {f"{x}-{k}de{f.PARTES}": CERTA for x in ("normal", "pesadelo") for k in range(1, f.PARTES + 1)}
        t |= {"cobertura": "saida 0\n", "andar": "saida 0 as 10:00:00\n", "soltar": "ninguem ficou no Labirinto: nada a jogar\nsaida 0 as 10:00:00\n"} | {k.replace("_", "-"): v for k, v in troca.items()}
        for n, v in t.items():
            if v is not None:
                (d / f"{n}.txt").write_text(v)
        return d

    def sai(self, **troca):
        return f.veredito(f.julgar(self.pasta(**troca)))

    def test_tudo_certo(self):
        self.assertEqual(self.sai(), 0)

    def test_quem_so_andou_em_paz_vale_se_todos_andaram(self):
        parou = "normal-resto: SEM PROVA, nao sairam do lugar e a troca nao foi jogada: EU\npesadelo-3de4: nao sairam do lugar, nem noutro lugar: EU\nsaida 2 as 10:00:00\n"
        um = "normal-resto: em paz, a equipe inteira andou; 2 de 2 sairam do Labirinto\n"
        self.assertEqual(self.sai(andar=parou, soltar=um + "pesadelo-3de4: em paz, a equipe inteira andou; 0 de 0 sairam do Labirinto\nsaida 0 as 10:00:00\n"), 0)
        self.assertEqual(self.sai(andar=parou, soltar=um + "pesadelo-3de4: em paz, nao andou: EU\nsaida 1 as 10:00:00\n"), 1)
        self.assertEqual(self.sai(andar=parou, soltar=um + "saida 0 as 10:00:00\n"), 2)

    def test_quem_ficou_no_labirinto_reprova(self):
        self.assertEqual(self.sai(soltar="normal-resto: a luta acabou e nao saiu do Labirinto: UVA004\nsaida 1 as 10:00:00\n"), 1)
        self.assertEqual(self.sai(soltar="normal-resto: SEM PROVA, nao gravou as duas vezes\nsaida 2 as 10:00:00\n"), 2)

    def test_feitico_que_faltou_numa_parte_quem_julga_e_a_cobertura(self):
        self.assertEqual(self.sai(normal_1de4=FALTOU), 0)
        self.assertEqual(self.sai(normal_1de4=FALTOU, cobertura="saida 1\n"), 1)

    def test_efeito_preso_reprova_na_parte_e_no_resto(self):
        self.assertEqual(self.sai(pesadelo_4de4=PRESO), 1)
        self.assertEqual(self.sai(pesadelo_resto2=PRESO), 1)

    def test_queda_e_sem_prova(self):
        self.assertEqual(self.sai(normal_2de4=CAIU), 2)

    def test_pasta_vazia_falta(self):
        self.assertEqual(self.sai(normal_3de4=None), 2)
        self.assertEqual(self.sai(andar=None), 2)
        self.assertEqual(self.sai(foto_trono=None), 2)

    def test_foto_que_esconde_anotacao_reprova(self):
        self.assertEqual(self.sai(foto_trono="saida 1 as 10:00:00\n"), 1)

    def test_so_repete_o_que_nao_acabou(self):
        self.assertTrue(f.acabou(CERTA) and f.acabou(PRESO))
        self.assertTrue(f.acabou("normal-resto: 0 feiticos ainda por sair de algum lado, de 4 partidas inteiras (de 4)\n"))
        self.assertFalse(f.acabou(CAIU))
        self.assertFalse(f.acabou("normal-resto: 10 feiticos ainda por sair de algum lado\n"))
        for m in (50, 180):  # o prazo da fila mudou em 31/12
            self.assertFalse(f.acabou(f"sem vaga em {m} min\n"))

    def test_abriu_acha_o_arquivo_e_acusa_prova_sem_gravacao(self):
        d = Path(tempfile.mkdtemp(prefix="fora-"))
        for n in ("normal-1de4", "normal-2de4", "andar", "cobertura"):
            (d / f"{n}.txt").write_text(CERTA)
        for n, x in (("normal-1de4", "/j/override/Z0HAMT06.ITM\nspwi101.spl\n"), ("normal-2de4", "spwi101.spl\n")):
            (d / "abertos" / n).mkdir(parents=True)
            (d / "abertos" / n / "77.txt").write_text(x)
        self.assertEqual(f.abriu(d, "^(z0hamt|uvhamt)"), ({"normal-1de4": ["Z0HAMT06.ITM"]}, ["andar"]))

    def test_nao_aceita_o_jogo_de_verdade(self):
        with self.assertRaises(SystemExit):
            f.preparar(Path("/x/eet"), Path("/x/d"))


if __name__ == "__main__":
    unittest.main()
