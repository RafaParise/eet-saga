#!/usr/bin/env python3
"""guia_monstros.py - P395: docs/GUIA-MONSTROS.md, as habilidades de 100% dos tipos de monstro, tiradas das fichas .cre, dos itens que elas vestem e dos .spl. So le o jogo.

Tipo = raca + classe + nome na tela, de toda ficha com raca de monstro (RACE.IDS 0 ou acima de 7) ou de raca de gente com classe de monstro. Cada bloco traz a ficha
mais comum do tipo (o modelo) e, embaixo, o que muda nas outras. Resistencia = a da ficha mais a do que ela veste, como o jogo soma.
De onde vem um poder: da ficha (magia ou poder conhecido), do roteiro (so as acoes que lancam SEM a magia na ficha: ForceSpell, SpellNoDec e irmas) e do golpe (efeito do item).
"Spell" do roteiro so funciona com a magia na ficha, e por isso nao conta duas vezes. Significado de cada efeito: IESDP, https://gibberlings3.github.io/iesdp/opcodes/bgee.htm
Uso: python3 ferramentas/guia_monstros.py JOGO [--md docs/GUIA-MONSTROS.md] [--json ARQ] [--ver NOME_DA_FICHA]
     python3 ferramentas/guia_monstros.py JOGO --conferir docs/GUIA-MONSTROS.md      o guia escrito e o que o jogo diz hoje, e cobre todo tipo?
     python3 ferramentas/guia_monstros.py JOGO --provar docs/GUIA-MONSTROS.md        monta cada tipo num humano da mesma classe e nivel, SO com o texto do guia e compara com o monstro
     python3 ferramentas/guia_monstros.py JOGO --ver FICHA --montar GUIA BASE.cre SAIDA.cre    a mesma receita na copia de um personagem, para ver em partida
Saida 0 = todo tipo no guia, todo poder com codigo, nome e explicacao, nenhum efeito sem traducao (e, com --conferir, guia em dia); 1 = falta
"""
import argparse
import collections
import json
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import habilidades_originais as h  # noqa: E402
import poderes_de_criaturas as pc  # noqa: E402
from defesa_por_tipo import ids  # noqa: E402
from feiticos_iguais import raio  # noqa: E402
from lojas_itens import Leitor, res  # noqa: E402
from passivas_tabela import NOMES  # noqa: E402

DOCS = Path(__file__).resolve().parents[1] / "docs"
GENTE = range(1, 8)
CLASSE_DE_GENTE = {"INNOCENT", "NO_CLASS", "FLAMING_FIST", "AMNISH_SOLDIER", "TOWN_GUARD", "CANDLEKEEP_WATCHER", "SAREVOK"}
RACAS = {"ANKHEG": "Ankheg", "BASILISK": "Basilisco", "ETTERCAP": "Ettercap", "GHOUL": "Carniçal", "GIBBERLING": "Gibberling", "GNOLL": "Gnoll", "HOBGOBLIN": "Hobgoblin", "KOBOLD": "Kobold", "OGRE": "Ogro",
         "SKELETON": "Esqueleto", "WOLF": "Lobo", "BEHOLDER": "Observador (beholder)", "VAMPIRE": "Vampiro", "OTYUGH": "Otyugh", "RAKSHASA": "Rakshasa", "TROLL": "Troll", "SAHUAGIN": "Sahuagin", "SHADOW": "Sombra",
         "KUO-TOA": "Kuo-toa", "CAT": "Felino", "IMP": "Diabrete", "ZOMBIE": "Zumbi", "LICH": "Lich", "RABBIT": "Coelho", "GITHYANKI": "Githyanki", "DEMILICH": "Demilich", "SOLAR": "Solar", "BUGBEAR": "Bugbear",
         "FEYR": "Feyr", "HOOK_HORROR": "Horror de gancho", "SHRIEKER": "Fungo gritador (shrieker)", "BIRD": "Ave", "MINOTAUR": "Minotauro", "HARPY": "Harpia", "SHAMBLING_MOUND": "Montículo errante (shambling mound)",
         "CHIMERA": "Quimera", "ETTIN": "Ettin", "CHICKEN": "Galinha", "DJINNI": "Djinn", "DROW": "Drow", "HALF_OGRE": "Meio-ogro", "OGRE_MAGE": "Ogro mago"}
CLASSES = {"BASILISK_GREATER": "Basilisco maior", "BEAR_BLACK": "Urso-negro", "BEAR_BROWN": "Urso-pardo", "BEAR_CAVE": "Urso das cavernas", "BEAR_POLAR": "Urso-polar", "CLERIC_MAGE": "Clérigo/mago", "CLERIC_THIEF": "Clérigo/ladrão", "DOG_WAR": "Cão de guerra", "DOG_WILD": "Cão selvagem",
           "DOPPLEGANGER_GREATER": "Duplicador maior", "ELEMENTAL_AIR": "Elemental do ar", "ELEMENTAL_EARTH": "Elemental da terra", "ELEMENTAL_FIRE": "Elemental do fogo", "ELEMENTAL_WATER": "Elemental da água", "FIGHTER_CLERIC": "Guerreiro/clérigo", "FIGHTER_DRUID": "Guerreiro/druida",
           "FIGHTER_MAGE": "Guerreiro/mago", "FIGHTER_MAGE_CLERIC": "Guerreiro/mago/clérigo", "FIGHTER_MAGE_THIEF": "Guerreiro/mago/ladrão", "FIGHTER_THIEF": "Guerreiro/ladrão", "CLERIC_RANGER": "Clérigo/patrulheiro", "GOLEM_CLAY": "Golem de barro", "GOLEM_ICE": "Golem de gelo", "GOLEM_IRON": "Golem de ferro",
           "KOBOLD_TASLOI": "Tasloi", "KOBOLD_XVART": "Xvart", "MAGE_THIEF": "Mago/ladrão", "MONK": "Monge", "NEOTHELID": "Neothelid", "OGRE_MAGE": "Ogro mago", "REMORHAZ": "Remorhaz", "SALAMANDER_FIRE": "Salamandra de fogo", "SALAMANDER_FROST": "Salamandra de gelo", "SKELETON_WARRIOR": "Esqueleto guerreiro",
           "SPIDER_GIANT": "Aranha gigante", "SPIDER_HUGE": "Aranha enorme", "SPIDER_PHASE": "Aranha de fase", "SPIDER_SWORD": "Aranha-espada", "SPIDER_WRAITH": "Aranha espectral", "TROLL_ICE": "Troll de gelo", "WEREWOLF": "Lobisomem", "WIZARD_EYE": "Olho de mago", "WOLF_DIRE": "Lobo atroz", "WOLF_DREAD": "Lobo do pavor",
           "WOLF_VAMPIRIC": "Lobo vampírico", "WOLF_WINTER": "Lobo do inverno", "WOLF_WORG": "Worg"}
RESISTE = {30: ("fogo", 0x59), 84: ("fogo mágico", 0x5E), 28: ("frio", 0x5A), 85: ("frio mágico", 0x5F), 29: ("eletricidade", 0x5B), 27: ("ácido", 0x5C), 31: ("dano mágico", None), 173: ("veneno", None),
           86: ("corte", 0x60), 87: ("esmagamento", 0x61), 88: ("perfuração", 0x62), 89: ("projétil", 0x63), 166: ("magia", 0x5D)}
DANO = {0: "esmagamento", 1: "ácido", 2: "frio", 4: "eletricidade", 8: "fogo", 0x10: "perfuração", 0x20: "veneno", 0x40: "magia", 0x80: "projétil", 0x100: "corte", 0x200: "fogo mágico", 0x400: "frio mágico", 0x800: "atordoamento (não mata)"}
GOLPE = {0: "sem tipo", 1: "perfuração", 2: "esmagamento", 3: "corte", 4: "projétil", 5: "punho", 6: "perfuração ou esmagamento", 7: "perfuração ou corte", 8: "esmagamento ou corte", 9: "projétil sem corte"}
SALVA = {1: "feitiço", 2: "sopro", 4: "morte", 8: "varinha", 16: "petrificação"}
TIPO = {0: "especial", 1: "mago", 2: "sacerdote", 3: "psiônico", 4: "poder nato", 5: "canção"}
ALVO = {1: "uma criatura", 2: "item", 3: "retrato", 4: "um ponto", 5: "em si", 7: "em si"}
SECUNDARIO = ("nenhum", "proteção contra magia", "proteção específica", "proteção de ilusão", "ataque mágico", "adivinhação", "conjuração", "proteção de combate", "contingência", "campo de batalha", "dano", "incapacitar", "combinação", "fora de combate")
LISTA_IDS = {2: "ea", 3: "general", 4: "race", 5: "class", 6: "specific", 7: "gender", 8: "align", 9: "kit"}
GERAL = {"HUMANOID": "humanoide", "ANIMAL": "animal", "DEAD": "morto", "UNDEAD": "morto-vivo", "GIANTHUMANOID": "humanoide gigante", "MONSTER": "monstro", "PLANT": "planta", "CONSTRUCT": "constructo", "FROZEN": "congelado", "HELMET": "elmo",
         "EVILCUTOFF": "inimigo", "GOODCUTOFF": "aliado", "PC": "o grupo", "ENEMY": "inimigo", "ALLY": "aliado", "NEUTRAL": "neutro", "SUMMONED": "criatura evocada", "BOTH": "ambos os sexos", "MALE": "masculino", "FEMALE": "feminino",
         "MASK_GOOD": "bom", "MASK_EVIL": "mau", "MASK_GENEUTRAL": "neutro", "WEAPON": "arma", "ILLUSIONARY": "ilusão", "SUMMONED_DEMON": "demônio evocado", "MASK_CHAOTIC": "caótico", "MASK_LAWFUL": "leal",
         "MASK_LCNEUTRAL": "neutro entre lei e caos", "NISHRUU_HAKEASHAR": "nishruu ou hakeashar", "SPIRIT": "espírito", "LAWFUL_GOOD": "leal e bom", "LAWFUL_NEUTRAL": "leal e neutro", "LAWFUL_EVIL": "leal e mau", "NEUTRAL_GOOD": "neutro e bom", "NEUTRAL_EVIL": "neutro e mau",
         "CHAOTIC_GOOD": "caótico e bom", "CHAOTIC_NEUTRAL": "caótico e neutro", "CHAOTIC_EVIL": "caótico e mau"}
ROTEIRO = {113, 114, 181, 191, 192, 240, 318, 319, 337}  # lancam sem precisar da magia na ficha; 31 e 95 (Spell, SpellPoint) precisam
APLICA = {160}  # ApplySpell: poe o efeito direto
ESPACO = ("elmo", "armadura", "escudo", "luvas", "anel esquerdo", "anel direito", "amuleto", "cinto", "botas", "arma 1", "arma 2", "arma 3", "arma 4", "aljava 1", "aljava 2", "aljava 3", "aljava 4", "capa", "rápido 1", "rápido 2", "rápido 3")
ARMAS, VESTE = range(9, 13), (*range(9), 17)
ATAQUES = {6: "½", 7: "1½", 8: "2½", 9: "3½", 10: "4½"}
FIXO = {1, 2, 9}  # duracoes que nao acabam: fazem parte de quem o monstro e
CIRCULO_GRANDE = 12  # roteiro com mais poderes que isto vai para a secao dos roteiros

