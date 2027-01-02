"""a biblioteca dos convidados e a prova das telas, sem abrir o jogo"""
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convidados as c  # noqa: E402
import provar_telas_convidado as t  # noqa: E402

LOG = ("UVREF estado antes -1 1 2 3 4 5 6 6\nUVREF convidado MINSC 70 X 1/1\nUVREF estado mochila 5 1 2 3 4 5 70 6\nUVREF tela mochila 70 Minsc\nUVREF estado salvou 5 1 2 3 4 5 70 6\n"
       "UVREF estado fechou-mochila -1 1 2 3 4 5 6 6\nUVREF convidado DYNAHEIR 80 X 1/1\nUVREF estado ficha 5 1 2 3 4 5 80 6\nUVREF tela ficha 80 Dynaheir\nUVREF estado fechou-ficha -1 1 2 3 4 5 6 6\n"
       "UVREF estado magias 5 1 2 3 4 5 80 6\nUVREF tela magias 80 Dynaheir\nUVREF estado fechou-magias -1 1 2 3 4 5 6 6\n")


def save(minsc, heroi):
    eq = {n: {"area": "BG2600", "ea": 2, "itens": []} for n in ("Player1", "A", "B", "C", "D", "E")}
    eq["Player1"]["itens"] = heroi
    return {"equipe": eq, "fora": {"Minsc": {"area": "BG2600", "ea": 3, "itens": minsc}, "Dynaheir": {"area": "BG2600", "ea": 3, "itens": ["Z"]}}}


