"""O manual e o resumo da classe dupla (univo_eet 640) fora do jogo, com o Lua de verdade e dados de mentira."""
import shutil
import subprocess
import unittest
from pathlib import Path

LUA = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib/duplatela.lua"
MOTOR = shutil.which("luajit") or shutil.which("lua")

FALSO = r"""
nomes = { [1] = 'Lutador(a)', [2] = 'Mago', [3] = 'Kensai', [31113] = 'Espada Bastarda', [31120] = 'Adaga', [31135] = 'Estilo', [70] = 'Poder', [10811] = 'ORIGINAL' }
function Infinity_FetchString(n) return nomes[n] end
function Infinity_Log(t) print('LOG ' .. t) end
const = { STEP_DUALCLASS_CLASS = 24, STEP_DUALCLASS_PROFICIENCIES = 25, STEP_DUALCLASS_DONE = 27 }
passo = 24
createCharScreen = { GetCurrentStep = function() return passo end, OnCancelButtonClick = function() print('CANCELA') end }
pilha, motor, relogio = {}, createCharScreen, 0
function Infinity_IsMenuOnStack(m) return pilha[m] or false end
function Infinity_GetClockTicks() return relogio end
function Infinity_OnPortraitLClick(n) print('RETRATO ' .. n) currentID = n == 2 and 1 or 90 + n end
characterScreen = {}
e = { GetActiveEngine = function() return motor end }
C = { Eval = function(_, a, n) print(a .. ' em ' .. tostring(n)) end }
currentID = 1
characters = { { name = 'Kaira', class = 'Lutador', level = { current = 8 }, HP = { max = 79 }, THAC0 = { current = 7 },
  proficiencies = { weapons = { current = 'Espada Bastarda ++++\nAdaga ++' }, fightingstyles = { current = 'Estilo +' } } } }
uvDD = { usa = { [201] = { [89] = { 0, 2 }, [96] = { 2, 2 }, a2 = { 0, 3 } } }, total = { [89] = 2, [96] = 2, a2 = 3, a3 = 0, a4 = 0, e1 = 0, e2 = 0, e3 = 0, e4 = 0, k = 0 },
  xp = { { 0, 1, 2, 3, 4, 5, 6, 7, 135000 } }, thac0 = { { 20 }, { 20, 19, 18, 17, 16, 15, 14, 13 } }, protecoes = { { 14, 11, 13, 15, 12 } },
  poderes = { { { 1, 70 }, { 5, 70 } } }, classes = { { 1, 2, false }, { 3, 2, true }, { 2, 1, false } }, pericias = { { 89, 31113 }, { 96, 31120 }, { 111, 31135 } } }
chargen = { class = { { id = 1 } }, proficiency = { { name = 31120, value = 1 }, { name = 31113, value = 0 } } }
currentChargenClass = 1
"""


@unittest.skipUnless(MOTOR, "sem lua")
class Tela(unittest.TestCase):
    def roda(self, codigo):
        p = subprocess.run([MOTOR, "-e", FALSO + f"dofile([[{LUA}]])\n" + codigo], capture_output=True, text=True, timeout=20)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout

    def test_manual_antes_da_escolha(self):
        t = self.roda("uvDuplaGuarda() print(uvDuplaTexto())")
        for x in ("O QUE ADORMECE", "nível 9 da classe nova", "Nenhuma estrela se perde", "a arma não pode ser usada"):
            self.assertIn(x, t)

    def test_resumo_tem_todas_as_partes(self):
        t = self.roda("uvDuplaGuarda() uvDuplaTexto() passo = 27 print(uvDuplaTexto())")
        for x in ("Lutador nível 8 vira mago nível 1", "No nível 9 de mago, com 135.000 pontos", "Espada Bastarda ++++: guardada; a arma só volta", "Adaga ++ (ponto novo)\n",
                  "Estilo +\n", "Pode usar: Adaga.", "Não pode: Espada Bastarda.", "Poder: nível 1, 5", "continua 79", "13 vira 20", "morte 14"):
            self.assertIn(x, t)
        self.assertNotIn("kit", t)
        self.assertNotIn("LOG", t)

    def test_kit_e_reconhecido_e_a_proibicao_avisada(self):
        self.assertIn("do seu kit", self.roda("characters[1].class = 'Kensai' uvDuplaGuarda() passo = 27 print(uvDuplaTexto())"))

    def test_erro_nosso_devolve_o_texto_do_jogo(self):
        self.assertIn("ORIGINAL", self.roda("uvDuplaGuarda() uvDD.xp = nil passo = 27 print(uvDuplaTexto())"))

    def test_virar_patrulheiro_passa_pelo_inimigo_racial(self):
        """o jogo vai de pericias (25) para o inimigo racial (10) e dai para o fim (27): nao e voltar atras (P140, 24/12/2026)"""
        ida = "uvDuplaGuarda() uvDuplaTexto() passo = 25 uvDuplaTexto() pilha.CHARGEN_PROFICIENCIES = true uvDuplaTexto() passo = 10 pilha = {} uvDuplaTexto() "
        self.assertNotIn("CANCELA", self.roda(ida + "uvDuplaTexto() passo = 27 uvDuplaTexto()"))
        self.assertIn("CANCELA", self.roda(ida + "passo = 25 uvDuplaTexto()"))  # desistir do inimigo volta as pericias: ai sim cancela tudo

    def test_voltar_um_passo_cancela_tudo(self):
        self.assertIn("CANCELA", self.roda("uvDuplaGuarda() uvDuplaTexto() passo = 27 uvDuplaTexto() passo = 25 uvDuplaTexto()"))
        self.assertIn("CANCELA", self.roda("uvDuplaGuarda() passo = 25 pilha.CHARGEN_PROFICIENCIES = true uvDuplaTexto() pilha = {} uvDuplaTexto()"))

    def test_seguir_em_frente_nao_cancela(self):
        t = self.roda("uvDuplaGuarda() uvDuplaTexto() passo = 25 uvDuplaTexto() pilha.CHARGEN_PROFICIENCIES = true uvDuplaTexto() passo = 27 pilha = {} uvDuplaTexto() uvDuplaTexto()")
        self.assertNotIn("CANCELA", t)

    def test_cancelou_devolve_estrelas_e_tira_magias(self):
        t = self.roda("""uvDuplaGuarda() passo = 26 uvDuplaTexto()
          motor = nil characters[1].proficiencies.weapons.current = 'Adaga ++' characters[1].proficiencies.fightingstyles.current = ''
          for i = 1, 9 do relogio = relogio + 700 uvDuplaVolta() end""")
        self.assertEqual(t.split("\n")[:-1], ["RETRATO 0", "RETRATO 1", "RETRATO 2", 'ApplySpellRES("uvdc894",Myself) em 2', 'ApplySpellRES("uvdc1111",Myself) em 2',
                                                 'ApplySpellRES("uvdm",Myself) em 2', "RETRATO 2"])

    def test_confirmou_nao_mexe_em_nada(self):
        self.assertEqual("", self.roda("""uvDuplaGuarda() passo = 27 uvDuplaTexto() motor = nil characters[1].class = 'Lutador/Mago'
          for i = 1, 5 do relogio = relogio + 700 uvDuplaVolta() end"""))


if __name__ == "__main__":
    unittest.main()