# numero que soma (p2 = 0), fixa (1) ou multiplica (2)
SOMA = {**{k: v for k, v in NOMES.items() if k in {6, 10, 15, 19, 21, 44, 49, 18, 23, 27, 28, 29, 30, 31, 33, 34, 35, 36, 37, 59, 73, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 106, 167, 173, 263, 275, 276, 277, 278, 286}},
        22: "sorte", 54: "TAC0 de base", 87: "resistência a esmagamento", 89: "resistência a projétil", 95: "rastrear", 97: "Força excepcional", 104: "experiência", 108: "reputação", 166: "resistência à magia", 189: "rapidez ao lançar magia",
        190: "rapidez da arma", 191: "nível de quem lança", 250: "sorte no dano", 262: "alcance da visão", 281: "surto de magia selvagem", 284: "acerto corpo a corpo", 285: "dano corpo a corpo", 288: "dano com o punho",
        289: "acerto com o punho", 301: "chance de acerto crítico", 305: "TAC0 da mão esquerda", 306: "TAC0 da mão direita", 325: "todos os salvamentos", 346: "salvamento contra uma escola"}
PURO = {2: "acorda", 3: "fúria (ataca quem estiver perto)", 4: "tira a fúria", 5: "encanta", 11: "tira o veneno", 13: "mata", 14: "descongela", 16: "pressa", 20: "fica invisível", 24: "medo", 26: "tira maldição", 32: "ressuscita", 38: "silêncio", 39: "sono",
        40: "lentidão", 43: "volta da pedra à carne", 45: "atordoa", 46: "tira o atordoamento", 47: "tira a invisibilidade", 48: "tira o silêncio", 63: "infravisão", 64: "tira a infravisão", 65: "borrão", 68: "expulsa criatura evocada", 69: "não pode ser detectado",
        70: "tira a proteção contra detecção", 71: "troca o sexo", 74: "cegueira", 75: "cura a cegueira", 76: "enfraquece a mente", 77: "cura a mente enfraquecida", 79: "cura doença", 80: "surdez", 81: "cura a surdez", 82: "muda o roteiro",
        115: "detecta a tendência", 116: "tira a invisibilidade", 117: "mostra a área", 119: "reflexos ilusórios (2, e mais 1 a cada 3 níveis)", 124: "teleporta", 125: "abre fechadura", 128: "confusão", 134: "petrifica", 136: "deixa visível",
        149: "identifica item", 150: "acha armadilhas", 153: "santuário", 161: "tira o medo", 162: "solta quem está paralisado", 163: "livre movimento", 164: "cura a embriaguez", 165: "fica parado, sem agir", 168: "some da área", 188: "lança magias sem esperar entre uma e outra",
        192: "chama o familiar", 193: "vê invisíveis", 211: "aprisiona", 212: "liberta de aprisionamento e labirinto", 213: "labirinto", 218: "pele de pedra", 222: "campo de teleporte: quem chega perto é jogado longe", 224: "devolve níveis drenados", 231: "para o tempo", 236: "cria uma imagem projetada de si",
        242: "tira a confusão", 252: "arma uma armadilha", 257: "cria um sequenciador de magias", 268: "vê o mapa por onde o alvo anda", 270: "volta a agir", 271: "some da tela", 273: "dissipa nuvens", 280: "magia selvagem", 292: "imune a golpe pelas costas",
        293: "age mesmo fora da tela", 297: "não pode ser expulso (Expulsar Mortos-Vivos)", 300: "empurra quem está no caminho", 303: "todo golpe conta como pelas costas", 310: "imune à parada do tempo", 316: "descansa por magia (recupera as magias)",
        317: "pressa", 343: "troca a vida com o alvo", 274: "teleporta até um inimigo ao acaso", 365: "não pode ser selecionado", 367: "atributo nunca chega a 0", 209: "mata quem tem menos de 60 de vida", 210: "atordoa quem tem menos de 90 de vida", 217: "põe para dormir quem tem menos de 20 de vida",
        241: "domina a criatura", 57: "muda a tendência", 72: "muda o tipo de criatura", 154: "desenho de enredar (o efeito que prende vem à parte)", 156: "desenho de proteção contra projéteis", 155: "desenho de globo menor", 157: "prende na teia", 158: "escorrega na graxa",
        287: "sem círculo de seleção", 105: "mexe no ouro", 170: "desenho de ferimento", 255: "cria item", 238: "desintegra"}
IMUNE = {**{0: "mudança de armadura", 2: "acordar", 3: "fúria", 5: "encantamento", 12: "dano", 13: "morte instantânea", 16: "pressa", 17: "cura", 18: "mudança de vida máxima", 20: "invisibilidade", 24: "medo", 25: "veneno", 32: "ressurreição", 38: "silêncio", 39: "sono",
         40: "lentidão", 45: "atordoamento", 55: "morte por tipo ou nível", 58: "dissipar magia", 60: "falha de magia", 63: "infravisão", 64: "perda da infravisão", 74: "cegueira", 76: "mente enfraquecida", 78: "doença", 80: "surdez", 109: "paralisia", 126: "mudança de velocidade", 128: "confusão", 134: "petrificação",
         135: "mudança de forma", 146: "magia lançada por efeito", 151: "troca de criatura", 154: "enredar", 157: "teia", 158: "graxa", 165: "pausa", 168: "remoção", 175: "imobilização", 176: "mudança de velocidade", 177: "efeito por alvo", 185: "imobilização (2)", 209: "palavra de poder: matar",
         210: "palavra de poder: atordoar", 211: "aprisionamento", 213: "labirinto", 216: "perda de nível", 217: "palavra de poder: dormir", 235: "empurrão de asas", 238: "desintegração", 241: "domínio", 247: "ruptura de magia", 12 + 256 * 0: "dano",
         4: "fim da fúria", 11: "cura de veneno", 14: "descongelar", 22: "sorte", 42: "vagas de mago", 47: "tirar invisibilidade", 54: "mudança de TAC0", 57: "mudança de tendência", 62: "vagas de sacerdote", 68: "expulsão de evocado", 69: "indetecção", 71: "troca de sexo", 79: "cura de doença", 83: "proteção contra projétil", 93: "fadiga",
         98: "regeneração", 104: "experiência", 108: "reputação", 111: "arma mágica criada", 112: "retirada de item", 116: "tirar invisibilidade", 119: "reflexos", 124: "teleporte", 129: "ajuda", 130: "bênção", 131: "canto", 132: "atributos elevados", 133: "sorte", 136: "ficar visível", 137: "canto maléfico", 145: "bloqueio de magia",
         148: "magia num ponto", 153: "santuário", 159: "reflexos", 161: "tirar o medo", 162: "soltar paralisado", 163: "livre movimento", 166: "mudança de resistência à magia", 192: "familiar", 193: "ver invisível", 212: "liberdade", 218: "pele de pedra", 219: "proteção contra tipo", 220: "retirada por escola",
         221: "retirada por tipo", 224: "devolver níveis", 229: "retirada por escola", 230: "retirada por tipo", 231: "parada do tempo", 232: "contingência", 236: "imagem projetada", 240: "remoção de desenho", 242: "tirar confusão", 243: "perda de cargas", 244: "perda de magias", 246: "criatura sem dano", 248: "efeito no golpe",
         271: "sumir da tela", 272: "efeito repetido", 273: "dissipar nuvem", 283: "efeito por alvo", 317: "pressa", 326: "efeitos em lista", 328: "marca de estado", 331: "evocação", 333: "carga estática", 335: "sete olhos", 337: "retirada de efeito", 365: "não ser selecionado", 262: "alcance da visão", 263: "golpe pelas costas",
         53: "troca de corpo", 123: "retirada de item", 144: "botão bloqueado", 171: "ganhar poder", 172: "perder poder", 206: "proteção contra magia", 214: "escolher magia", 233: "perícia", 245: "verificação de combate", 249: "efeito no disparo", 250: "sorte no dano", 73: "mudança de dano", 1: "mudança de ataques",
         127: "evocação", 67: "evocação", 200: "devolver magia", 201: "absorver magia", 247: "ataque de magia", 65: "borrão", 81: "cura de surdez", 75: "cura de cegueira", 77: "cura da mente", 48: "tirar silêncio", 46: "tirar atordoamento", 43: "voltar da pedra", 23: "mudança de moral", 106: "mudança de moral", 208: "limite de vida",
         278: "mudança de acerto", 325: "mudança de salvamento", 189: "tempo de lançar", 188: "aura limpa", 190: "rapidez da arma", 254: "retirada de efeito mágico", 268: "ver o mapa", 293: "roteiro fora da tela", 301: "acerto crítico", 324: "imunidade por condição", 318: "imunidade por condição", 319: "limite de uso", 341: "efeito no crítico", 344: "encanto contra tipo", 94: "embriaguez", 102: "imunidade por nível", 205: "imunidade por tipo", 264: "largar a arma no pânico", 274: "teleporte até um inimigo", 290: "troca de título", 294: "tempo entre falas",
         298: "teleporte de cena", 299: "escudo do caos", 302: "usar qualquer item", 304: "ressurreição em grupo", 307: "rastrear", 308: "proteção contra rastreio", 311: "desejo ao acaso", 312: "sequestro", 313: "marca de talento alto", 314: "pele de pedra de golem", 320: "mudança de clima", 309: "variável de roteiro",
         295: "morte sem corpo", 82: "troca de roteiro", 187: "variável de roteiro", 282: "marca de roteiro", 265: "variável de roteiro", 7: "cor", 8: "cor", 9: "cor"}}
CALADO = {**dict.fromkeys(h.VISUAL | {53, 170, 271, 287, 155, 156, 105}, "desenho, som, cor ou mensagem"), 82: "roteiro", 103: "nome", 107: "retrato", 110: "vazio no motor", 113: "vazio no motor", 114: "vazio no motor", 118: "vazio no motor", 121: "vazio no motor", 152: "filme",
          172: "tira poder antigo", 180: "aviso de uso", 181: "limite de equipamento", 183: "marca", 187: "variável de roteiro", 194: "conversa", 233: "perícia de arma (é da classe)", 265: "variável de roteiro", 282: "marca de roteiro", 309: "variável de roteiro",
          313: "marca de talento alto", 319: "limite de quem usa o item", 321: "tira a cópia anterior dele mesmo", 328: "marca de estado que outros poderes consultam", 334: "marca", 337: "tira efeito", 220: None, 230: None, 221: None, 229: None}
CALADO = {k: v for k, v in CALADO.items() if v and k not in PURO.keys() - {53, 170, 271, 287, 155, 156, 105, 82}}
QUANDO = {0: "ao ser atingido", 1: "ao ver um inimigo", 2: "abaixo de 50% da vida", 3: "abaixo de 25% da vida", 4: "abaixo de 10% da vida", 5: "ao ficar indefeso", 6: "ao ser envenenado", 7: "ao ser atacado", 8: "com alguém a até 4 pés", 9: "com alguém a até 10 pés",
          10: "a cada tantos segundos ({x})", 11: "ao sofrer dano", 12: "ao matar alguém", 13: "em certa hora do dia ({x})", 14: "com alguém a até {x} pés", 15: "com alguém no estado {x}", 16: "ao morrer", 17: "quando alguém morre", 18: "ao ser expulso", 19: "abaixo de {x} de vida", 20: "abaixo de {x}% da vida", 21: "com o estado {x}"}
CONDICAO = {0: "todos", 3: "quem é imune a fogo", 4: "quem não é imune a fogo", 13: "criatura grande", 14: "criatura pequena ou média", 25: "quem é imune a frio", 26: "quem não é imune a frio", 41: "quem tem a mesma moral de quem lançou", 42: "quem tem outra moral",
            43: "si mesmo", 44: "os outros", 63: "quem escapa por evasão", 77: "quem é imune a veneno", 98: "quem não foi evocado", 182: "quem está com outra forma"}