class Convidados(unittest.TestCase):
    def test_build_id(self):
        self.assertEqual(c.build_id().hex(), "4247821a11692cc5a3e5a2a55b721254f0b104eb")

    def test_serve(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertFalse(c.serve(d))
            Path(d, "BaldursGateII").write_bytes(b"\x7fELF" + b"GNU\0" + c.build_id())
            self.assertTrue(c.serve(d))
            Path(d, "BaldursGateII").write_bytes(b"\x7fELF" + b"GNU\0" + bytes(20))
            self.assertFalse(c.serve(d))

    def test_compila_e_fica_parada_fora_do_jogo(self):
        with tempfile.TemporaryDirectory() as d:
            so = c.compilar(Path(d, "c.so"))
            x = subprocess.run(["/bin/echo", "oi"], env={**os.environ, "LD_PRELOAD": str(so)}, capture_output=True, text=True)
            self.assertEqual((x.returncode, x.stdout, x.stderr), (0, "oi\n", ""))

    def test_mira_no_retrato(self):
        """01/01/2027: com magia ou item na mira, o clique no retrato do convidado virava selecao; ele tem de ficar sob o mouse so durante o clique"""
        prova = """
            #include "%s"
            static _Alignas(8) char j[0x9000], a[0x1000], b[0x1000], s[0x1000];
            static int clique(int mira, int id) { MIRA(j) = mira; marca_mira(j, s, id); int v = SOB_MOUSE(a); tira_mira(j); return v; }
            int main(void) {
                EM(unsigned char, j + 0x6590) = 2, EM(char *, j + 0x6598 + 16) = a, AREA(s) = a, SOB_MOUSE(a) = -1, SOB_MOUSE(b) = 9;
                if (clique(0, 70) != -1 || clique(3, 70) != -1) return 1;            /* sem mira, o clique segue sendo selecao */
                if (clique(1, 70) != 70 || clique(2, 70) != 70) return 2;
                if (SOB_MOUSE(a) != -1 || na_mira) return 3;                         /* acabou o clique, nada fica */
                AREA(s) = b;
                if (clique(2, 70) != -1) return 4;                                   /* esta em outra area */
                AREA(s) = a, MIRA(j) = 2, marca_mira(j, s, 70), marca_mira(j, s, 71);
                if (SOB_MOUSE(a) != 70) return 5;
                EM(char *, j + 0x6598 + 16) = b, tira_mira(j);                       /* a area trocou no meio: a nova nao e tocada */
                return SOB_MOUSE(b) != 9 || na_mira ? 6 : 0;
            }""" % c.FONTE
        with tempfile.TemporaryDirectory() as d:
            Path(d, "p.c").write_text(prova, encoding="utf-8")
            subprocess.run(["gcc", "-Wall", "-Werror", "-o", d + "/p", d + "/p.c"], check=True)
            self.assertEqual(subprocess.run([d + "/p"]).returncode, 0)

    def test_quem_lanca_a_magia_nao_cede_a_vaga(self):
        """equipe cheia e o sexto lancando no retrato do convidado: a vaga emprestada e a de outro. Jogo de mentira em memoria, com a uvConvVaga e a uvConvDevolve de verdade"""
        prova = """
            #include "%s"
            #include <stdlib.h>
            static char *gente[80];
            static double pedido_lua, resposta;
            static unsigned char f_share(int id, char **s, int x) { (void)x; *s = gente[id]; return !*s; }
            static double f_tonum(lua_State *L, int i, int *ok) { (void)L, (void)i; *ok = 1; return pedido_lua; }
            static void f_push(lua_State *L, double v) { (void)L; resposta = v; }
            int main(void) {
                unsigned char *exe = mmap(0, 0xd24000, PROT_READ | PROT_WRITE | PROT_EXEC, MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
                char *chitin = calloc(1, 0x2000), *j = calloc(1, 0xa000), *mundo = calloc(1, 0x1000), *area = calloc(1, 0x1000);
                if (exe == MAP_FAILED) return 9;
                base = (uintptr_t)exe;
                salto(exe + 0x2d9fe0, (void *)f_share), salto(exe + 0x5cf670, (void *)f_tonum), salto(exe + 0x5d01e0, (void *)f_push);
                EM(char *, exe + 0xd235a0) = chitin;
                EM(char *, chitin + 0x10e0) = j, EM(char *, chitin + 0x208) = mundo, EM(char *, chitin + 0x1160) = mundo;
                EM(char *, j + 0x6598) = area, SOB_MOUSE(area) = -1, QUANTOS(j) = 6;
                for (int i = 1; i < 8; i++) {
                    gente[i] = calloc(1, 0x6000), AREA(gente[i]) = area, RETRATO(gente[i])[0] = 'X';
                    if (i < 7) VAGA(j, i - 1) = i;
                }
                struct no familiar = {0, 0, 7}, marcado = {0, 0, 6};
                FAMILIARES(j) = &familiar, MARCADOS(j) = &marcado, pedido_lua = 7;
                l_vaga(0);                                                       /* sem mira: a ultima, como sempre, e nada sob o mouse */
                if (resposta != 5 || VAGA(j, 5) != 7 || SOB_MOUSE(area) != -1) return 1;
                l_devolve(0);
                if (VAGA(j, 5) != 6) return 2;
                MIRA(j) = 2, l_vaga(0);
                if (resposta != 4 || VAGA(j, 5) != 6 || VAGA(j, 4) != 7 || SOB_MOUSE(area) != 7) return 3;
                l_devolve(0);
                for (int i = 0; i < 6; i++) if (VAGA(j, i) != i + 1) return 4;
                return QUANTOS(j) != 6 || SOB_MOUSE(area) != -1 || nemp ? 5 : 0;
            }""" % c.FONTE
        with tempfile.TemporaryDirectory() as d:
            Path(d, "p.c").write_text(prova, encoding="utf-8")
            subprocess.run(["gcc", "-Wall", "-Werror", "-o", d + "/p", d + "/p.c"], check=True)
            self.assertEqual(subprocess.run([d + "/p"]).returncode, 0)

    def test_nome_da_biblioteca_nao_se_repete_no_menu(self):
        """26/12: o menu tinha uma uvConvSobe (o brilho do nivel) que apagava a da biblioteca, e o convidado nunca subia para a vaga"""
        raiz = Path(__file__).resolve().parent
        dela = set(re.findall(r'\{"(uvConv\w*)", l_', (raiz / "convidados" / "convidados.c").read_text(encoding="utf-8")))
        lib = raiz.parent / "mods" / "univo_eet" / "lib"
        do_menu = set(re.findall(r"function (uvConv\w*)", "".join(x.read_text(encoding="utf-8") for x in lib.glob("convidados*.menu"))))
        self.assertGreater(len(dela), 10)
        self.assertEqual(dela & do_menu, set())

    def test_comparar(self):
        antes, depois = save(["ESPADA", "MACA"], []), save(["MACA"], ["ESPADA"])
        s = {"juntos": antes, "dentro": depois, "depois": depois}
        self.assertEqual(t.comparar(s, LOG), [])
        self.assertTrue(t.comparar({**s, "depois": save(["MACA"], [])}, LOG))  # sumiu
        self.assertTrue(t.comparar({**s, "depois": save(["ESPADA", "MACA"], ["ESPADA"])}, LOG))  # dobrou
        self.assertTrue(t.comparar({"juntos": antes, "dentro": antes, "depois": antes}, LOG))  # nada passou
        self.assertTrue(t.comparar(s, LOG.replace("fechou-ficha -1 1 2 3 4 5 6 6", "fechou-ficha -1 1 2 3 4 5 80 6")))  # vaga perdida
        self.assertTrue(t.comparar(s, LOG.replace("tela ficha 80 Dynaheir", "tela ficha 6 Kaira")))
        self.assertTrue(t.comparar(s, ""))


if __name__ == "__main__":
    unittest.main()