ESTADO = {1: "sono", 2: "fúria", 4: "pânico", 8: "atordoamento", 0x10: "invisibilidade", 0x20: "indefeso", 0x40: "morte por congelamento", 0x80: "petrificação", 0x800: "morte", 0x1000: "silêncio", 0x2000: "encanto", 0x4000: "veneno", 0x8000: "pressa", 0x10000: "lentidão", 0x20000: "infravisão", 0x40000: "cegueira",
          0x200000: "indetecção", 0x400000: "invisibilidade melhorada", 0x800000: "bênção", 0x80000000: "confusão"}
ESTATISTICA = {0: "vida", 0x115: "número de evocados", 0x116: "capítulo", 14: "resistência a fogo", 15: "resistência a frio", 36: "Força", 37: "Força excepcional", 74: "resistência a veneno", 107: "perícia com funda", 68: "nível da segunda classe", 34: "nível", 59: "mudança de forma", 152: "o kit"}
BICHO = {0: "de encanto até +{n}", 1: "mágicas", 2: "não mágicas", 3: "de prata", 4: "que não sejam de prata", 5: "sem prata nem magia", 6: "de duas mãos", 7: "de uma mão", 8: "amaldiçoadas", 9: "não amaldiçoadas", 10: "de ferro frio", 11: "que não sejam de ferro frio"}


def tempo(s):
    s = round(s, 1)
    return f"{s / 6:g} rodada{'s' * (s != 6)}" if s % 6 == 0 else f"{s:g} s"


ATRASO = "depois de "


def momentos(q):
    """[(numero, unidade) ou None] -> 'na hora e depois de 1, 2 e 3 rodadas'"""
    n = [x for x in q if x]
    if not n:
        return ""
    partes = []
    for u in ("s", "rodada"):
        v = sorted({x for x, y in n if y.startswith(u)})
        if v:
            passo = {round(b - a, 1) for a, b in zip(v, v[1:])}
            fala = f"{v[0]:g} a {v[-1]:g}, de {passo.pop():g} em {round(v[1] - v[0], 1):g}," if len(v) > 3 and len(passo) == 1 else " e ".join(filter(None, [", ".join(f"{x:g}" for x in v[:-1]), f"{v[-1]:g}"]))
            partes.append(fala + (" s" if u == "s" else " rodada" if v == [1] else " rodadas"))
    return ("na hora e " if None in q else "") + ATRASO + " e ".join(partes)


def faixas(ns):
    """[1, 2, 3, 7] -> '1 a 3, 7'"""
    out = []
    for n in sorted(set(ns)):
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(str(a) if a == b else f"{a} a {b}" for a, b in out)


def compacta(v):
    """lista de frases sem repetir o comeco: projeteis em faixas, 'imune a' uma vez so, a mesma magia com varios codigos junta"""
    v, out = list(dict.fromkeys(v)), []
    for inicio in ("imune a projétil ", "devolve a quem lançou: projétil "):
        ns = [int(x[len(inicio):]) for x in v if x.startswith(inicio)]
        if ns:
            v = [x for x in v if not x.startswith(inicio)]
            out.append(f"{inicio.replace('projétil', 'projéteis' if len(ns) > 1 else 'projétil')}{faixas(ns)} (números da PROJECTL)")
    por_tipo = [x for x in v if re.match(r"dano [+-]\d+ contra ", x)]
    if len(por_tipo) > 6:  # a tabela 44 do livro: dado maior contra criatura grande, um efeito por especie
        ns = [int(x.split()[1]) for x in por_tipo]
        v = [x for x in v if x not in por_tipo] + [f"dano {min(ns):+d}{f' a {max(ns):+d}' if max(ns) != min(ns) else ''} conforme a espécie do alvo ({len(por_tipo)} espécies; o dado contra criatura grande)"]
    por_valor = collections.defaultdict(list)
    for x in v:
        if m := re.fullmatch(r"resistência a (?!magia)(.+?) ([+-]?\d+%.*)", x):
            por_valor[m[2]].append((m[1], x))
    for valor, xs in por_valor.items():
        if len(xs) > 1:
            onde = v.index(xs[0][1])
            v[onde] = f"resistência a {', '.join(a for a, _ in xs[:-1])} e {xs[-1][0]} {valor}"
            v = [x for x in v if x not in {b for _, b in xs[1:]}]
    im = [x[8:] for x in [*v, *out] if x.startswith("imune a ")]
    fica = [x for x in [*v, *out] if not x.startswith("imune a ")]
    return fica + (["imune a " + ", ".join(mesmos(im))] if im else [])


def mesmos(im):
    """'Bola de Fogo (`A`)', 'Bola de Fogo (`B`)' -> 'Bola de Fogo (`A`, `B`)'; armas de encanto ate +1, +2, +3 -> so a maior"""
    g, armas = {}, [int(x.rpartition("+")[2]) for x in im if re.fullmatch(r"armas de encanto até \+\d+", x)]
    nivel = [int(x[16:]) for x in im if re.fullmatch(r"magias de nível \d", x)]
    im = [x for x in im if not re.fullmatch(r"magias de nível \d", x)] + ([f"magias de nível {faixas(nivel)}"] if nivel else [])
    for x in im:
        if re.fullmatch(r"armas de encanto até \+\d+", x) and int(x.rpartition("+")[2]) < max(armas):
            continue
        m = re.fullmatch(r"(.+) \((`[^`]+`)\)", x)
        g.setdefault(m[1] if m else x, []).extend([m[2]] if m else [])
    return [k + (f" ({', '.join(dict.fromkeys(c))})" if c else "") for k, c in g.items()]


class Guia:
    def __init__(self, jogo):
        self.l = l = Leitor(Path(jogo))
        self.pt = json.loads((DOCS / "catalogo-pt.json").read_text(encoding="utf-8"))
        self.pt["racas"], self.pt["classes"] = {**RACAS, **self.pt["racas"]}, {**CLASSES, **self.pt["classes"]}
        self.ids = {n: ids(l, n) for n in ("ea", "general", "race", "class", "specific", "gender", "align", "kit", "animate", "projectl", "splstate")}
        self.saga = pc.Saga.__new__(pc.Saga)
        self.poder_de = {}
        for x in l.ler("spell", "ids").decode("latin1").splitlines():
            p = x.split()
            if len(p) > 1 and p[0].isdigit() and int(p[0]) // 1000 in pc.LISTA:
                self.poder_de[int(p[0])] = f"{pc.LISTA[int(p[0]) // 1000]}{int(p[0]) % 1000:03d}"
        self.tem = {e: set(l.nomes(e)) for e in ("spl", "eff", "itm", "cre")}
        self.prot = [x.split() for x in l.ler("splprot", "2da").decode("latin1").splitlines()[3:]]
        self.guarda, self.falta = {}, collections.Counter()

    def lembra(self, chave, faz):
        if chave not in self.guarda:
            self.guarda[chave] = faz()
        return self.guarda[chave]

    # ---- leitura
    def spl(self, n):
        def ler():
            d = self.l.ler(n, "spl") if n in self.tem["spl"] else b""
            return (d, h.magia(d)) if d[:4] == b"SPL " and len(d) >= 0x72 else None
        return self.lembra(("spl", n), ler)

    def eff(self, n):
        return self.lembra(("eff", n), lambda: h.efeito_v2(d) if n in self.tem["eff"] and len(d := self.l.ler(n, "eff")) >= 0x4C else None)

    def nome_spl(self, n):
        s = self.spl(n)
        return self.l.txt(struct.unpack_from("<i", s[0], 8)[0]).strip() if s else ""

    def nome_cre(self, n):
        d = self.l.ler(n, "cre") if n in self.tem["cre"] else b""
        return self.l.txt(struct.unpack_from("<i", d, 8)[0]) if len(d) > 12 else ""

    def nome_itm(self, n):
        d = self.l.ler(n, "itm") if n in self.tem["itm"] else b""
        return (self.l.txt(struct.unpack_from("<i", d, 0xC)[0]) or self.l.txt(struct.unpack_from("<i", d, 8)[0])) if len(d) >= 0x72 else ""

    def nome_ids(self, arq, v):
        s = self.ids[LISTA_IDS[arq]].get(v, "") if arq in LISTA_IDS else ""
        return self.pt["racas"].get(s) or self.pt["classes"].get(s) or RACAS.get(s) or GERAL.get(s) or s.replace("_", " ").lower() or f"{LISTA_IDS.get(arq, 'lista')} {v}"

    def condicao(self, linha, valor=0, fundo=0):
        """a linha da SPLPROT.2DA em palavras: a quem vale"""
        try:
            stat, v, rel = (0 if y == "*" else int(y, 0) for y in self.prot[linha][1:4])
        except (ValueError, IndexError):
            return f"a condição {linha} da SPLPROT"
        if linha in CONDICAO:
            return CONDICAO[linha]
        v = valor if v in (-1, 0xFFFFFFFF) else v
        nao = "quem não é " if rel == 5 else ""
        if stat in (0x103, 0x104) and fundo < 6:  # juncao de duas linhas: "uma ou outra" e o contrario
            x = " ou ".join(dict.fromkeys((self.condicao(v, 0, fundo + 1), self.condicao(rel, 0, fundo + 1))))
            return x if stat == 0x103 else f"quem não está em ({x})"
        por = {0x10A: 2, 0x10B: 3, 0x10C: 4, 0x10D: 5, 0x10E: 6, 0x10F: 7}.get(stat)
        if por:
            return "todos" if not v and rel == 4 else nao + self.nome_ids(por, v)
        if stat == 0x110:
            x = {1: "neutro", 2: "bom", 3: "mau", 0x10: "leal", 0x20: "neutro entre lei e caos", 0x30: "caótico"}.get(v, f"tendência {v}")
            x = "leal" if "LAWFUL" in self.prot[linha][0] else x
            return ("quem não é " if "!=" in self.prot[linha][0] else "") + x
        if stat == 0x111:
            return ("quem não está em " if rel in (9, 11) else "quem está em ") + (" ou ".join(x for k, x in ESTADO.items() if v & k) or f"estado {v}")
        if stat == 0x112:
            return ("quem não está com o estado " if rel == 5 else "quem já está com o estado ") + f"{v} {self.ids['splstate'].get(v, '')}".strip()
        if stat in (0x113, 0x114):
            return ("quem não é " if rel == 5 else "") + ("aliado" if stat == 0x113 else "inimigo")
        sinal = {0: "até", 1: "igual a", 2: "menor que", 3: "maior que", 4: "a partir de", 5: "diferente de"}.get(rel, "relação " + str(rel))
        return f"quem tem {ESTATISTICA.get(stat, f'a estatística {stat}')} {sinal} {v}"

    # ---- efeito em palavras
    def filtro(self, e):
        """de quem o efeito cuida, nos que olham o tipo do alvo (IDS)"""
        return "" if not e["p1"] or e["p2"] not in LISTA_IDS or e["p2"] == 2 else self.nome_ids(e["p2"], e["p1"])

    def num(self, e, nome):
        p1, p2 = e["p1"], e["p2"] & 0xFFFF
        por = "%" if e["op"] in {27, 28, 29, 30, 31, 84, 85, 86, 87, 88, 89, 166, 173, 59, 90, 91, 92, 275, 276, 277} else ""
        if e["dados"][0] and e["dados"][1] and e["op"] in (18, 44, 10, 15):
            return f"{nome} {e['dados'][0]}d{e['dados'][1]}{f'{p1:+d}' if p1 else ''}"
        return f"{nome} {p1}{por} (fixo)" if p2 in (1, 4) else f"{nome} × {p1}%" if p2 in (2, 5) else f"{nome} {p1:+d}{por}"

    def cada(self, e, verbo):
        """veneno, doenca e regeneracao: p2 diz o ritmo"""
        p1, k = e["p1"], e["p2"]
        return verbo.format("1 por segundo" if k in (0, 1) else f"{p1} por segundo" if k == 2 else f"1 a cada {tempo(p1)}" if k == 3 else str(p1))

    def frase(self, e, fundo=0, pai=""):
        """o que o efeito faz, sem duracao nem salvamento; '' = nada que mude a luta"""
        op, p1, p2, rec = e["op"], e["p1"], e["p2"], e["rec"]
        if op in CALADO or op == 198 and p2 > 367 or op in (318, 324, 326) and "INCHADA" in self.prot[p2][0]:  # INCHADA: desvio do componente 1250 para a criatura que a dificuldade aumentou
            return ""
        if op == 0:
            t = [v for k, v in {1: "esmagamento", 2: "projétil", 4: "perfuração", 8: "corte"}.items() if p2 & k]
            return f"armadura {p1} (fixa)" if p2 & 16 else f"armadura {p1:+d} (positivo = melhor)" + (" contra " + ", ".join(t) if t else "")
        if op == 1:
            return f"{ATAQUES.get(p1, p1)} ataques por rodada" if p2 in (1, 3) else f"ataques por rodada × {p1}%" if p2 == 2 else f"{'+' if p1 >= 0 else ''}{ATAQUES.get(p1, p1)} ataques por rodada"
        if op in SOMA:
            if not p1 and p2 == 0 and not e["dados"][0]:
                return ""
            return self.num(e, SOMA[op]) + (f" ({h_escola(e['esp'])})" if op == 346 else "")
        if op == 12:
            modo, tipo = p2 & 0xFFFF, DANO.get(p2 >> 16 & 0xFFFF, "tipo " + str(p2 >> 16))
            q = (f"{e['dados'][0]}d{e['dados'][1]}" if e["dados"][0] and e["dados"][1] else "") + (f"{p1:+d}" if p1 and e["dados"][0] else str(p1) if p1 or not e["dados"][0] else "")
            if modo in (2, 3):
                return f"tira {p1}% da vida ({tipo})"
            return f"deixa a vida em {q}" if modo == 1 else "" if q == "0" else f"dano {q} de {tipo}" + (", e quem causou ganha essa vida" if e["esp"] & 9 else ", tirado da vida de quem causou para o alvo" if e["esp"] & 0x12 else "")
        if op == 17:
            q = (f"{e['dados'][0]}d{e['dados'][1]}" if e["dados"][0] and e["dados"][1] else "") + (f"{p1:+d}" if p1 and e["dados"][0] else str(p1) if p1 else "")
            return ("vida cheia" if p1 >= 100 and p2 & 0xFFFF == 2 else f"vida {q or 0} (fixa)" if p2 & 0xFFFF == 1 else f"vida em {q}%" if p2 & 0xFFFF == 2 else f"cura {q}") if q else ""
        if op == 25:
            return self.cada(e, "veneno: dano {}")
        if op == 78:
            return {4: f"doença: Força {-p1:+d}", 5: f"doença: Destreza {-p1:+d}", 6: f"doença: Constituição {-p1:+d}", 7: f"doença: Inteligência {-p1:+d}", 8: f"doença: Sabedoria {-p1:+d}", 9: f"doença: Carisma {-p1:+d}", 10: "doença: lentidão", 11: "mofo: 1d6 de dano",
                    12: f"mofo: {p1}d6 de dano, 1 dado a menos por rodada", 13: f"doença: Força, Destreza e Carisma {-p1:+d}, com lentidão"}.get(p2) or self.cada(e, "doença: dano {}")
        if op == 98:
            return self.cada(e, "regenera vida: {}")
        if op in (109, 175, 185):
            f = self.filtro(e)
            return ("paralisa" if op == 109 else "imobiliza") + (f" ({f})" if f else "")
        if op in (55, 238):
            f, nivel = self.filtro(e), e["dados"]
            return ("mata" if op == 55 else "desintegra") + (f" {f}" if f else "") + (f" de até {nivel[0]} níveis" if 0 < nivel[0] < 100 else "")
        if op in (126, 176):
            return f"velocidade {'+' if p2 == 0 and p1 >= 0 else ''}{p1}{'%' if p2 in (2, 5) else ' (fixa)' if p2 == 1 else ''}" if op == 126 or p2 else f"velocidade {p1:+d}"
        if op == 58:
            return "dissipa magia" + ("" if p2 & 0xFFFF == 0 else f" (nível {p1})" if p2 & 0xFFFF == 2 else " (compara o nível de quem lança)")
        if op == 60:
            return f"{p1}% de falha {('nas magias de mago', 'nas magias de sacerdote', 'nos poderes natos')[p2 % 3]}"
        if op in (42, 62):
            return f"{p1:+d} vaga de magia de {'mago' if op == 42 else 'sacerdote'}" + (" (dobra as vagas)" if not p2 else f", nível {', '.join(str(i + 1) for i in range(9) if p2 >> i & 1)}")
        if op in (67, 127, 331):
            n = self.nome_cre(rec)
            return f"chama {n or 'criatura'} (`{rec.upper()}`)" if op == 67 else f"chama criaturas da lista {rec.upper() or 'do jogo ' + str(p2)}"
        if op == 151:
            return f"troca a criatura por {self.nome_cre(rec) or 'outra'} (`{rec.upper()}`)"
        if op == 135:
            return f"toma a forma de {self.nome_cre(rec) or 'outra criatura'} (`{rec.upper()}`)" if rec else "volta à própria forma"
        if op in (111, 122, 255):
            g = self.golpes(rec, fundo + 1) if op == 111 and fundo < 2 else ""
            return f"{'põe na mão' if op == 111 else 'cria'} {self.nome_itm(rec) or 'item'} (`{rec.upper()}`)" + (f" [{g}]" if g else "") if rec else ""
        if op in (112, 123, 143):
            return f"{'põe no lugar de equipar' if op == 143 else 'tira'} o item `{rec.upper()}`" if rec else ""
        if op == 144:
            return "bloqueia um botão de ação (" + ("furtividade", "ladinagem", "magias", "magia rápida 1", "magia rápida 2", "magia rápida 3", "expulsar mortos-vivos", "conversar", "usar item", "item rápido 1", "canção", "item rápido 2", "item rápido 3", "poder nato", "achar armadilhas", "mochila")[p2 % 16] + ")"
        if op == 145:
            return "não lança magia de " + {0: "mago", 1: "sacerdote", 2: "poder nato"}.get(p2, "mago")
        if op in (146, 148, 147, 326, 333, 232, 402):
            return self.cita(e, fundo, pai)
        if op == 171:
            return ("" if e["tempo"] == 1 else "pode usar de novo") if rec == pai else f"ganha o poder {self.nome_spl(rec) or 'sem nome'} (`{rec.upper()}`)" if self.spl(rec) else ""
        if op in (177, 283, 248, 249, 272):
            if rec.upper() in REGRA:
                return REGRA[rec.upper()]
            e2 = self.eff(rec)
            x = self.inteira(e2, fundo + 1, pai) if e2 and fundo < 4 else ""
            if not x:
                return ""
            f = self.filtro(e) if op in (177, 283) else ""
            return f"em {f}: {x}" if f else x if op in (177, 283) else f"{'golpes corpo a corpo' if op == 248 else 'disparos'} também causam: {x}" if op != 272 else f"a cada {tempo(max(1, p1) if p2 in (3, 4) else 1)}: {x}"
        if op in (178, 179, 219, 344):
            f = self.nome_ids(p2, p1) if p1 else "todos"
            if op in (178, 179) and not e["esp"]:
                return ""
            return {178: f"acerto {e['esp']:+d} contra {f}", 179: f"dano {e['esp']:+d} contra {f}", 219: f"armadura e salvamentos +2 contra {f}", 344: f"arma vale como +{e['esp']} contra {f}"}[op]
        if op == 100:
            return f"protegido contra {self.nome_ids(p2, p1) if p1 else 'todas as criaturas'}"
        if op == 101:
            return "" if p2 in CALADO and p2 not in IMUNE or p2 in h.VISUAL or p2 > 367 else f"imune a {self.imune(p2)}"
        if op == 102:
            return f"imune a magias de nível {p1}"
        if op == 120:
            return "imune a armas " + BICHO.get(p2, str(p2)).format(n=p1)
        if op == 83:
            return f"imune a {self.projetil(p2)}"
        if op in (206, 318, 324):
            if rec == pai and rec:
                return "" if op == 206 else f"não pega {self.condicao(p2, p1)}"
            n = self.nome_spl(rec)
            return (f"imune a {n or 'efeito sem nome'} (`{rec.upper()}`)" + (f", se for {self.condicao(p2, p1)}" if op != 206 and p2 else "")) if self.spl(rec) else ""
        if op in (129, 130, 137, 131, 132, 133):
            return {129: f"ajuda: acerto, dano e salvamentos {p1:+d}, e {p1}d8 de vida", 130: f"bênção: acerto e dano {p1:+d}", 131: f"canto: sorte {p1:+d}", 137: f"canto maléfico: sorte {-p1:+d}", 132: f"Força, Constituição e Destreza {p1 if p1 >= 0 else 25}", 133: f"sorte {p1:+d}"}[op]
        if op == 159:
            return f"{p1} reflexos ilusórios"
        if op == 218:
            return "pele de pedra: " + (f"{e['dados'][0]}d{e['dados'][1]}{f'{p1:+d}' if p1 else ''}" if p2 and e["dados"][0] else str(p1)) + " golpes"
        if op in (197, 198, 199, 200, 202, 203, 207, 227, 228):
            return "devolve a quem lançou: " + {197: self.projetil(p2), 198: f"efeito de {self.imune(p2) if op == 198 else 0}", 199: f"magias de nível {p1}", 200: f"{p1} níveis de magia de nível {p2}", 202: f"escola {h_escola(p2)}", 203: f"tipo {secundario(p2)}", 207: f"{self.nome_spl(rec)} (`{rec.upper()}`)",
                                               227: f"{p1} da escola {h_escola(p2)}", 228: f"{p1} do tipo {secundario(p2)}"}[op]
        if op in (201, 204, 205, 223, 226, 259):
            return {201: f"absorve {p1} níveis de magia de nível {p2}", 204: f"imune à escola {h_escola(p2)}", 205: f"imune a magias do tipo {secundario(p2)}", 223: f"absorve {p1} da escola {h_escola(p2)}", 226: f"absorve {p1} do tipo {secundario(p2)}",
                    259: f"absorve {p1} níveis de magia de nível {p2} e recupera magias"}[op]
        if op in (220, 221, 229, 230):
            return f"tira {'uma proteção' if op in (229, 230) else 'as magias'} {'da escola ' + h_escola(p2) if op in (220, 229) else 'do tipo ' + secundario(p2)}, até o nível {p1}"
        if op == 208:
            return f"a vida não cai abaixo de {p1 % 65536}" if p1 else ""
        if op == 214:
            return f"abre a lista de magias {rec.upper()}" if not p2 else "escolhe uma magia conhecida"
        if op == 216:
            return f"tira {p1} nível" if p1 == 1 else f"tira {p1} níveis"
        if op == 234:
            return "guarda uma magia para um momento marcado (contingência)"
        if op == 235:
            return ("puxa" if p2 in (3, 4) else "joga para longe") + " o alvo"
        if op == 239:
            return "vê ao longe"
        if op == 243:
            return f"gasta {p1} carga dos itens"
        if op == 244:
            return f"tira {p1} magia de mago decorada"
        if op == 251:
            return f"canção: {self.nome_spl(rec) or rec.upper()}"
        if op == 261:
            return f"recupera uma magia de nível até {p1}"
        if op == 269:
            return "tela tremida"
        if op == 329:
            return f"retarda o veneno (× {p1})"
        if op == 332:
            return f"dano de {({0: 'todo tipo', 1: 'fogo', 2: 'frio', 3: 'eletricidade', 4: 'ácido', 5: 'magia', 6: 'veneno', 7: 'corte', 8: 'perfuração', 9: 'esmagamento', 10: 'projétil'}).get(p2, p2)} {p1:+d}%"
        if op == 335:
            return f"olho mágico: a proteção da linha {p2} da 7EYES barra um ataque"
        if op == 341:
            x = self.oque(rec, fundo + 1) if fundo < 3 and self.spl(rec) else ""
            return f"no acerto crítico: {x}" if x else ""
        if op == 345:
            return "a arma vale como " + (f"+{p1}" if not p2 else BICHO.get(p2, str(p2)))
        if op in PURO:
            f = self.filtro({"p1": p1, "p2": 3}) if op == 5 else ""
            return PURO[op] + (f" ({f})" if f else "") + (f" de até {e['dados'][0]} níveis" if op in RESTRITO and 0 < e["dados"][0] < 100 and e["dados"][0] >= e["dados"][1] else "")
        self.falta[op] += 1
        return f"SEM TRADUÇÃO: efeito {op}"

    def imune(self, op):
        if op in IMUNE:
            return IMUNE[op]
        if op in SOMA:
            return "mudança de " + SOMA[op]
        if op in PURO or op in NOMES:
            return PURO.get(op) or NOMES[op]
        self.falta[101, op] += 1
        return f"SEM TRADUÇÃO: efeito {op}"

    def projetil(self, n):
        return f"projétil {n}"

    def cita(self, e, fundo, pai):
        """efeito que lanca outro .spl: o que o outro faz, ali mesmo"""
        rec = e["rec"] or (pai + "b" if e["op"] == 333 else "")
        if not self.spl(rec):
            return ""
        x = self.oque(rec, fundo + 1) if fundo < 3 and rec != pai else ""
        nome = self.nome_spl(rec)
        eu = x if not nome and x else f"{nome or 'poder'} (`{rec.upper()}`)" + (f" [{x}]" if x else "")
        if not nome and not x:
            return ""
        if e["op"] == 232:
            return f"{QUANDO.get(e['p2'], 'numa condição').format(x=e['esp'] if e['p2'] != 21 else self.ids['splstate'].get(e['esp'], e['esp']))}: {eu}"
        if e["op"] == 326 and e["p2"]:
            return f"em {self.condicao(e['p2'], e['p1'])}: {eu}"
        return f"{e['p1']} descargas de {eu}" if e["op"] == 333 else eu

    def fim(self, e, dono="spl"):
        """(chance; salvamento; duracao) do efeito, em palavras"""
        out, (b, c) = [], e["prob"]  # habilidades_originais guarda (menor, maior)
        q = c - b + 1 if b else c
        if 0 < q < 100:
            out.append(f"{q}% de chance")
        s = "/".join(v for k, v in SALVA.items() if e["save"] & k)
        if s:
            out.append(f"salvamento contra {s}{f' {e['bonus']:+d}' if e['bonus'] else ''} {'corta pela metade' if e['op'] == 12 and e['esp'] & 0x100 else 'evita metade' if e['op'] == 12 and e['esp'] & 0x200 else 'evita'}")
        t, d = e["tempo"], e["dur"]
        if d > 1000000 and t in (0, 10):  # o autor quis dizer "para sempre"
            t = 1
        if t in (0, 10) and d > 0 and e["op"] not in INSTANTE:
            out.append("por " + tempo(d / 15 if t == 10 else d))
        elif t in (3, 4, 5) and d > 0:
            out.append(ATRASO + tempo(d))
        elif t in (6, 7, 8) and d > 0:
            out.append(ATRASO + tempo(d / 15))
        elif t in (1, 9) and dono == "spl" and e["op"] not in INSTANTE | {101}:
            out.append("sem prazo")
        return "; ".join(out)

    def inteira(self, e, fundo=0, pai=""):
        x, f = self.frase(e, fundo, pai), self.fim(e)
        return f"{x} ({f})" if x and f else x

    def junta(self, efs, fundo=0, pai="", dono="spl", proprio=False):
        """lista de efeitos numa frase so: os que tem a mesma chance, salvamento e duracao ficam juntos"""
        g, fora = {}, []
        marcas = {f"quem já está com o estado {f'{e2["p2"]} {self.ids["splstate"].get(e2["p2"], "")}'.strip()}" for e2 in efs if e2["op"] == 328}
        for e in efs:
            x = self.frase(e, fundo, pai)
            if x.startswith("não pega "):
                y = "quem já está sob ele (não acumula)" if x[9:] in marcas else x[9:]
                q = e["prob"][1] - e["prob"][0] + bool(e["prob"][0])
                y += f" ({q}% das vezes)" if 0 < q < 100 else ""
                fora += [y] if y not in fora else []
            elif x:
                k = "em si, " if not proprio and e["alvo"] in (1, 9) else "", self.fim(e, dono)
                if x not in g.setdefault(k, []):
                    g[k].append(x)
        # mesmo efeito em varios momentos: uma vez so, com a lista dos momentos
        junto = {}
        for (o, f), v in g.items():
            m = re.search(rf"(?:; )?{ATRASO}([\d.]+) (rodadas?|s)$", f)
            base, quando = (f[:m.start()], (float(m[1]), m[2])) if m else (f, None)
            junto.setdefault((o, base, tuple(compacta(v))), []).append(quando)
        out = []
        for (o, f, v), q in junto.items():
            f = "; ".join(x for x in (f, momentos(q)) if x)
            out.append(f"{o}{', '.join(v)}" + (f" ({f})" if f else ""))
        return "; ".join(out + ([f"não pega: {', '.join(fora)}"] if fora and out else []))

    # ---- poder
    def oque(self, n, fundo=0):
        """o que o .spl faz; se cresce com o nivel, a primeira e a ultima forma"""
        def faz():
            _, m = self.spl(n)
            if not m["niveis"]:
                return self.junta(m["globais"], fundo, n)
            textos = []
            for nivel, c, efs in (m["niveis"][0], m["niveis"][-1]):
                textos.append((nivel, self.junta(m["globais"] + efs, fundo, n, proprio=c["alvo"] in (5, 7))))
            (_, x), (b, y) = textos
            return x if x == y else f"{x or 'nada'}. **No nível {b}:** {y}" if fundo == 0 else y
        self.guarda.setdefault(("oque", n, fundo), "")  # ciclo: quem cita a si mesmo para aqui
        k = ("oque", n, fundo)
        if self.guarda[k] == "":
            self.guarda[k] = faz()
        return self.guarda[k]

    def poder(self, n):
        d, m = self.spl(n)
        c = m["niveis"][0][1] if m["niveis"] else {"alvo": 5, "alcance": 0, "vel": 0, "proj": 0}
        r, poupa = raio(self.l, self.ids["projectl"], c["proj"])
        faz = self.oque(n)
        if not faz:
            faz = "só desenho, som ou marca de roteiro: não muda a luta"
        tipo = struct.unpack_from("<H", d, 0x1C)[0]
        como = [TIPO.get(tipo, str(tipo)) + (f" nível {struct.unpack_from('<I', d, 0x34)[0]}" if tipo in (1, 2) else "")]
        como.append(ALVO.get(c["alvo"], "em si") + (f" a até {c['alcance']} pés" if c["alvo"] in (1, 4) and c["alcance"] else ""))
        if r:
            como.append(f"área de {r * 15 / 256:.0f} pés de raio" + (f" ({poupa})" if poupa else ""))
        como.append(f"tempo {c['vel']}")
        return {"codigo": n.upper(), "nome": self.nome_spl(n) or "(sem nome no jogo)", "como": "; ".join(como), "faz": faz}

    # ---- item
    def item(self, n):
        def ler():
            d = self.l.ler(n, "itm") if n in self.tem["itm"] else b""
            if d[:4] != b"ITM " or len(d) < 0x72:
                return None
            ho, hn, eo, ini, q = struct.unpack_from("<IHIHH", d, 0x64)
            efs = lambda i, k: [h.efeito(d, eo + 48 * (i + j)) for j in range(k) if eo + 48 * (i + j) + 48 <= len(d)]  # noqa: E731
            golpes = []
            for i in range(hn):
                p = ho + 56 * i
                if p + 56 <= len(d) and d[p] in (1, 2, 4):
                    lados, dados = d[p + 0x16], d[p + 0x18]
                    bonus, tipo, nf, k = struct.unpack_from("<hHHH", d, p + 0x1A)
                    golpes.append({"modo": d[p], "dado": f"{dados}d{lados}" if dados and lados else "", "bonus": bonus, "tipo": tipo, "acerto": struct.unpack_from("<h", d, p + 0x14)[0], "alcance": struct.unpack_from("<H", d, p + 0xE)[0], "efs": efs(k, nf)})
            return {"veste": efs(ini, q), "golpes": golpes, "encanto": struct.unpack_from("<I", d, 0x60)[0], "solta": bool(struct.unpack_from("<I", d, 0x18)[0] & 4), "cat": struct.unpack_from("<H", d, 0x1C)[0]}
        return self.lembra(("itm", n), ler)

    def golpes(self, n, fundo=0):
        """a arma em palavras: dado, tipo, encanto e o que o golpe causa"""
        def faz():
            it = self.item(n)
            if not it or not it["golpes"]:
                return ""
            out = []
            for g in it["golpes"]:
                dano = (g["dado"] + (f"{g['bonus']:+d}" if g["bonus"] else "")) or str(g["bonus"])
                x = ("" if g["modo"] == 1 else "arremesso " if g["modo"] == 2 else "disparo ") + f"{dano} de {GOLPE.get(g['tipo'], g['tipo'])}" + (f", acerto {g['acerto']:+d}" if g["acerto"] else "")
                if y := self.junta(g["efs"], fundo, dono="itm"):
                    x += f", e no golpe: {y}"
                if x not in out:
                    out.append(x)
            return (f"+{it['encanto']}, " if it["encanto"] else "") + " | ".join(out)
        return self.lembra(("golpes", n, min(fundo, 3)), faz)

    # ---- roteiro
    def roteiro(self, b):
        def faz():
            d, f = self.l.ler(b, "bcs"), set()
            for ac in pc.ACAO.findall(d):
                m = re.match(rb"(\d+)OB", ac)
                if m and int(m[1]) in ROTEIRO | APLICA:
                    resto = ac.rpartition(b"OB")[2]
                    ns = {x.decode("latin1").lower() for x in pc.ASPAS.findall(resto)} | {self.poder_de[int(k)] for k in pc.NUMERO.findall(resto.split(b'"')[0]) if int(k) in self.poder_de}
                    f |= {n for n in ns if self.spl(n) and self.oque(n)}  # sem efeito de luta e marca de cena, nao poder
            return frozenset(f)
        return self.lembra(("bcs", b), faz)

    # ---- ficha
    def permanentes(self, efs, d, fundo=0):
        """os efeitos que ficam sempre ligados, por dentro das magias e dos .eff que o item ou a ficha aplica nela mesma"""
        for e in efs:
            if e["tempo"] not in FIXO or e["prob"][1] < 100 or e["prob"][0] > 0:
                continue
            if e["op"] in (146, 326) and fundo < 3 and (s := self.spl(e["rec"])):
                if e["op"] == 326 and e["p2"] and not self.vale(e["p2"], e["p1"], d):
                    continue
                n = d[0x234]
                f = [x for x in s[1]["niveis"] if x[0] <= max(1, n)] or s[1]["niveis"][:1]
                yield from self.permanentes(s[1]["globais"] + (f[-1][2] if f else []), d, fundo + 1)
            elif e["op"] in (177, 283):
                e2 = self.eff(e["rec"])
                campo = {2: 0x270, 3: 0x271, 4: 0x272, 5: 0x273, 6: 0x274, 7: 0x275, 8: 0x27B}.get(e["p2"])
                if e2 and (not e["p1"] or campo and d[campo] == e["p1"]):
                    yield from self.permanentes([{**e2, "tempo": e["tempo"], "prob": (0, 100)}], d, fundo + 1)
            else:
                yield e

    def vale(self, linha, valor, d):
        """a condicao da SPLPROT vale para esta ficha? So as de tipo, raca, classe, sexo e tendencia; as outras mudam em jogo, e contam como nao"""
        try:
            stat, v, rel = (int(x, 0) for x in self.prot[linha][1:4])
        except (ValueError, IndexError):
            return False
        campo = {0x10B: 0x271, 0x10C: 0x272, 0x10D: 0x273, 0x10E: 0x274, 0x10F: 0x275}.get(stat)
        v = valor if v in (-1, 0xFFFFFFFF) else v
        return bool(campo) and (d[campo] == v if rel == 1 else d[campo] != v if rel == 5 else False)

    def ficha(self, n, d):
        so, io, iq = struct.unpack_from("<III", d, 0x2B8)
        veste, armas, ef = [], [], []
        for k in (*VESTE, *ARMAS):
            x = struct.unpack_from("<h", d, so + 2 * k)[0] if so + 2 * k + 2 <= len(d) else -1
            if 0 <= x < iq and io + 20 * x + 20 <= len(d) and (i := res(d[io + 20 * x:io + 20 * x + 8])) and self.item(i):
                (armas if k in ARMAS else veste).append((ESPACO[k], i))
        mao = struct.unpack_from("<h", d, so + 76)[0] if so + 78 <= len(d) else 0
        eo, eq = struct.unpack_from("<II", d, 0x2C4)
        if d[0x33] == 1:
            ef = [h.efeito_v2(b"\0" * 8 + d[eo + 264 * i:eo + 264 * i + 264]) for i in range(eq) if eo + 264 * (i + 1) <= len(d)]
        else:
            ef = [h.efeito(d, eo + 48 * i) for i in range(eq) if eo + 48 * (i + 1) <= len(d)]
        na_mao = [i for k, i in armas if k == f"arma {mao + 1}"] or [i for _, i in armas[:1]]
        sempre = list(self.permanentes(ef + [e for i in [x for _, x in veste] + na_mao for e in self.item(i)["veste"]], d))
        r = {op: struct.unpack_from("<b", d, p)[0] if p else 0 for op, (_, p) in RESISTE.items()}
        base = {op: v for op, v in r.items() if RESISTE[op][1]}
        for e in sempre:
            if e["op"] in r:
                r[e["op"]] = e["p1"] if e["p2"] == 1 else r[e["op"]] + e["p1"]
        imune, liga = [], []
        for e in sempre:
            if e["op"] in r or e["op"] in range(33, 38) or e["op"] == 325 or e["op"] in INSTANTE:  # o salvamento ja esta no numero da ficha ou e do nivel
                continue
            x = self.frase(e, 0, "")
            y = (imune if x.startswith("imune a ") else liga)
            x = x.removeprefix("imune a ")
            if x and x not in y:
                y.append(x)
        ko, kq, _, _, mo, mq = struct.unpack_from("<6I", d, 0x2A0)
        vezes = collections.Counter(res(d[mo + 12 * i:mo + 12 * i + 8]) for i in range(mq) if mo + 12 * i + 12 <= len(d))
        conhece = {res(d[ko + 12 * i:ko + 12 * i + 8]) for i in range(kq) if ko + 12 * i + 12 <= len(d)}
        poderes = {x: vezes[x] for x in sorted(conhece | set(vezes)) if self.spl(x)}
        roteiros = [b for p in range(0x248, 0x270, 8) if (b := res(d[p:p + 8])) and self.roteiro(b)]
        nivel = max(d[0x234], *(d[p] for p in (0x235, 0x236) if d[p] < 100), 0)
        return {"arquivo": n, "nome": self.l.txt(struct.unpack_from("<i", d, 8)[0]).strip(), "raca": d[0x272], "classe": d[0x273], "geral": d[0x271], "nivel": nivel, "vida": struct.unpack_from("<H", d, 0x26)[0], "xp": struct.unpack_from("<I", d, 0x14)[0],
                "ca": struct.unpack_from("<h", d, 0x46)[0], "tac0": struct.unpack_from("<b", d, 0x52)[0], "ataques": str(ATAQUES.get(d[0x53], d[0x53])), "corpo": struct.unpack_from("<I", d, 0x28)[0],
                "salva": tuple(d[0x54:0x59]), "atributos": (d[0x238], d[0x23C], d[0x23D], d[0x23A], d[0x23B], d[0x23E]), "resiste": r, "resiste_ficha": base, "chance_zero": any(e["op"] == 292 and e["prob"] == (0, 0) for e in ef),
                "imune": tuple(sorted(imune, key=lambda x: ("`" in x, x))), "sempre": tuple(liga), "armas": tuple(dict.fromkeys(na_mao + [i for _, i in armas])), "veste": tuple(sorted({(k, i) for k, i in veste if self.importa(i)})),
                "poderes": poderes, "roteiros": tuple(dict.fromkeys(roteiros)), "efeitos": tuple(self.codigo(e) for i, e in enumerate(ef) if e["tempo"] in FIXO and e["prob"] == (0, 100) and self.frase(e) and e["op"] not in range(33, 38) and (e["op"] in r or e not in ef[:i]))}

    def importa(self, i):
        """item vestido que da alguma coisa alem de armadura"""
        return bool(self.junta(self.item(i)["veste"], 0, dono="itm"))

    def do_item(self, i):
        """as frases do que um item vestido deixa ligado (sem o 'imune a')"""
        def faz():
            f = set()
            for e in self.permanentes(self.item(i)["veste"], bytes(0x2D4)):
                f.add(self.frase(e).removeprefix("imune a "))
            return f - {""}
        return self.lembra(("doitem", i), faz)

    @staticmethod
    def codigo(e):
        return "/".join(map(str, (e["op"], e["p1"], e["p2"], *([e["rec"].upper()] if e["rec"] or e["esp"] else []), *([e["esp"]] if e["esp"] else []))))

    def levantar(self):
        """{(raca, classe, nome): [fichas]} de todo tipo de monstro"""
        tipos = collections.defaultdict(list)
        for n in sorted(self.tem["cre"]):
            d = self.l.ler(n, "cre")
            if d[:8] != b"CRE V1.0" or len(d) < 0x2D4:
                continue
            if d[0x272] in GENTE and (d[0x273] < 101 or self.ids["class"].get(d[0x273], "") in CLASSE_DE_GENTE or d[0x273] not in self.ids["class"]):
                continue
            f = self.ficha(n, d)
            tipos[f["raca"], f["classe"], f["nome"]].append(f)
        return tipos


# vigia que os componentes da casa poem na arma: e regra de todos, nao poder do monstro
REGRA = {**dict.fromkeys(("UVF2V",), "a arma de duas mãos soma mais Força ao dano (regra da casa)"), **dict.fromkeys(("UVFLVD", "UVFLVQ"), "a Força soma ao dano de longe (regra da casa)"),
         **dict.fromkeys(("UVF3V", "UVF3W"), "a Força soma mais uma vez no arremesso (regra da casa)"), "UVFLVF": "a funda ganha meio ataque com 2 pontos de perícia (regra da casa)"}
INSTANTE = {2, 4, 11, 12, 13, 14, 17, 26, 32, 43, 46, 47, 48, 55, 58, 67, 68, 75, 77, 79, 81, 111, 112, 116, 122, 123, 124, 125, 127, 134, 146, 147, 148, 151, 161, 162, 164, 168, 171, 209, 211, 213, 220, 221, 224, 229, 230, 235, 238, 242, 243, 244, 255, 261, 270, 273, 316, 326, 331, 343}
RESTRITO = {5, 13, 24, 39, 45, 128}  # nesses o dado do efeito e o nivel maximo de quem ele pega


def h_escola(k):
    return pc.ESCOLA.get(k, str(k)) if k else "nenhuma"


def secundario(k):
    return SECUNDARIO[k] if k < len(SECUNDARIO) else f"número {k}"


# ---- texto
def faixa(v):
    a, b = min(v), max(v)
    return str(a) if a == b else f"{a} a {b}"


def assina(f):
    return tuple(f["resiste"].items()), f["imune"], f["sempre"], f["armas"], tuple(f["poderes"]), f["roteiros"], f["ca"], f["ataques"], f["corpo"]


def modelo(fs):
    """a ficha mais comum do tipo; no empate, a de nome mais curto"""
    c = collections.Counter(map(assina, fs))
    return min(fs, key=lambda f: (-c[assina(f)], len(f["arquivo"]), f["arquivo"]))


def resistencias(r):
    v = collections.defaultdict(list)
    for op, x in r.items():
        if x and op != 166:
            v[x].append(RESISTE[op][0])
    return ", ".join(f"{' e '.join([', '.join(n[:-1]), n[-1]] if len(n) > 1 else n)} {x}%" for x, n in sorted(v.items(), key=lambda t: -t[0])) or "nenhuma"


def difere(g, m, f):
    """o que a ficha f tem de diferente do modelo m, em palavras"""
    out = []
    r = {op: v for op, v in f["resiste"].items() if v != m["resiste"][op]}
    if r:
        out.append("resistência a " + ", ".join(f"{RESISTE[op][0]} {v}%" for op, v in r.items()))
    va, vb = [i for _, i in f["veste"] if i not in {j for _, j in m["veste"]}], [i for _, i in m["veste"] if i not in {j for _, j in f["veste"]}]
    da = [g.do_item(i) for i in va]
    db = [g.do_item(i) for i in vb]
    if va or vb:  # o item explica as imunidades dele: elas estao na secao dos itens
        out.append(" e ".join([f"veste {', '.join(f'`{i.upper()}`' for i in dict.fromkeys(va))}"] * bool(va) + [f"não veste {', '.join(f'`{i.upper()}`' for i in dict.fromkeys(vb))}"] * bool(vb)))
    for k, mais, menos in (("imune", "também imune a", "não é imune a"), ("sempre", "sempre", "sem")):
        junta = mesmos if k == "imune" else compacta
        a = junta([x for x in f[k] if x not in m[k] and not any(x in y for y in da)])
        b = junta([x for x in m[k] if x not in f[k] and not any(x in y for y in db)])
        out += [f"{mais} {', '.join(a)}"] * bool(a) + [f"{menos} {', '.join(b)}"] * bool(b)
    if f["armas"] != m["armas"]:
        out.append("ataca com " + (", ".join(arma(g, i) for i in f["armas"]) or "o punho"))
    a, b = [x for x in f["poderes"] if x not in m["poderes"]], [x for x in m["poderes"] if x not in f["poderes"]]
    out += [f"mais {', '.join(chama(g, x, f['poderes'][x]) if len(a) < 5 else f'`{x.upper()}`' for x in a)}"] * bool(a) + [f"sem {', '.join('`' + x.upper() + '`' for x in b)}"] * bool(b)
    if f["roteiros"] != m["roteiros"]:
        ma, mb = {x for b in f["roteiros"] for x in g.roteiro(b)}, {x for b in m["roteiros"] for x in g.roteiro(b)}
        if ma != mb:
            out.append("pelo roteiro: " + (poder_do_roteiro(g, f) or "nada"))
    if f["ca"] != m["ca"]:
        out.append(f"CA {f['ca']}")
    if f["ataques"] != m["ataques"]:
        out.append(f"ataques {f['ataques']}")
    if f["corpo"] != m["corpo"]:
        out.append(f"corpo {corpo(g, f['corpo'])}")
    return "; ".join(out)


def chama(g, n, vezes=0):
    return f"`{n.upper()}` {g.nome_spl(n) or '(sem nome)'}" + (f" ×{vezes}" if vezes > 1 else "")


def arma(g, i):
    return f"`{i.upper()}` [{g.golpes(i)}]" if g.golpes(i) else f"`{i.upper()}`"


def corpo(g, n):
    s = g.ids["animate"].get(n, "")
    return f"0x{n:04X}" + (f" {s}" if s else "")


def poder_do_roteiro(g, f):
    """pequeno: os poderes; grande: aponta para a secao dos roteiros"""
    soltos, grandes = [], []
    for b in f["roteiros"]:
        v = g.roteiro(b)
        if len(v) > CIRCULO_GRANDE:
            grandes.append(f"os {len(v)} do roteiro `{b.upper()}`")
        else:
            soltos += [x for x in sorted(v) if x not in soltos and x not in f["poderes"]]
    return ", ".join([chama(g, x) for x in soltos] + grandes)


def bloco(g, fs):
    m = modelo(fs)
    nome, classe = m["nome"] or "(sem nome no jogo)", g.ids["class"].get(m["classe"], str(m["classe"]))
    out = [f"### {nome}", "",
           f"Ficha `{m['arquivo'].upper()}`" + (f" e mais {len(fs) - 1}" if len(fs) > 1 else "") + f" · classe {g.pt['classes'].get(classe) or g.pt['racas'].get(classe) or classe} ({m['classe']}, {classe}) · nível {faixa([f['nivel'] for f in fs])} · vida {faixa([f['vida'] for f in fs])} · XP {faixa([f['xp'] for f in fs])} · CA {m['ca']} · TAC0 {m['tac0']} · "
           f"{m['ataques']} ataque{'' if m['ataques'] in ('1', '½') else 's'} · salvamentos {'/'.join(map(str, m['salva']))} · atributos {'/'.join(map(str, m['atributos']))}", "",
           f"- **Resistências:** {resistencias(m['resiste'])}. **Resistência à magia:** {m['resiste'][166]}%.", f"- **Imune a:** {', '.join(x[8:] if x.startswith('imune a ') else x for x in compacta(['imune a ' + x for x in m['imune']])) or 'nada'}."]
    if m["sempre"]:
        out.append(f"- **Sempre ligado:** {'; '.join(compacta(m['sempre']))}.")
    out.append(f"- **Ataques:** {'; '.join(arma(g, i) for i in m['armas']) or 'punho (sem arma na ficha)'}.")
    p = ", ".join(chama(g, x, v) for x, v in m["poderes"].items())
    r = poder_do_roteiro(g, m)
    out.append(f"- **Poderes:** {'na ficha: ' + p if p else ''}{'; ' if p and r else ''}{'pelo roteiro: ' + r if r else ''}{'' if p or r else 'nenhum'}.")
    por = [f"raça {m['raca']}", f"corpo {corpo(g, m['corpo'])}"]
    por += [f"{k} `{i.upper()}`" for k, i in m["veste"]] + ([f"arma `{'`, `'.join(i.upper() for i in m['armas'])}`"] if m["armas"] else [])
    so = {op: v for op, v in m["resiste_ficha"].items() if v != m["resiste"][op]}
    if so:
        por.append("resistência na ficha, sem o que os itens e efeitos somam: " + ", ".join(f"{RESISTE[op][0]} {v}%" for op, v in so.items()))
    if m["efeitos"]:
        por.append("efeitos " + ", ".join(m["efeitos"]))
    out.append(f"- **Para ser ele:** {'; '.join(por)}.")
    outros = collections.defaultdict(list)
    for f in fs:
        if x := difere(g, m, f):
            outros[x].append(f["arquivo"].upper())
    out += [f"- *Muda em* {', '.join(f'`{a}`' for a in v)}: {x}." for x, v in sorted(outros.items(), key=lambda t: t[1])]
    iguais = [f["arquivo"].upper() for f in fs if f is not m and not difere(g, m, f)]
    return out + ([f"- *Iguais:* {', '.join(f'`{a}`' for a in iguais)}."] if iguais else []) + [""]


COMO = """## Como fazer de um monstro um personagem

A linha **Para ser ele** de cada bloco traz tudo o que o jogo põe na ficha do monstro. Num personagem (EEKeeper ou outro editor, sempre numa cópia do save):

1. **Corpo e raça:** troque a aparência (Animation) pelo código `0x....` e a raça pelo número. A classe continua a do personagem: classe de monstro não sobe de nível.
2. **Resistências:** copie os números de *Resistências* e *Resistência à magia*. São o total, já com itens e efeitos. Se **Para ser ele** traz *resistência na ficha*, use esse número naquele tipo: o item ou o efeito soma o resto. Veneno e dano mágico não têm campo na ficha: vêm só de item ou efeito.
3. **Imunidades e o que está sempre ligado:** ponha os itens vestidos no espaço indicado. O que não vem de item está em *efeitos*, no formato `efeito/parâmetro 1/parâmetro 2/recurso/especial`, com duração permanente. Exemplo: `101/0/24` é imunidade (101) ao medo (24).
4. **Ataques:** ponha a arma natural no primeiro espaço de arma e copie os ataques por rodada. O dado, o encanto e o efeito do golpe já estão no item.
5. **Poderes:** cada código vai para a lista dele: `SPWI` no livro de mago, `SPPR` no de sacerdote, e o resto em poderes natos (Innate). O `×3` é quantas vezes por descanso. Os do roteiro também entram como poderes natos: o monstro os usa porque o roteiro manda, e no personagem quem manda é o jogador.
6. **O que cada poder faz** está na tabela *Poderes*, no fim. A força segue o nível de quem lança.

Aviso: um personagem com a ficha inteira de um monstro forte quebra a lei do equilíbrio (P341). Este guia diz o que o monstro tem, não o que é justo dar a um jogador; as raças já convertidas pelo livro estão em `RACAS-JOGAVEIS.md` e `RACAS-TRACOS.md`.
"""


def documento(g, tipos):
    poderes = usados(g, tipos)
    racas = collections.defaultdict(list)
    for (r, c, n), fs in tipos.items():
        racas[r].append((n == "", n.lower(), c, fs))
    titulo = {r: raca(g, r) for r in racas}
    total = sum(map(len, tipos.values()))
    chance = sum(f["chance_zero"] for fs in tipos.values() for f in fs)
    out = ["# Guia das habilidades de cada monstro (P395)", "", "Gerado por `python3 ferramentas/guia_monstros.py JOGO --md docs/GUIA-MONSTROS.md`; não editar à mão.", "",
           f"**{len(racas)} raças de monstro, {len(tipos)} tipos** (raça, classe e nome na tela), {total} fichas lidas, {len(poderes)} poderes explicados. Tudo saiu dos arquivos do jogo; o significado de cada efeito é o do IESDP (https://gibberlings3.github.io/iesdp/opcodes/bgee.htm).", "",
           "Como ler: CA menor é melhor; TAC0 menor é melhor; salvamentos na ordem morte/varinha/petrificação/sopro/feitiço; atributos na ordem Força/Destreza/Constituição/Inteligência/Sabedoria/Carisma. Uma rodada = 6 segundos. Resistência negativa = sofre mais. "
           f"Com 100% ou mais, aquele dano não fere. Um efeito de ficha gravado com chance zero não entra (é o caso da imunidade a golpe pelas costas, efeito 292, em {chance} fichas: FALTA FONTE de o jogo respeitar essa chance).  O bloco descreve a ficha mais comum do tipo; *Muda em* diz o que as outras têm de diferente.", "", COMO, "## Índice", ""]
    ordem = sorted(racas, key=lambda r: (r in (0, 255), titulo[r].lower(), r))
    out += [f"- [{titulo[r]}](#raca-{r}): {len(racas[r])} tipos, {sum(len(x[3]) for x in racas[r])} fichas" for r in ordem] + ["- [Itens que os monstros vestem](#itens)", "- [Roteiros com muitos poderes](#roteiros)", "- [Poderes](#poderes)", ""]
    for r in ordem:
        out += [f'<a id="raca-{r}"></a>', "", f"## {titulo[r]} (raça {r}, {g.ids['race'].get(r, 'sem nome')})", ""]
        for *_, fs in sorted(racas[r], key=lambda x: x[:3]):
            out += bloco(g, fs)
    itens = sorted({i for fs in tipos.values() for f in fs for _, i in f["veste"]})
    out += ['<a id="itens"></a>', "", "## Itens que os monstros vestem", "", "Anéis, amuletos e peças que dão poder ou imunidade. É neles que o jogo guarda boa parte do que o monstro é.", "", "| Código | Nome | O que dá a quem veste |", "|---|---|---|"]
    out += [f"| `{i.upper()}` | {(g.nome_itm(i) or '(sem nome no jogo)').replace('|', '/')} | {g.junta(g.item(i)['veste'], 0, dono='itm', proprio=True).replace('|', '/')} |" for i in itens] + [""]
    grandes = sorted({b for fs in tipos.values() for f in fs for b in f["roteiros"] if len(g.roteiro(b)) > CIRCULO_GRANDE})
    out += ['<a id="roteiros"></a>', "", "## Roteiros com muitos poderes", "", "O roteiro escolhe entre estes; a criatura não precisa tê-los na ficha.", ""]
    out += [f"- `{b.upper()}` ({len(g.roteiro(b))}): " + ", ".join(chama(g, x) for x in sorted(g.roteiro(b))) for b in grandes]
    out += ["", '<a id="poderes"></a>', "", "## Poderes", "", "O que o arquivo de cada poder faz. *Como*: tipo, alvo, área e tempo de lançar em décimos de rodada.", "", "| Código | Nome | Como | O que faz |", "|---|---|---|---|"]
    out += [f"| `{p['codigo']}` | {p['nome'].replace('|', '/')} | {p['como']} | {p['faz'].replace('|', '/')} |" for p in poderes]
    return "\n".join(out) + "\n"


def raca(g, r):
    s = g.ids["race"].get(r, "")
    n = g.pt["racas"].get(s) or ("Raça 0 (ficha sem raça)" if not r else s.replace("_", " ").capitalize() or f"Raça {r}")
    return f"{n} com classe de monstro" if r in GENTE else n


def usados(g, tipos):
    ns = {x for fs in tipos.values() for f in fs for x in [*f["poderes"], *(y for b in f["roteiros"] for y in g.roteiro(b))]}
    return [g.poder(n) for n in sorted(ns)]


def conta(g, tipos, texto=None):
    """o que falta para o guia estar completo"""
    ps = usados(g, tipos)
    falta = {"efeitos sem tradução": len(g.falta), "poderes sem explicação": sum(not p["faz"] for p in ps), "racas sem nome em português": sum(g.ids["race"].get(r, "") not in g.pt["racas"] for r in {k[0] for k in tipos} if r)}
    if texto is not None:
        falta["fichas fora do guia"] = len({f["arquivo"].upper() for fs in tipos.values() for f in fs} - set(re.findall(r"`([^`]+)`", texto)))
        cods = set(re.findall(r"^\| `([^`]+)` \|", texto, re.M))
        falta["poderes fora da tabela"] = len({p["codigo"] for p in ps} - cods)
        falta["guia desatualizado"] = int(texto != documento(g, tipos))
    return ps, falta


# ---- a volta: do texto do guia para uma ficha
def receita(bloco_, roteiros):
    """o que UM bloco do guia manda por na ficha, lido so do texto. roteiros = {codigo: [poderes]} da secao dos roteiros"""
    linha = lambda ini: next((x for x in bloco_ if x.startswith(ini)), "")  # noqa: E731
    r = {"resiste": {}, "itens": [], "armas": [], "efeitos": [], "poderes": {}}
    cab = next(x for x in bloco_ if x.startswith("Ficha `"))
    r["arquivo"] = re.match(r"Ficha `([^`]+)`", cab)[1].lower()
    r["ca"], r["tac0"] = int(re.search(r"CA (-?\d+)", cab)[1]), int(re.search(r"TAC0 (-?\d+)", cab)[1])
    r["ataques"], r["salva"], r["atributos"] = re.search(r"· (\S+) ataques?", cab)[1], [int(x) for x in re.search(r"salvamentos (\S+)", cab)[1].split("/")], [int(x) for x in re.search(r"atributos (\S+)", cab)[1].split("/")]
    por_nome = {v[0]: k for k, v in RESISTE.items()}
    res_ = linha("- **Resistências:**")
    for nomes, v in re.findall(r"([a-zçãáéíóúêâõ ,]+?) (-?\d+)%", res_.split("**Resistência à magia")[0].partition(":** ")[2]):
        for n in re.split(r", | e ", nomes.strip(", ")):
            r["resiste"][por_nome[n]] = int(v)
    r["resiste"][166] = int(re.search(r"magia:\*\* (-?\d+)%", res_)[1])
    ele = linha("- **Para ser ele:**").removesuffix(".")
    r["raca"], r["corpo"] = int(re.search(r"raça (\d+)", ele)[1]), int(re.search(r"corpo 0x([0-9A-F]+)", ele)[1], 16)
    for parte in ele.split("; "):
        if m := re.fullmatch(rf"({'|'.join(ESPACO[k] for k in VESTE)}) `([^`]+)`", parte):
            r["itens"].append((ESPACO.index(m[1]), m[2].lower()))
        elif parte.startswith("arma "):
            r["armas"] = [x.lower() for x in re.findall(r"`([^`]+)`", parte)]
        elif parte.startswith("resistência na ficha"):
            r["resiste"].update({por_nome[n]: int(v) for n, v in re.findall(r"([^:,]+?) (-?\d+)%", parte.partition(": ")[2].replace(", ", ",")) for n in [n.strip()]})
        elif parte.startswith("efeitos "):
            r["efeitos"] = [x.split("/") for x in parte[8:].split(", ")]
    texto = linha("- **Poderes:**")
    for grande in re.findall(r"do roteiro `([^`]+)`", texto):
        r["poderes"].update(dict.fromkeys(roteiros[grande], 1))
        texto = texto.replace(f"do roteiro `{grande}`", "")
    for cod, resto in re.findall(r"`([^`]+)`([^`]*)", texto):
        m = re.search(r" ×(\d+)", resto)
        r["poderes"][cod.lower()] = int(m[1]) if m else 1
    return r


def ler_guia(texto):
    """{ficha modelo: receita} de todo bloco do guia"""
    roteiros = {m[1]: [x.lower() for x in re.findall(r"`([^`]+)`", m[2])] for m in re.finditer(r"^- `([^`]+)` \(\d+\): (.+)$", texto, re.M)}
    out = {}
    for b in re.split(r"^### ", texto, flags=re.M)[1:]:
        r = receita(b.split("\n"), roteiros)
        out[r["arquivo"]] = r
    return out


def montar(g, base, r):
    """a ficha base com a receita por cima. As tabelas novas vao para o fim do arquivo; a classe, o nivel, o nome e a experiencia da base ficam"""
    d = bytearray(base)
    struct.pack_into("<I", d, 0x28, r["corpo"])
    d[0x272] = r["raca"]
    for p in (0x46, 0x48):
        struct.pack_into("<h", d, p, r["ca"])
    struct.pack_into("<b", d, 0x52, r["tac0"])
    d[0x53] = {v: k for k, v in ATAQUES.items()}.get(r["ataques"]) or int(r["ataques"])
    d[0x54:0x59] = bytes(r["salva"])
    for p, v in zip((0x238, 0x23C, 0x23D, 0x23A, 0x23B, 0x23E), r["atributos"]):
        d[p] = v
    for op, (_, p) in RESISTE.items():
        if p:
            struct.pack_into("<b", d, p, r["resiste"].get(op, 0))
    # magias: conhecidas (12), circulos (16) e decoradas (12), na lista que o tipo do .spl pede
    conhece, circulo, decora = b"", b"", b""
    por = collections.defaultdict(list)
    for x, vezes in r["poderes"].items():
        k = g.spl(x)[0]
        tipo = {1: 1, 2: 0}.get(struct.unpack_from("<H", k, 0x1C)[0], 2)
        nivel = max(0, struct.unpack_from("<I", k, 0x34)[0] - 1) if tipo < 2 else 0
        conhece += struct.pack("<8sHH", x.upper().encode(), nivel, tipo)
        por[tipo, nivel] += [x] * vezes
    for (tipo, nivel), xs in sorted(por.items()):
        circulo += struct.pack("<HHHHII", nivel, len(xs), len(xs), tipo, len(decora) // 12, len(xs))
        decora += b"".join(struct.pack("<8sI", x.upper().encode(), 1) for x in xs)
    efs = b""
    for op, p1, p2, *resto in r["efeitos"]:
        e = bytearray(264)
        struct.pack_into("<IIIiIIIHH8s", e, 8, int(op), 1, 0, int(p1), int(p2), 9, 0, 100, 0, (resto[0].encode() if resto else b""))
        struct.pack_into("<i", e, 0x40, int(resto[1]) if len(resto) > 1 else 0)
        efs += bytes(e)
    d[0x33] = 1  # efeitos no formato de 264 bytes
    vagas, itens = [-1] * 38, b""
    for vaga, i in r["itens"] + [(9 + k, i) for k, i in enumerate(r["armas"])]:
        vagas[vaga] = len(itens) // 20
        itens += struct.pack("<8sHHHHI", i.upper().encode(), 0, 1, 0, 0, 1 | 8)  # identificado e preso
    def poe(campo, dados, tamanho):
        struct.pack_into("<II", d, campo, len(d), len(dados) // tamanho)
        d.extend(dados)
    poe(0x2A0, conhece, 12)
    poe(0x2A8, circulo, 16)
    poe(0x2B0, decora, 12)
    struct.pack_into("<I", d, 0x2B8, len(d))
    d.extend(struct.pack("<38hhh", *vagas, 0, 0))
    poe(0x2BC, itens, 20)
    poe(0x2C4, efs, 264)
    return bytes(d)


def pessoa(classe=2, nivel=1):
    """ficha minima de um humano, para a prova sem abrir o jogo. Classe e nivel mudam o que alguns itens dao (o arco da regra da casa pergunta a classe)"""
    d = bytearray(0x2D4)
    d[:8] = b"CRE V1.0"
    d[0x234], d[0x271], d[0x272], d[0x273], d[0x275], d[0x27B] = nivel, 1, 1, classe, 1, 0x22
    return bytes(d)


def provar(g, tipos, texto):
    """monta cada tipo SO com o que o guia diz, le a ficha montada e compara com a do monstro: {ficha: [campos que nao bateram]}"""
    receitas, ruim = ler_guia(texto), {}
    for fs in tipos.values():
        m = modelo(fs)
        if m["arquivo"] not in receitas:
            ruim[m["arquivo"]] = ["fora do guia"]
            continue
        f = g.ficha("prova", montar(g, pessoa(m["classe"], m["nivel"]), receitas[m["arquivo"]]))
        quer = {**m, "poderes": set(m["poderes"]) | {x for b in m["roteiros"] for x in g.roteiro(b)}}
        fez = {**f, "poderes": set(f["poderes"])}
        dif = [k for k in ("resiste", "imune", "sempre", "armas", "corpo", "raca", "ca", "tac0", "ataques", "salva", "atributos", "poderes") if (set(quer[k]) != set(fez[k]) if k in ("imune", "sempre") else quer[k] != fez[k])]
        if dif:
            ruim[m["arquivo"]] = dif
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path)
    ap.add_argument("--md", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--conferir", type=Path)
    ap.add_argument("--ver")
    ap.add_argument("--provar", type=Path, metavar="GUIA", help="monta cada tipo so com o texto do guia e compara com a ficha do monstro")
    ap.add_argument("--montar", nargs=3, metavar=("GUIA", "BASE.cre", "SAIDA.cre"), help="com --ver FICHA: poe a receita do guia numa copia da ficha de um personagem")
    a = ap.parse_args(argv)
    g = Guia(a.jogo)
    if a.montar:
        guia, base, saida = map(Path, a.montar)
        saida.write_bytes(montar(g, base.read_bytes(), ler_guia(guia.read_text(encoding="utf-8"))[a.ver.lower()]))
        print(saida, saida.stat().st_size, "bytes")
        return 0
    tipos = g.levantar()
    if a.provar:
        ruim = provar(g, tipos, a.provar.read_text(encoding="utf-8"))
        print(f"{len(tipos)} tipos montados so com o guia; {len(ruim)} diferem do monstro", dict(collections.Counter(k for v in ruim.values() for k in v)), dict(list(ruim.items())[:8]))
        return int(bool(ruim))
    if a.ver:
        fs = next((v for v in tipos.values() if any(f["arquivo"] == a.ver.lower() for f in v)), None)
        print("\n".join(bloco(g, fs)) if fs else "nao e ficha de monstro")
        return int(not fs)
    texto = documento(g, tipos) if a.md else a.conferir.read_text(encoding="utf-8") if a.conferir else None
    ps, falta = conta(g, tipos, texto)
    print(f"{len({k[0] for k in tipos})} racas, {len({k[:2] for k in tipos})} pares de raca e classe, {len(tipos)} tipos, {sum(map(len, tipos.values()))} fichas, {len(ps)} poderes ({sum(p['nome'].startswith('(sem') for p in ps)} sem nome no jogo)")
    print("falta:", falta, dict(g.falta) if g.falta else "")
    if a.md:
        a.md.write_text(texto, encoding="utf-8")
        print(f"{a.md}: {len(texto) // 1024} KB, {texto.count(chr(10))} linhas")
    if a.json:
        a.json.write_text(json.dumps({"tipos": [{"tipo": k, "fichas": v} for k, v in tipos.items()], "poderes": ps}, ensure_ascii=False), encoding="utf-8")
    return int(any(falta.values()))


if __name__ == "__main__":
    sys.exit(main())
