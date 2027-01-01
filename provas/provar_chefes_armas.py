#!/usr/bin/env python3
"""provar_chefes_armas.py - P314, numa COPIA _prova-*: uma equipe que so bate com armas de pericia fraca vence os chefes obrigatorios? (univo-core, 30/12/2026)

Seis pessoas no save contra os arquivos de verdade do chefe e de quem luta ao lado dele: cinco batem (tres guerreiros, um patrulheiro, um paladino) e o protagonista e um clerigo que fica atras, prepara a equipe e cura, sem bater nem lancar magia de ataque. Nao ha mago. A mesma equipe luta com a pericia mais forte do momento (forte): e o controle.
Curas: tantas por circulo quantas a mxsplprs.2da da ao nivel dele, menos as da preparacao; por ForceSpell, que nao se interrompe. Antes da luta cada um bebe Velocidade e Heroismo.
A primeira equipe (30/12, seis de espada na mao, sem cura) perdeu do Sarevok com qualquer arma.
  fraca vence                    provado
  fraca perde e a forte vence    achado de verdade: a arma pesa demais
  as duas perdem                 a prova e fraca, nao diz nada da arma
Nivel pela experiencia de cada jogo (XP), vida media do dado, Forca 18/75, Destreza e Constituicao 16. Arma: as que se alcancam ate ali sem passar pelo Luth (as do Vale so contam no Vale), que ferem o chefe, as melhores por armas_de_mao.py, uma diferente por pessoa.
Armadura completa comum, anel de protecao, escudo para quem usa uma mao (menos no caso arma unica, que e o estilo sem escudo) e pocoes de cura bebidas abaixo de metade da vida.
No Legado a equipe e o piloto sao os da tatica_legado.py (clerigo, tres que batem, dois magos na frente); --piloto-antigo joga la com a de cima.
Na copia do chefe muda so: nasce hostil; o Balthazar sem o roteiro da conversa; Isair e Madae com nome interno proprio e os roteiros que a area lhes da. A cena depois da morte do Belhifet do Vale so devolve o comando.
NAO e a luta na area dele: sem armadilha, reforco da area nem conversa. O Matador nao morre: vence quem o leva ao fim (DEFEATEDJON). Isair e Madae tambem nao (anel de vida minima): no jogo a cena do fim (63cFB05) vem quando UM deles cai abaixo de 25% da vida.
Uso: python3 provar_chefes_armas.py COPIA DESTINO [--chefes sarevok,balthazar] [--armas lanca,forte,arco] [--vezes 1] [--normal] [--listar] [--so-comparar]      ate ~6 min por luta, duas por vez
Saida 0 = toda arma fraca venceu todo chefe ao menos uma vez; 1 = a forte venceu e alguma fraca nao; 2 = falta prova
"""
import argparse
import re
import struct
import sys
from pathlib import Path

import arma_que_fere as fere
import armas_de_longe as longe
import armas_de_mao as mao
from armas_de_longe import SemLuth, chance
import provar_poderes_lancados as t
import salvaguarda_bhaal as salvaguarda
import tatica_legado as tl

ELMO, CORPO, ESCUDO, LUVAS, NO_ANEL, CINTO, BOTAS, ARMA1, RAPIDO = 0, 1, 2, 3, 4, 7, 8, 9, 18
ALJAVA = 13  # tres lugares
ARCO = "arco"  # --armas arco: a tatica do Rafael (P115, P118), os tres que batiam atiram. So no Legado, e fora da conta das fracas
TETO, MEIO, ATRAS = 300, (1155, 700), (1155, 860)
SEM_DOBRO = "Game Options/Suppress Extra Difficulty Damage"  # 01/01/2027, 03h48: foi a 1 no Baldur.lua pessoal, que a prova copia, e 28 lutas sairam com o dano dos inimigos pela metade dizendo "legado 1"
DIFICULDADE = ("Game Options/Difficulty Level=5", f"{SEM_DOBRO}=0")  # Insano. Sem a secao ela caia em Program Options, que o jogo nao le: as quatro primeiras lutas (30/12, 18h51) foram no nivel 2 e nao contam
LEGADO = (*DIFICULDADE, "Game Options/BD_NIGHTMARE_MODE=1")
TETO_LEGADO = 600  # segundos: la o inimigo tem o triplo da vida e mais
DIZ_DIFICULDADE = "uvLog('dificuldade ' .. tostring(Infinity_GetINIValue('Game Options','Difficulty Level',0)) .. ' legado ' .. tostring(Infinity_GetINIValue('Game Options','BD_NIGHTMARE_MODE',0)) .. ' semdobro ' .. tostring(Infinity_GetINIValue('Game Options','Suppress Extra Difficulty Damage',0))) "
LADO = 220  # os inimigos nascem a leste: ao norte (y 480) e muralha, e o Sarevok e o Isair ficaram presos num beco (30/12)
# No Legado, o palco de cada chefe como no jogo, onde ja foi medido. Sarevok (BG0125, lido em 31/12): a luta abre quando ele ENXERGA a equipe (Detect, uns 448 pontos), com Semaj e Tazok ao lado; Angelo e Diarmid
# entram pelas portas, uns 390 pontos dele, 3 s depois. Os cinco juntos a 220 eram mais duros que o jogo: os magos morriam aos 10 e 14 s
PALCO = {"sarevok": ((1800, 816), (1800, 976)), "balthazar": (MEIO, (985, 760)), **dict.fromkeys(("kieran", "vaarglan"), ((1800, 816), (1800, 976)))}  # (meio, atras): a praca a leste, com 800 pontos livres
NASCE = {"sarevok": ((420, 0, 0), (198, -317, 3000), (250, 230, 3000), (412, 57, 0), (378, 87, 0)),
         "kieran": ((220, -60, 0), (173, 53, 0), (413, 57, 0)),  # as distancias entre eles na ID9101.are
         "vaarglan": ((420, -60, 0), (187, 52, 0), (277, 34, 0), (193, -24, 0), (140, 25, 0), (211, 110, 0))}  # (x e y a partir do meio, ms de atraso), na ordem do CHEFES
PAREDE = {0, 8, 10, 12, 13}  # cores do mapa de passagem por onde ninguem anda
GENTE = (2, 12, 6, 2, 2)  # classe de quem bate; o protagonista e o clerigo
CLERIGO, MACA = 3, "BLUN04"
NOME_DA_CLASSE = {"MONK": "Monge", "THIEF": "Ladrao", "BEASTMASTER": "Mestre das Feras", "DIVINER": "Adivinhador", "MAGE": "Mago 3", "FIGHTER": "Guerreiro 2"}  # MAGE: o controle do adivinho, a ficha dele sem a marca de especialista (sem_especialidade)
NOME = {1: "mago", 2: "guerreiro", 6: "paladino", 12: "patrulheiro"}
TABELA = {1: "MAGE", 2: "FIGHTER", 3: "CLERIC", 6: "PALADIN", 12: "RANGER"}
CURAS = {1: "SPPR103", 2: "SPPR215", 3: "SPPR315", 4: "SPPR401", 5: "SPPR502", 6: "SPPR607"}
# magias da preparacao, por circulo: Abencoar, Remover o Medo, Louvacao, Oracao, Harmonia Defensiva, Protecao contra o Mal 3 m
PREPARO = ((1, "SPPR101"), (1, "SPPR108"), (2, "SPPR203"), (3, "SPPR316"), (4, "SPPR406"), (4, "SPPR408"))
ANTES = ("POTN14", "POTN09")  # Velocidade e Heroismo
# quem cai primeiro: o Sarevok so perde a imunidade sem os quatro
# O Tazok antes: foi ele quem matou o protagonista aos 54 s (100 dos 146 de dano), e a equipe o deixava por ultimo
# E ele logo depois dos quatro: numa luta quase ganha (30/12, 18h55) a equipe deu 168 de dano no esqueleto que o Diarmid levanta e 114 nele
PRIMEIRO = {"sarevok": ("diarmi", "Tazok", "SEMAJ", "GALDOR", "Sarevok")}
BEBE_COM = {"sarevok": 70}  # % de vida em que bebe a cura: ele tira uns 40 por rodada de quem tem 64

# o que mais um jogador teria ali, igual para toda arma (contado nas areas e lojas do BG1 em 30/12): forca de gigante do gelo (4 a venda, 7 em baus) e do fogo (4 e 5),
# uma antes e outra quando o pergaminho do Diarmid dissipa a primeira; escudos +1 (5 a venda), elmo de Balduran e cinto contra corte no protagonista, luvas de pericia.
# Sem segundo anel nem capa de protecao: pela regra nao somam com o anel que ja levam
FORCA = {"sarevok": ("POTN04", "POTN05")}
EQUIPE = {"sarevok": ({ELMO: "HELM07", CINTO: "BELT04", ESCUDO: "SHLD06"}, {LUVAS: "BRAC10"}, {LUVAS: "BRAC09"}, {}, {}, {})}
# 30/12, tres derrotas: o Dissipar tira a Velocidade aos 6 s e ninguem tinha outra (o BG1 da 19 em baus e vende mais); 55 a 65% do dano vem do Sarevok, intocavel ate os quatro cairem,
# e nada ficava entre ele e a equipe. Duas Velocidades a mais por pessoa que bate, e os dois circulos 3 que sobram ao clerigo viram esqueletos em vez de cura
VELOZ = {"sarevok": 2}
ESQUELETOS = {"sarevok": 2}
# 30/12, 19h30, seis derrotas com cinco guerreiros e um clerigo: ele tem 250 de vida e o melhor foi tirar 117. O quinto da lugar ao mago que todo grupo do BG1 leva, igual para toda arma.
# (magia, onde, quantas): as vagas do nivel 9; antes = sem inimigo a vista; bichos entre o Sarevok e a equipe, Lentidao, e o resto e dano que nao passa pela armadura. Nada que fira a propria equipe
MAGO, BASTAO = 1, "STAF01"
MAGIAS_DO_MAGO = (("SPWI408", "antes", 1), ("SPWI212", "antes", 1), ("SPWI312", "ele", 1), ("SPWI504", "ele", 1), ("SPWI407", "ele", 1), ("SPWI309", "ele", 2), ("SPWI211", "alvo", 2), ("SPWI112", "alvo", 4))
COM_MAGO = {"sarevok": {ELMO: "", CORPO: "", LUVAS: "BRAC02"}}
ANIMAR = "SPPR301"
# So no Legado, e igual para toda arma. O que o Rafael compra e usa (COMPRAS-BLACK-PITS.md): botas de velocidade nos seis e, para os magos, as varas de Invocacao e de Paralisacao
VESTE_LEGADO = {"sarevok": {BOTAS: "BOOT01"}}
VARAS = {"sarevok": (("WAND10", 10), ("WAND04", 10))}
PRENDE = {"sarevok": ("SEMAJ", "GALDOR")}  # a de Paralisacao atordoa: a ficha do Diarmid barra, o diario diz "Imune" no Tazok (2 ou 3 rodadas perdidas por luta) e o Sarevok resiste
# Medido e descartado no Sarevok (31/12, uma luta cada): Protecao contra Magia (SCRL07) em quem bate nao segura o Remover Magia do Semaj (spwi326 tem poder 0, e o filtro por circulo so ve de 1 a 9) e tira as bencaos do clerigo: Guerreiro morto aos 10 s.
# E a Bola de Fogo da Varinha do Fogo: 24 de dano no Tazok, que bebe Resistir ao Fogo, e uns 130 nos nossos invocados
# E os magos atras com quem bate entrando 12 s depois, passada a dissipacao: 42, 56 e 24 s de luta, contra 58, 64 e 86 com todos na frente
# A Crom Faeyr da Forca 25 a quem a leva, e foi ela que matou o Isair (663 dos 888 de dano, 30/12); os outros, com 18/75, erram por pouco a CA -12 do Belhifet. Sem isto a prova mede a Forca, nao a arma: as mesmas pocoes do Sarevok em todo chefe
FORCA_LEGADO, VELOZ_LEGADO = ("POTN04", "POTN05"), 2
FORCA_ACERTO = 3  # Forca 21 da +4 no acerto, 18 da +1 (diario de 31/12: "STR 4" com a pocao, "STR 1" sem)
ESPERA_LONGE = {"kieran": 20, "vaarglan": 45}  # --espalha: segundos ate quem bate entrar. 01/01: o Kieran lanca o Abi-Dalzim dos 14 aos 18 s; o Vaarglan aos 40 em duas lutas e aos 146 na outra
REVELA = {"belhifet-dragonspear": 2, "balthazar": 3, "sarevok": 1, "vaarglan": 1}  # vagas do circulo 5 do clerigo guardadas para a Visao da Verdade: eles somem no meio da luta (Balthazar: Postura da Sombra, 20 s longe e volta no clerigo; Semaj, 31/12: a Porta das Sombras o deixa invisivel, o See() dos magos falha e a Brecha nunca saiu em tres lutas)
REVELA_DEPOIS = {"sarevok": 12}  # segundos: o Semaj nasce invisivel e lanca Remover Magia aos 8 s (tres lutas em tres, 31/12)
SANTUARIO = 3  # do circulo 1 do clerigo, antes do Remover o Medo: ele e o protagonista, e a morte dele acaba a partida
CORAGEM = 2  # Remover o Medo durante a luta: sai das curas do circulo 1
# pocao de Resistir ao Fogo antes da luta: raio solar do Balthazar 28 a 34 em cada um dos seis de uma vez; chamas do Matador 114 e 125; do Belhifet 36 a 62
SECA = dict.fromkeys(("balthazar", "irenicus", "belhifet-dragonspear"), ("POTN02",))
SECA["irenicus"] = ("POTN02", "POTN02")  # 31/12: uma da 50%, e somam (efeito 30, incremento). O Sopro do Dragao, dobrado pelo Legado, ainda tirou 95 a 132 de cada um com uma so: quatro mortos num segundo, em 2 de 3 lutas
PUXA = {"balthazar": ("balth",)}
PERSEGUE = {"belhifet-vale": ("EEBELHI1",)}  # some a cada 20 s (Transferencia Infernal): quem bate vai atras em vez de esperar no meio
FOGE = {"balthazar": ("balth",)}  # quem ataca o protagonista por estar perto dele: fica a mais de 20 passos, e so cura quem se afastou do chefe
# Medido e descartado (31/12): a equipe a 600 pontos por 36 s, com quatro esqueletos de isca. O Irenicus guarda o Parar o Tempo para a equipe: 0 em 2, e ninguem chegou a bater nele
SO_ESPADA = {"balthazar", "irenicus"}  # batem com o corpo, e a Espada de Mordenkainen e imune a isso (diario de 31/12: 18 s cercado por elas sem ferir ninguem). O clerigo nao anima esqueleto, que tomava as vagas de invocado e atrasava as espadas para os 12 a 38 s
# 31/12: contra eles a equipe entrava de placas +1, sem capa nem cinto, e no Trono (nivel 24 a 30) sem nenhuma habilidade epica: uma equipe que nao existe no jogo. Agora veste o que o caminho ate ali da,
# uma peca de cada, igual para toda arma, e usa as epicas do nivel dela (lunumab.2da)
BEM_VESTIDOS = {"balthazar", "irenicus", "sarevok", "belhifet-dragonspear", "belhifet-vale", "kieran", "vaarglan"}  # os gemeos ficam com a roupa das 6 lutas por arma e por classe ja medidas (31/12)
FE = {"balthazar": 2}  # Armadura de Fe (SPPR111, 25% de todo dano, 138 s) do clerigo em si: uma antes da luta, a outra quando acaba
GUARDA = {"balthazar": ((5, "SPPR508"), (4, "SPPR409"))}  # (circulo, magia) que o clerigo poe antes da luta nele e nos tres que batem. Ordens Caoticas: ele atordoa e derruba, um terco das mortes vinha logo depois.
# Protecao contra Morte: a Palma Tremenda (SPCL820, efeito 55) mata na hora; em 31/12 o clerigo caiu com 55 de dano sofrido e o paladino com 58, de uns 105
HEROI_BATE = {"balthazar", "irenicus"}  # aqui o protagonista e o Guerreiro, e nao o clerigo: o roteiro deles caca o Player1, e a morte dele acaba a partida. 31/12: Balthazar com 1022 a 1134 de dano em quatro lutas,
# guerreiro de pe batendo nele, e as quatro perdidas porque ele derrubou o clerigo em 2 a 6 s
LIMPA = {"sarevok": ("SEMAJ",)}  # --limpa: em quem os magos jogam Remover Magia, sem precisar enxergar. DESLIGADA: 31/12, duas lutas (uma com ele a frente da fila dos arcos): o feitico pega, mas 994 e 902 de dano somado, 22 e 21 nele, contra 908 a 1029 so com arco. 0 em 2
MAGO_INIMIGO = {"irenicus", "sarevok", "kieran", "vaarglan"}  # os magos levam Brecha. Sarevok, 31/12: em tres lutas o Semaj saiu com 0 de dano, sob Protecao contra Armas Magicas, e dele e dos elementais que conjura vieram 1124 dos 1926 que a equipe sofreu
# um alvo por vez, como nos videos dele. Os gemeos (30/12) aguentaram 600 s com 607 de dano na Madae e 361 no Isair: os mesmos 968 num so passavam dos 870 que faltavam. Nos outros, o chefe antes de quem ele chama
ALVO_LEGADO = {**PRIMEIRO, "gemeos": ("Isair2", "Madae2"), "irenicus": ("hellslay",), "balthazar": ("balth",), "belhifet-dragonspear": ("BDBELHIF",), "belhifet-vale": ("EEBELHI1",), "kieran": ("KieranNye", "Murdaugh", "Roald Tunnelfist"), "vaarglan": ("Alpheus", "Vaarglan", "9100_PSHAR")}
# marcadas para NAO cair do dono, e a conta de alcance da EET ainda as dava (30/12; consertado la no eba3e52, ramo trab-armas-equipe: com ele na main, esta linha nao muda nada)
NAO_CAI = {"dwblun01", "dwsper01", "ohhphrey"}
# CA de cada chefe no Legado, medida pelas jogadas das lutas (ver_luta.py, 31/12; a da ficha, com a Destreza, menos 5). Irenicus sem medida boa: e a conta. Sarevok: a do Diarmid, o primeiro que a equipe tem de matar
CA_LEGADO = {"sarevok": -5, "belhifet-dragonspear": -19, "belhifet-vale": -17, "gemeos": -22, "balthazar": -22, "irenicus": -19, "kieran": -10, "vaarglan": -11}  # os dois ultimos, 01/01: so a conta, sem medida
UMA = "arma unica"
FRACAS = ("lanca", "clava", "bastarda", "alabarda", UMA)
ESTILO = {"duas": 111, "escudo": 112, "uma": 113}
# chefe: (jogo do arsenal, momento da conta, experiencia de cada pessoa, quem luta, {globais}, [variaveis que dizem que venceu])
# Experiencia, 31/12: era de memoria (161 mil no Sarevok), e a equipe do Rafael ja SAI das Black Pits com 214458 cada, no save dele. Agora e a conta do experiencia_por_jogo.py no Legado (a morte paga o dobro mais 1000), com metade
# do que ha em cada jogo e o Vale entre o capitulo 7 do BG1 e Dragonspear. BG2 e Trono ja batiam com ela (2,98 e 5,0 milhoes). As lutas do Sarevok e dos dois Belhifet feitas ate aqui sao de uma equipe mais fraca: NAO comparar
CHEFES = {
    "sarevok": ("BG1", 1, 387000, ("sarevo", "galdor", "dw#diarm", "semaj", "tazok2"), {"DMWWSarevokFight": 4, "SarevokBehavior": 2, "DMWWMoveAngelo": 1}, ("SPRITE_IS_DEADSarevok",)),
    "belhifet-dragonspear": ("Dragonspear", 10, 1800000, ("bdbelhif",), {}, ("SPRITE_IS_DEADBDBELHIF",)),
    "irenicus": ("BG2", 20, 2950000, ("hellslay",), {}, ("DEFEATEDJON",)),
    "balthazar": ("Trono de Bhaal", 30, 5000000, ("balth",), {}, ("SPRITE_IS_DEADbalth",)),
    "belhifet-vale": ("Icewind Dale 1", 10, 1500000, ("belhif",), {}, ("IWDEET_IWD1_COMPLETE",)),
    "gemeos": ("Icewind Dale 2", 20, 2950000, ("63isarn2", "63madan2"), {"SH_Teleported_To_6303": 2}, ("UVFIM",)),
    # 01/01/2027, pedido da EET: seguem venciveis com o Abi-Dalzim de verdade (componente 2830)? Nao sao obrigatorias nem do P314: so entram pelo nome, em --chefes (PEDIDAS)
    "kieran": ("Icewind Dale 1", 10, 1500000, ("kieran", "murdaugh", "roald"), {}, ("SPRITE_IS_DEADKieranNye", "SPRITE_IS_DEADMurdaugh", "SPRITE_IS_DEADRoald Tunnelfist")),
    "vaarglan": ("Icewind Dale 1", 10, 1500000, ("vaarglan", "alpheus", "pshar", "mercwar1", "mercwar2", "mercthf"), {},
                 ("SPRITE_IS_DEADVaarglan", "SPRITE_IS_DEADAlpheus", "SPRITE_IS_DEAD9100_PSHAR", "SPRITE_IS_DEAD9100_MERCWAR1", "SPRITE_IS_DEAD9100_MERCWAR2", "SPRITE_IS_DEAD9100_MERCTHF")),
}
PEDIDAS = ("kieran", "vaarglan")
# --normal, experiencia de cada um: no Legado a morte paga o dobro e mais 1000. Suposicao (a equipe de nivel 10 e 11 que chega cedo a Bosque Desolado), sem medida
XP_NORMAL = {"kieran": 700000, "vaarglan": 700000}
# o Angelo (galdor) se apaga ao nascer enquanto DMWWMoveAngelo nao for 1, e sem a morte dele o Sarevok nao perde o anel de vida minima
FIM = {"gemeos": ("Isair2", "Madae2")}  # a luta acaba quando um destes cai abaixo de 25% da vida
SEM_CONVERSA = {"balth": 0x248}
# nome e roteiros (classe, raca, geral, padrao) que a IW6305.are da a eles: a ficha vem sem nenhum. Ficam fora o IWHIDE1 e o 63BOSS0, que so esperam a cena da area
# Bosque Desolado, 01/01/2027, da ID9100.are e da ID9101.are. Atacar o Kieran levanta a taverna (EFTWNCHK). Fora: IWHIDE e IWTWNKI (so esperam a cena e contam inocente morto), e o LWALPWG do Alpheus, que salta
# por Porta Dimensional para tres pontos fixos da vila. O vaarglnd que a taverna cria e cadaver de cena (estado 0x800), nao luta
DA_AREA = {"63isarn2": ("Isair2", "00T19ET", "63ISAIR2", "63ISAIRC", "00T19M"), "63madan2": ("Madae2", "00T19ET", "63MADAE2", "63MADAEC", "00T19M"),
           "kieran": ("KieranNye", "", "EFPIKWRN", "EFTWNCHK", "LWKIERAN"), "murdaugh": ("Murdaugh", "EFPIKWRN", "EFTWNCHK", "EFATKMEL", "LWMURD"), "roald": ("Roald Tunnelfist", "", "EFPIKWRN", "EFTWNCHK", "EFATKMEL"),
           "vaarglan": ("Vaarglan", "", "", "LWVAARTM", "LWVAARG1"), "alpheus": ("Alpheus", "", "LWVAARTM", "", "LWALPH1"), "pshar": ("9100_PSHAR", "LWSHAR1", "LWSHAR2", "LWSHAR3", "LWSHAR4"),
           **{n: (f"9100_{n.upper()}", "", "", "LWVAARTM", "EFATKMEL") for n in ("mercwar1", "mercwar2", "mercthf")}}
AO_NASCER = {"vaarglan": 'ActionOverride("Vaarglan",UseItem("AMULBAR",Myself))'}  # a WizWar3, que abre a luta na vila, o manda usar o amuleto antes de virar inimigo
# --forca-magia, pedido da EET: o roteiro dele so sorteia o Abi-Dalzim 1 vez em 21, e vitoria sem o feitico nao responde. Lanca uma vez no comeco e gasta o memorizado, como o LWKIERAN faz
FORCA_MAGIA = {"vaarglan": ('ActionOverride("Vaarglan",ForceSpellRES("IDWI805",NearestEnemyOf(Myself)))', 'ActionOverride("Vaarglan",RemoveSpellRES("IDWI805"))')}
POCAO = {1: ("POTN52", 5), 10: ("POTN52", 5), 20: ("POTN55", 10), 30: ("POTN55", 10)}
ANEL = {1: "RING06", 10: "RING06", 20: "RING07", 30: "RING07"}
LUA = """
-- o texto do combate vai para o jogo.log, so o que ainda nao foi: na DERROTA nao ha save do fim, e a foto mostra 6 linhas
function uvDiario()
  local c = combatLog or {}
  local n, i = #c, uvLido or #c
  if uvLido and n <= uvLido then
    i = n
    while i > 0 do
      local igual = true
      for j = 0, 2 do if c[i - j] ~= uvCauda[j] then igual = false end end
      if igual then break end
      i = i - 1
    end
  end
  for k = i + 1, n do uvLog('DIARIO ' .. tostring(c[k]):gsub('%^0x' .. ('%x'):rep(8), ''):gsub('%^%-', ''):gsub('%s+', ' '):sub(1, 420)) end
  uvLido, uvCauda = n, {[0] = c[n], c[n - 1], c[n - 2]}
end
function uvLuta(vars, teto)
  uvDiario()
  local t = Infinity_GetClockTicks()
  uvT0 = uvT0 or t
  local tudo = true
  for _, v in ipairs(vars) do if Infinity_GetScriptVarInt(v) == 0 then tudo = false end end
  if tudo then uvLog('VENCEU em ' .. math.floor((t - uvT0) / 1000) .. ' s') return end
  if t - uvT0 > teto * 1000 then uvLog('TEMPO') return end
  uvN = uvN - 1
end
-- a tela de morte do protagonista: o nome e um dos que a prova_rapida sabe limpar do menu
function uvCapitulo() if not uvMorto then uvMorto = true uvDiario() uvLog('DERROTA: o protagonista morreu') uvLog('fim') end return '' end
"""


def sem_corte(roteiro):
    """cada UseItem vai ate o fim: sem isto, o bloco seguinte (poder, ataque) cancela o gole e a rodada do relogio ja foi gasta. Medido em 01/01/2027, guerreiro sozinho: 14 s abaixo de metade da vida sem beber, ate morrer; com isto, de 0 a 2 s (reacao_do_gole.py)"""
    return re.sub(r"^( *)(UseItem\(.*\))$", r"\1SetInterrupt(FALSE)\n\1\2\n\1SetInterrupt(TRUE)", roteiro, flags=re.M)


def bebe_forca(pocoes):
    """so com a forca abaixo de 20, com ou sem inimigo a vista: a segunda fica para quando dissiparem a primeira"""
    return "".join(f"""IF
  CheckStatLT(Myself,20,STR)
  HasItem("{p}",Myself)
  !GlobalTimerNotExpired("UVBEBE","LOCALS")
THEN
  RESPONSE #100
    SetGlobalTimer("UVBEBE","LOCALS",ONE_ROUND)
    UseItem("{p}",Myself)
END
""" for p in pocoes)


def bebe_veloz():
    """outra Velocidade no meio da luta, quando a primeira foi dissipada (ou veio a Lentidao)"""
    return f"""IF
  !StateCheck(Myself,STATE_HASTED)
  HasItem("{ANTES[0]}",Myself)
  !GlobalTimerNotExpired("UVBEBE","LOCALS")
THEN
  RESPONSE #100
    SetGlobalTimer("UVBEBE","LOCALS",ONE_ROUND)
    UseItem("{ANTES[0]}",Myself)
END
"""


def bebe(antes=ANTES, cura=50):
    """uma pocao por rodada, ate sair da bolsa: marcada antes de beber, a segunda se perdia (30/12: o Heroismo sobrou nos seis)"""
    v = [f"""IF
  !See(NearestEnemyOf(Myself))
  HasItem("{p}",Myself)
  !GlobalTimerNotExpired("UVBEBE","LOCALS")
THEN
  RESPONSE #100
    SetGlobalTimer("UVBEBE","LOCALS",ONE_ROUND)
    UseItem("{p}",Myself)
END
""" for p in antes]
    v += [f"""IF
  HPPercentLT(Myself,{cura})
  HasItem("{p}",Myself)
  !GlobalTimerNotExpired("UVBEBE","LOCALS")
THEN
  RESPONSE #100
    SetGlobalTimer("UVBEBE","LOCALS",ONE_ROUND)
    UseItem("{p}",Myself)
END
""" for p in sorted({p for p, _ in POCAO.values()})]
    return "".join(v)


def volta(x, y):
    return f"""IF
  ActionListEmpty()
  !See(NearestEnemyOf(Myself))
THEN
  RESPONSE #100
    MoveToPoint([{x}.{y}])
END
"""


def acabou(quem, menos=25):
    """marca UVFIM quando um destes cai abaixo de tantos % da vida"""
    return "".join(f"""IF
  Global("UVFIM","GLOBAL",0)
  HPPercentLT("{n}",{menos})
THEN
  RESPONSE #100
    SetGlobal("UVFIM","GLOBAL",1)
END
""" for n in quem)


def palco(c=""):
    """(meio, atras) da equipe"""
    return PALCO.get(c, (MEIO, ATRAS))


def lugares_dos_chefes(quantos, c=""):
    if c in NASCE:
        return [(palco(c)[0][0] + x, palco(c)[0][1] + y) for x, y, _ in NASCE[c]]
    return [(MEIO[0] + LADO, MEIO[1] - 20 + 50 * (i - quantos // 2)) for i in range(quantos)]


def alcanca_a_pe(bmp, de):
    """{(coluna, linha)} do mapa de passagem (BMP de 16 cores, casas de 16 x 12) ligadas ao ponto de, contando so casa com chao em volta: um beco de uma casa nao deixa passar"""
    ini, = struct.unpack_from("<I", bmp, 10)
    larg, alt = struct.unpack_from("<ii", bmp, 18)
    passo = (larg * 4 + 31) // 32 * 4
    cor = lambda x, y: bmp[ini + (alt - 1 - y) * passo + x // 2] >> (0 if x & 1 else 4) & 15  # noqa: E731
    chao = lambda x, y: all(0 <= a < larg and 0 <= b < alt and cor(a, b) not in PAREDE for a in (x - 1, x, x + 1) for b in (y - 1, y, y + 1))  # noqa: E731
    fila = [(de[0] // 16, de[1] // 12)]
    vistos = {c for c in fila if chao(*c)}
    while fila:
        x, y = fila.pop()
        for c in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if c not in vistos and chao(*c):
                vistos.add(c)
                fila.append(c)
    return vistos


def epicas(nivel, primeira=20):
    """(Vigor, Ataque de Furacao, Furacao Maior) de quem bate: uma por nivel a partir do 20, e o Maior pede o outro antes. Dois Vigores cobrem tres minutos"""
    n = max(0, nivel - primeira + 1)
    return min(2, n), min(1, max(0, n - 2)), max(0, n - 3)


def roupa_de(so, classe, arma, tem, usadas, ler, sozinhos):
    """{lugar: item} que mais protege esta pessoa, sem repetir o que outra ja veste; usadas cresce. Sem anel melhor, tira o de sempre: a protecao de dois deles nao soma"""
    nomes = {n for n in tem - usadas if n == arma or ler(n, "itm")[0x31:0x32] and ler(n, "itm")[0x31] not in fere.PERICIAS} | {arma}
    v = {lugar: n for lugar, n in so.guarda_roupa(nomes, ler, classe, 0x4000, sozinhos, lambda b: True, lambda d: 1) if lugar != ARMA1}
    usadas.update(v.values())
    return {NO_ANEL: "", **{q: n.upper() for q, n in v.items()}}


def roteiro(primeiro=(), fim=(), forca=(), veloz=0, cura=50, legado=False, seca=(), meio=MEIO, trava=False, epico=(), persegue=(), arco=False, espalha=False):
    """quem bate. arco = atira: nao espera os da frente e se afasta de quem chega perto. trava = so ataca quem ja chegou perto: quem esta preso na Teia fica para depois. Quem esta sob Protecao contra Armas Magicas espera a vez (30/12: 11 golpes perdidos no Semaj numa luta so)"""
    livre = lambda q: f"  !CheckSpellState({q},PROTECTION_FROM_MAGICAL_WEAPONS)\n" if q[0] == '"' else ""  # noqa: E731
    ataca = "".join(f"""IF
  See({q})
{f"  Range({q},{tl.FORA_DA_TEIA})" + chr(10) if trava else ""}{livre(q)}THEN
  RESPONSE #100
    AttackReevaluate({q},30)
END
""" for q in (*(f'"{n}"' for n in primeiro), "NearestEnemyOf(Myself)"))
    antes = tl.reencontro(meio) + (tl.afasta() if arco else tl.espera()) + tl.recua(sorted({p for p, _ in POCAO.values()}), cura) + "".join(tl.epico(*tem, primeiro, classe) for classe, tem in epico) if legado else ""
    return acabou(fim) + antes + bebe_forca(forca) + (bebe_veloz() + bebe((*ANTES[1:], *seca), cura) if veloz else bebe((*ANTES, *seca), cura)) + (tl.fora_do_raio() if espalha else "") + ataca + (tl.segura(meio) if trava else "") + tl.persegue(persegue) + volta(*meio)


def roteiro_clerigo(curas, abaixo=50, esqueletos=0, seca=(), antes="", atras=ATRAS, foge=(), espalha=False):
    """cura quem esta abaixo da metade, a maior cura que ainda tiver, uma por rodada. curas = {circulo: quantas}"""
    v = [f"""IF
  GlobalLT("UVCURA{c}","LOCALS",{n})
  !GlobalTimerNotExpired("UVREZA","LOCALS")
  HPPercentLT(Player{p},{abaixo})
  !StateCheck(Player{p},STATE_REALLY_DEAD)
{"".join(f'  !TriggerOverride(Player{p},Range("{q}",22)){chr(10)}' for q in foge)}THEN
  RESPONSE #100
    SetGlobalTimer("UVREZA","LOCALS",ONE_ROUND)
    IncrementGlobal("UVCURA{c}","LOCALS",1)
    ForceSpellRES("{CURAS[c]}",Player{p})
END
""" for c, n in sorted(curas.items(), reverse=True) if n > 0 for p in range(1, len(GENTE) + 2)]
    return antes + bebe((ANTES[0], *seca)) + tl.esqueletos_na_luta(ANIMAR, esqueletos) + "".join(v) + (tl._bloco([tl.LONGE], ["SmallWait(5)"]) if espalha else "") + volta(*atras)  # clerigo nao pode beber Heroismo


def roteiro_mago(magias=MAGIAS_DO_MAGO, primeiro=(), cura=50):
    """uma magia por rodada, na ordem da lista; 'alvo' = o primeiro da fila que esteja a vista, e sem fila o mais perto"""
    v = []
    for m, onde, n in magias:
        alvos = ["Myself"] if onde == "antes" else [*(f'"{q}"' for q in primeiro if onde == "alvo"), "NearestEnemyOf(Myself)"]
        for q in alvos:
            v.append(f"""IF
  GlobalLT("UV{m}","LOCALS",{n})
  !GlobalTimerNotExpired("UVREZA","LOCALS")
  {"!See(NearestEnemyOf(Myself))" if onde == "antes" else f"See({q})"}
THEN
  RESPONSE #100
    SetGlobalTimer("UVREZA","LOCALS",ONE_ROUND)
    IncrementGlobal("UV{m}","LOCALS",1)
    ForceSpellRES("{m}",{q})
END
""")
    return bebe(ANTES[:1], cura) + "".join(v) + volta(*ATRAS)


def curas_de(tabela, nivel):
    """{circulo: quantas} da mxsplprs.2da ({nivel: {circulo: vagas}}), fora as da preparacao"""
    gasta = [c for c, _ in PREPARO]
    return {c: max(0, int(tabela[str(nivel)][str(c)]) - gasta.count(c)) for c in CURAS}


def com_esqueletos(curas, preparo, quantos):
    """troca curas do circulo 3 por esqueletos chamados antes da luta: (curas, preparo)"""
    n = min(quantos, curas[3])
    return {**curas, 3: curas[3] - n}, [*preparo, *[ANIMAR] * n]


def preparo_de(tabela, nivel):
    return [m for i, (c, m) in enumerate(PREPARO) if int(tabela[str(nivel)][str(c)]) > [x for x, _ in PREPARO[:i]].count(c)]


def cena_vazia():
    return "IF\n  True()\nTHEN\n  RESPONSE #100\n    CutSceneId(Player1)\n    EndCutSceneMode()\nEND\n"


def na_frente(alvos, antes):
    """o mago desnudado pelo Remover Magia passa a frente da fila: com a protecao de pe, o roteiro de quem bate ja o pula (31/12: limpo aos 10 s, so levou a primeira flecha aos 60, porque a fila era Diarmid e Tazok)"""
    return (*(q for q in alvos if q in antes), *(q for q in alvos if q not in antes))


def nivel_de(tabela, classe, xp):
    """xplevel.2da: o maior nivel cuja experiencia cabe"""
    r = tabela[TABELA[classe]]
    return max(int(n) for n, v in r.items() if n.isdigit() and v.lstrip("-").isdigit() and 0 <= int(v) <= xp)


def vida(nivel):
    """dado de 10 na media ate o 9, cheio no 1; depois 3 por nivel. O bonus de Constituicao e do jogo"""
    return round(10 + 5.5 * (min(nivel, 9) - 1) + 3 * max(0, nivel - 9))


def vida_clerigo(nivel):
    """dado de 8, na mesma regra; depois 2 por nivel"""
    return round(8 + 4.5 * (min(nivel, 9) - 1) + 2 * max(0, nivel - 9))


def vida_mago(nivel):
    """dado de 4, na mesma regra; depois 1 por nivel"""
    return round(4 + 2.5 * (min(nivel, 9) - 1) + max(0, nivel - 9))


def pontos(classe, nivel):
    if classe == MAGO:
        return 1
    return (5 if nivel >= 9 else 4) if classe == 2 else 2


def melhores(linhas, pericia, classes, serve):
    """[arma] uma por pessoa, das melhores: nome diferente enquanto houver; faltando, repete as que ja tem. linhas = as do momento"""
    v, vistos = [], set()
    for x in sorted(linhas, key=lambda x: -x["rodada"]):
        if x["nome"] not in vistos and serve(x) and (not x["duas"] if pericia == UMA else x["pericia"] == pericia):
            vistos.add(x["nome"])
            v.append(x)
    out, livres = [], list(v)
    for c in classes:
        x = next((x for x in livres if NOME[c] in x["quem"]), None)
        if x:
            livres.remove(x)
        out.append(x or next((x for x in reversed(v) if NOME[c] in x["quem"]), None))
    return out


def arcos_de(linhas, momento, alcanca, quantos, pilha):
    """[arma] os melhores arcos longos do momento, um nome por pessoa, cada um com a aljava = ((flecha, quantas), ...): uma pilha da melhor flecha e duas da melhor que se compra sem fim.
    linhas = armas_de_longe.medir; pilha(flecha) = quantas cabem. Fica fora o lancador com efeito proprio que a conta nao le (marca *)"""
    v = {}
    for x in linhas:
        if x["nivel"] == momento and x["pontos"] == 5 and x["tipo"] == "arco longo" and "*" not in x["marca"] and "+" not in x["marca"] and x["arma"] in alcanca:
            v.setdefault(x["nome"], []).append(x)
    out = []
    for z in v.values():
        dura = [x for x in z if x["dura"]]
        if dura:
            a, b = (max(q, key=lambda x: x["rodada"]) for q in (z, dura))
            b = max((x for x in dura if x["arma"] == a["arma"]), key=lambda x: x["rodada"], default=b)
            out.append({"arq": a["arma"], "nome": a["nome"], "enc": 0, "duas": True, "rodada": b["rodada"], "chance": b["chance"], "aljava": ((a["municao"], pilha(a["municao"])), *((b["municao"], pilha(b["municao"])),) * 2)})
    return sorted(out, key=lambda x: -x["rodada"])[:quantos]


def enfurece(itm):
    """vestida, poe o dono em furia (efeito 3): ele bate em quem estiver mais perto. A de Kiel tirou 210 de vida da propria equipe contra o Belhifet (30/12)"""
    onde, = struct.unpack_from("<I", itm, 0x6A)
    i, n = struct.unpack_from("<HH", itm, 0x6E)
    return any(struct.unpack_from("<H", itm, onde + 0x30 * k)[0] == 3 for k in range(i, i + n))


def fere_o_chefe(arma, alvo):
    """a arma comeca pelo golpe de perto, e algum deles passa da defesa dele. A que comeca arremessando fica fora: a de pilha sai da mao na primeira jogada (30/12: dois da equipe forte lutaram com o Sarevok no soco)"""
    return bool(arma["golpes"]) and arma["golpes"][0][0] == 1 and any(modo == 1 and tipos and fere.fere({"enc": arma["enc"], "flags": arma["flags"], "tipos": tipos}, alvo) for modo, tipos in arma["golpes"])


def passa(arma, res):
    """a parte do golpe de perto que a resistencia do chefe deixa passar (0 a 1). Arma de dois tipos usa o que ele aguenta menos; fraqueza conta a mais. O elemento da arma vai junto, sem conta propria.
    31/12: o Isair barra 50% do esmagamento e nada do corte, a Madae o contrario, e a clava parecia fraca por bater no gemeo errado"""
    tipos = [t for modo, ts in arma["golpes"] if modo == 1 for t in ts if t in ("corte", "esm", "perf")]
    return max(0, 100 - min((res.get(t, 0) for t in tipos), default=0)) / 100


def contra_ca(linhas, ca, nivel=0, forca=0, parte=lambda x: 1):
    """as mesmas armas com a chance e o dano por rodada refeitos contra esta CA. A conta de armas_de_mao.py usa a CA mediana dos inimigos comuns, onde quase tudo acerta: contra a do chefe o encanto pesa mais que o dado.
    nivel = quanto o TAC0 da pessoa e melhor que o da conta (que no BG1 e a de nivel 1); forca = o que a pocao de gigante soma no acerto, menos na arma que ja da a Forca dela;
    parte(linha) = quanto do golpe a resistencia deixa passar"""
    if ca is None:
        return linhas
    out = []
    for x in linhas:
        c = chance(x["tac0"] - nivel - (0 if x.get("forca") else forca), ca)
        out.append({**x, "chance": c, "rodada": round(x["ataques"] * c * x["golpe"] * parte(x) + x["fixo"] * (1 - (1 - c) ** x["ataques"]), 1)})
    return out


def ficha_de(pasta, classe, xp):
    """a ficha subida pela provar_sozinho.py; a do MAGE e a do adivinho sem a marca de especialista: mesma vida, mesmas magias, mesma experiencia, so a classe muda (01/01/2027)"""
    f = (pasta / f"{'DIVINER' if classe == 'MAGE' else classe}-{xp}.cre").read_bytes()
    return f[:0x244] + bytes((0, 0, 0, 0x40)) + f[0x248:] if classe == "MAGE" else f


def da_classe(so, classe, f, tem, ler, alvo, momento, ca, travas, efeito, alvos, meio, forca, veloz, seca, vez="UVCLASSE"):
    """P113: (ficha pronta, roteiro, texto do que leva, segundos de preparo) de quem entra no lugar do patrulheiro. so = provar_sozinho, que ja sabe vestir e jogar cada classe; aqui muda o que a equipe muda:
    a arma se escolhe contra a CA deste chefe, os alvos vem na ordem da equipe, as pocoes sao as de todos, e ficam fora a bomba e a magia que explode em cima dos amigos"""
    tac0 = struct.unpack_from("<b", f, 0x52)[0]
    kit = travas[0].get(classe, 0x4000)
    forca = tuple(q for q in forca if so.pode(ler(q.lower(), "itm"), classe, kit)) if classe not in so.DE_MAGIA else ()

    def nota(d):
        enc, = struct.unpack_from("<I", d, 0x60)
        return (so.dano(d) - enc + 9) * chance(tac0 - enc - 4, ca) if so.dano(d) else 0
    f, roupa, magias, antes, cura, _, rapidos, efs = so.montar_pessoa(classe, f, tem, ler, alvo, momento, *travas, efeito, nota=nota, fora=(*so.EXPLODE, "SPWI503", "SPWI217"), bebidas=(*ANTES, *seca))
    f = bytearray(so.com_itens(f, [*((q, n, 0) for q, n in roupa), *((q, n, 1 + veloz) if n == ANTES[0] else (q, n, k) for q, n, k in rapidos), *((RAPIDO + len(rapidos) + i, q, 1) for i, q in enumerate(forca))], efs))
    f[0x248:0x270] = vez.encode().ljust(8, b"\0") + b"None\0\0\0\0" * 4
    todas = [so.res(m[:8]) for v in so.tabelas_da_ficha(f)[1] for m in v[4]]
    preparo = 6 * (sum(1 if z in ("eu", "uma") else todas.count(q) for q, z in magias if z in ("eu", "uma", "antes")) + len(antes)) + 4
    joga = tl.reencontro(meio) + tl.espera() + tl.recua([cura]) + bebe_forca(forca) + so.piloto(magias, cura, antes, classe not in so.DE_MAGIA, some=so.SOME[0] if classe == "THIEF" else None, alvos=alvos, chao=meio, costas=True) + volta(*meio)
    return bytes(f), joga, f"{classe} nivel {f[0x234]}, TAC0 {tac0}: {' '.join(n for _, n in roupa)} | {' '.join(f'{q}:{z}' for q, z in magias)}", preparo


def rodadas(vida, parte, armas):
    """quantas rodadas os que batem levam para tirar esta parte (%) da vida que o chefe tem no Legado (x 3 + 80), batendo sem parar. Passou das 100 do teto da prova = a arma nao decide esta luta, forte ou fraca"""
    soma = sum(x["rodada"] for x in armas)
    return round((vida * 3 + 80) * parte / 100 / soma) if soma else None


def mais_rapido(quantas):
    """o lugar do alvo que cai em menos rodadas; empate fica com o primeiro, e quem a arma nao fere (None) perde"""
    return min(range(len(quantas)), key=lambda j: (quantas[j] is None, quantas[j] or 0, j))


def mais_forte(linhas, classes, serve):
    """a pericia de maior soma de dano para esta equipe, fora as fracas"""
    soma = {}
    for p in sorted({x["pericia"] for x in linhas} - set(FRACAS)):
        z = melhores(linhas, p, classes, serve)
        if all(z):
            soma[p] = sum(x["rodada"] for x in z)
    return max(soma, key=soma.get)


def pessoa(nua, efeito, classe, nivel, arma, prof, momento, tac0, salvas, sem_escudo, roteiro_="UVJOGA", mais=None, forca=(), veloz=0, varas=(), aljava=()):
    """a ficha pronta: efeito(op, p1, p2) devolve os 264 bytes; prof = numero da pericia da arma"""
    b = bytearray(nua)
    struct.pack_into("<HH", b, 0x24, *[{CLERIGO: vida_clerigo, MAGO: vida_mago}.get(classe, vida)(nivel)] * 2)
    b[0x52] = tac0 & 255
    b[0x54:0x59] = bytes(salvas)
    b[0x238:0x23F] = bytes((18, 75, 10, 12, 16, 16, 12))
    b[0x248:0x270] = roteiro_.encode().ljust(8, b"\0") + b"None\0\0\0\0" * 4
    estilo = "duas" if arma["duas"] else "uma" if sem_escudo else "escudo"
    efs = [efeito(233, pontos(classe, nivel), prof), efeito(233, 2 if classe == 2 else 1, ESTILO[estilo])]
    pocao, quantas = POCAO[momento]
    itens = [(ELMO, "HELM01", 0), (CORPO, "PLAT04", 0), (NO_ANEL, ANEL[momento], 0), (ARMA1, arma["arq"].upper(), 0), (RAPIDO, pocao, quantas), *((RAPIDO + 1 + i, p, 1 + (veloz if i == 0 else 0)) for i, p in enumerate(ANTES))] + ([(ESCUDO, "SHLD05", 0)] if estilo == "escudo" else [])
    itens = [(lugar, (mais or {}).get(lugar, item), n) for lugar, item, n in itens] + [(lugar, item, 0) for lugar, item in (mais or {}).items() if lugar not in (ELMO, CORPO, ESCUDO, NO_ANEL)]
    itens = [x for x in itens if x[1] and not (classe == MAGO and x[1] == "POTN09")]
    itens += [(RAPIDO + 3 + i, p, n) for i, (p, n) in enumerate([*((q, 1) for q in forca), *varas])]
    itens += [(ALJAVA + i, p.upper(), n) for i, (p, n) in enumerate(aljava)]
    b[0x33] = 1
    struct.pack_into("<II", b, 0x2C4, len(b), len(efs))
    b += b"".join(efs)
    vagas, = struct.unpack_from("<I", b, 0x2B8)
    struct.pack_into("<II", b, 0x2BC, len(b), len(itens))
    for i, (lugar, item, n) in enumerate(itens):
        b += struct.pack("<8sHHHHI", item.encode(), 0, n, 0, 0, 1)
        struct.pack_into("<H", b, vagas + 2 * lugar, i)
    struct.pack_into("<HH", b, vagas + 76, 0, 0)
    return bytes(b)


def sem_efeito(cre, op):
    """a ficha sem os efeitos deste numero (a lista que fica vai para o fim do arquivo)"""
    b, tam = bytearray(cre), 264 if cre[0x33] else 48
    o, n = struct.unpack_from("<II", b, 0x2C4)
    v = [bytes(b[o + tam * i:o + tam * (i + 1)]) for i in range(n)]
    v = [e for e in v if (struct.unpack_from("<I", e, 8) if tam == 264 else struct.unpack_from("<H", e))[0] != op]
    struct.pack_into("<II", b, 0x2C4, len(b), len(v))
    return b + b"".join(v)


def do_chefe(cre, nome):
    """a copia que nasce hostil"""
    b = bytearray(cre)
    b[0x270] = 255
    if nome in SEM_CONVERSA:
        b[SEM_CONVERSA[nome]:SEM_CONVERSA[nome] + 8] = b"None\0\0\0\0"
    if nome in DA_AREA:
        interno, *roteiros = DA_AREA[nome]
        b[0x280:0x2A0] = interno.encode().ljust(32, b"\0")
        b[0x250:0x270] = b"".join(r.encode().ljust(8, b"\0") for r in roteiros)
        b = sem_efeito(b, 20)  # nascem invisiveis para sempre: a equipe nao os via (30/12)
    return bytes(b)


def fases(E, copias, globais, vence, preparo=(), goles=2, com_mago=False, legado=False, magos_atras=False, c="", heroi_bate=False, forca_magia=False, espalha=0):
    (x, y), atras = palco(c)
    lugares = [atras] + [(x + 40 * (i % 3 - 1), y + 40 * (i // 3)) for i in range(len(GENTE))]
    if com_mago:  # o ultimo, ao lado do clerigo
        lugares[-1] = (atras[0] + 60, atras[1])
    if legado:
        lugares = (tl.ATRAS_TODOS if magos_atras else tl.LUGARES)((x, y), atras)
    if heroi_bate:
        lugares[0], lugares[1] = lugares[1], lugares[0]
    reza_ele = 2 if heroi_bate else 1
    junta = " ".join(E(f"ActionOverride(Player{i + 1},JumpToPoint([{a}.{b}]))") for i, (a, b) in enumerate(lugares))
    reza = " ".join(E(f'ActionOverride(Player{reza_ele},ReallyForceSpellRES("{m}",Player{q}))') for m, q in (z if isinstance(z, tuple) else (z, reza_ele) for z in preparo)) or "uvLog('sem preparo')"
    poe = " ".join(E(f'SetGlobal("{k}","GLOBAL",{v})') for k, v in {"TalkedToGorion": 1, **globais}.items())
    olha = E(f"MoveViewPoint([{x}.{y}],INSTANT)") + " "  # a luta saia cortada no canto da foto
    nasce = [(z[2] if c in NASCE else 0, E(f'ActionOverride(Player1,CreateCreature("{q}",[{a}.{b}],0))')) for q, (a, b), z in zip(copias, lugares_dos_chefes(len(copias), c), NASCE.get(c, copias))]
    if espalha:  # o preparo e com todos juntos; cada um vai para o canto dele quando o inimigo nasce
        olha += E(f'SetGlobalTimer("UVLONGE","GLOBAL",{espalha})') + " " + " ".join(E(f"ActionOverride(Player{i + 1},JumpToPoint([{a}.{b}]))") for i, (a, b) in enumerate(tl.ESPALHADOS((x, y)))) + " "
    cria = olha + " ".join(e for ms, e in nasce if not ms)
    depois = [(ms, " ".join(e for m, e in nasce if m == ms)) for ms in sorted({m for m, _ in nasce if m})] + ([(500, E(AO_NASCER[c]))] if c in AO_NASCER else []) + ([(2500, E(FORCA_MAGIA[c][0]) + " " + E(FORCA_MAGIA[c][1]))] if forca_magia and c in FORCA_MAGIA else [])
    lista = "{" + ",".join(f"'{v}'" for v in vence) + "}"
    return [(800, "uvLog('comeca')"), (1500, E('ActionOverride("imoen2",DestroySelf())') + " " + poe), (2500, junta), (16000 + 6000 * (goles - 2), "uvLog('bebem')"), (3000, reza), (1500, E("SaveGame(1)")), (2500, "uvLog('salvo0.')"), (1500, "uvDiario() " + cria), *depois, (2000, f"uvLog('luta') uvLuta({lista}, {TETO})"),
            (3000, E("SaveGame(1)")), (1500, "uvLog('salvo1.')"), (400, "uvLog('fim')")]


def receita(teto):
    """o que a ferramenta de fotos espera. log: desiste em 40 s, repetido soma; o preparo com mais uma pocao leva uns 40, e a prova matava jogo sao como se tivesse caido (30/12, 4 lutas)"""
    return "log:UVREF.salvo0[.] log:UVREF.salvo0[.] saves:s0,0 log:UVREF.luta espera:6 foto:luta " + "log:UVREF.(VENCEU|TEMPO|DERROTA) " * (teto // 40 + 3) + "foto:fim log:UVREF.fim saves:s1,0"


DIF_DOS_SAVES = 7  # 216 dos 236 saves dele no Legado (os outros trazem 6). Ate 01/01, 10h30, a prova levava 3, do save de partida


def marca_legado(gam, liga, dif=None):
    """a mesma marca nas globais da partida: o jogo grava la a dificuldade em que ela comecou. dif = o GAMEDIFFICULTY do save, que manda no controle da tela e nos roteiros do SCS: no Legado, o DIF_DOS_SAVES; fora dele None nao mexe"""
    b, dif = bytearray(gam), DIF_DOS_SAVES if liga and dif is None else dif
    for nome, v in ((rb"BD_NIGHTMARE_MODE\0", int(liga)), (rb"GAMEDIFFICULTY\0", dif)):
        for m in re.finditer(nome, bytes(b)) if v is not None else ():
            struct.pack_into("<i", b, m.start() + 0x28, v)
    return bytes(b)


def pergunta_dificuldade():
    """blocos que fazem o proprio motor dizer, no registro, o que os gatilhos de dificuldade respondem (UVDIF = o Difficulty(n) verdadeiro); os roteiros do SCS decidem por eles"""
    return "".join(f'IF\n  Global("UVDIF","GLOBAL",0)\n  Difficulty({n})\nTHEN\n  RESPONSE #100\n    SetGlobal("UVDIF","GLOBAL",{n})\n    Continue()\nEND\n' for n in range(1, 6))


def na_dificuldade(log, legado):
    """o proprio jogo disse que estava na dificuldade pedida, com o dano extra dela (o registro de antes de 01/01 nao diz o dano nem o UVDIF)"""
    return (re.findall(r"m_sGlobalName=UVDIF,m_nValue=(\d+)", log) or ["5"])[-1] == "5" and not re.search(r"UVREF dificuldade \d+ legado \d+ semdobro [^0]", log) and bool(re.search(r"UVREF dificuldade 5 legado 1\b" if legado else r"UVREF dificuldade 5(?! legado 1)\b", log))


def ler(log):
    """'venceu', 'perdeu' ou None (sem prova). Protagonista morto e fim de jogo, ainda que o chefe caia depois (30/12, Balthazar: ele aos 54 s, o chefe aos 58). TEMPO com um minuto ou mais sem dano de ninguem tambem nao e prova: os dois lados nao se achavam"""
    if re.search(r"UVREF TEMPO", log) and len(re.findall(r"UVREF luta\b", re.split(r"de dano\b", log)[-1])) >= 30:
        return None
    if re.search(r"UVREF (DERROTA|TEMPO)", log):
        return "perdeu"
    return "venceu" if re.search(r"UVREF VENCEU", log) else None


def julgar(tudo):
    """(saida, [linha]). tudo = {(chefe, arma): [resultado de cada vez]}"""
    linhas, ruim, falta = [], 0, 0
    for (chefe, arma), v in tudo.items():
        if arma == "forte":
            continue
        forte = tudo.get((chefe, "forte"), [])
        if "venceu" in v:
            diz = "venceu"
        elif None in v or not v:
            diz, falta = "SEM PROVA: a partida nao acabou", falta + 1
        elif "venceu" in forte:
            diz, ruim = "PERDEU, e a mais forte venceu", ruim + 1
        else:
            diz, falta = "SEM PROVA: a mais forte tambem nao venceu", falta + 1
        linhas.append(f"{chefe:22} {arma:11} {diz} ({v.count('venceu')} de {len(v)}; a forte, {forte.count('venceu')} de {len(forte)})")
    return 1 if ruim else 2 if falta or not linhas else 0, linhas


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--chefes", default=",".join(c for c in CHEFES if c not in PEDIDAS))
    ap.add_argument("--armas", default=",".join((*FRACAS, "forte")))
    ap.add_argument("--vezes", type=int, default=1)
    ap.add_argument("--juntos", type=int, default=2, help="lutas ao mesmo tempo")
    ap.add_argument("--listar", action="store_true")
    ap.add_argument("--gole-cortado", action="store_true", help="controle: a equipe de antes de 01/01/2027, 13h50, em que outro bloco do roteiro podia cancelar a pocao")
    ap.add_argument("--normal", action="store_true", help="dificuldade do perfil da prova (2), como ate 30/12; sem isto, Legado de Bhaal, a unica em que o Rafael joga")
    ap.add_argument("--piloto-antigo", action="store_true", help="no Legado, a equipe de cinco que batem (perdeu 12 de 12 em 30/12)")
    ap.add_argument("--magos-atras", action="store_true", help="no Legado, os magos atras com o clerigo, e so os invocados na frente")
    ap.add_argument("--espalha", action="store_true", help="no Legado, contra o Kieran e o Vaarglan: a equipe fora do raio do Abi-Dalzim, os invocados no meio, e quem bate so entra depois dele (use outro DESTINO)")
    ap.add_argument("--invocados", type=int, default=tl.QUANTOS_BICHOS, help="no Legado, o teto de invocados ao mesmo tempo")
    ap.add_argument("--limpa", action="store_true", help="no Legado, os magos jogam Remover Magia no mago inimigo invisivel (31/12, em medida no Sarevok)")
    ap.add_argument("--teia", action="store_true", help="no Legado, os magos travam o chao com Teia e quem bate so ataca quem chega perto (o jeito do Rafael)")
    ap.add_argument("--sem-santuario", action="store_true", help="no Legado, o clerigo sem Santuario (o piloto ate 31/12, 1h), para comparar")
    ap.add_argument("--heroi", choices=("guerreiro", "clerigo"), default="clerigo", help="quem e o protagonista contra o Balthazar e o Irenicus, que o cacam. 31/12: com o Guerreiro, 0 em 7 no Balthazar; com o clerigo, 1 em 4")
    ap.add_argument("--classe", choices=sorted(NOME_DA_CLASSE), help="P113, no Legado: esta classe no lugar do patrulheiro (FIGHTER = o controle); use um DESTINO por classe")
    ap.add_argument("--fichas", type=Path, default=Path.home() / ".cache/nucleo-medidas/p324/legado-farta/fichas", help="as fichas subidas pela provar_sozinho.py")
    ap.add_argument("--forca-magia", action="store_true", help="o Vaarglan lanca o Abi-Dalzim uma vez no comeco; use um DESTINO so para isto")
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia, a.destino = a.copia.resolve(), a.destino.resolve()
    chefes, quais = a.chefes.split(","), a.armas.split(",")
    if ruins := [x for x in chefes if x not in CHEFES] + [x for x in quais if x not in (*FRACAS, "forte", ARCO)]:
        ap.error(f"nao conheco {ruins}")
    if not a.copia.name.startswith("_prova"):
        sys.exit("so em copia _prova-*")
    if not a.normal:
        global TETO
        TETO = TETO_LEGADO
    novo = not a.normal and not a.piloto_antigo
    if ARCO in quais and not novo:
        ap.error("arco so com a equipe do Legado")
    if a.classe and not novo:
        ap.error("--classe so com a equipe do Legado")
    if a.espalha and (not novo or set(chefes) - set(ESPERA_LONGE)):
        ap.error(f"--espalha so com a equipe do Legado e contra {', '.join(ESPERA_LONGE)}")
    tl.com_invocados(a.invocados)
    GENTE_ = tl.GENTE[:tl.BATEM] if novo else GENTE
    casos = [(c, w, k) for c in chefes for w in quais for k in range(a.vezes)]
    pasta = lambda c, w, k: f"{c}-{w.replace(' ', '-')}-{a.classe.lower() + '-' if a.classe else ''}{k}"  # noqa: E731
    if not a.so_comparar:
        import medir_classes as mc
        import provar_risco as r
        import provar_talentos_dados as d
        from equipe_padrao import efeito
        l = SemLuth(a.copia)
        ler_ = lambda n, x: l.ler(n, x) or b""  # noqa: E731
        med = mc.Medidor(a.copia)
        niveis, tac0, salva, salva_c, salva_m, vagas_c, vagas_m = ({k.upper(): v for k, v in med.tab(n).items()} for n in ("xplevel", "thac0", "savewar", "saveprs", "savewiz", "mxsplprs", "mxsplwiz"))
        contas, alc = mao.medir(a.copia, 18, 2, l)["linhas"], mao.alcance(l)
        if ARCO in quais:
            longe.Leitor, longe.sem_luth = SemLuth, lambda nomes: None  # aqui a copia tem o mod do Luth, e o SemLuth ja nao segue os roteiros dele
            de_longe = longe.medir(a.copia, (18, 75, 16))["linhas"]
        reg, molde = next(z for z in d.v.criados(d.v.gam_de(r.equipe_padrao()).read_bytes()) if z[1][0x273] == 2)
        # salvaguarda.consertar: ate a rodada z4 (31/12) o Sarevok lutou com a salvaguarda em 20 no Legado, porque o salvaguarda_bhaal.py o tomava por recrutavel (na EET, componente 2710). O placar dele ate ali vale so para esse Sarevok mais fraco
        postos = {f"uvch{i}{j}.cre": do_chefe(salvaguarda.consertar(ler_(n, "cre")), n) for i, c in enumerate(CHEFES) for j, n in enumerate(CHEFES[c][3])}
        postos["eebelkil.bcs"] = d.compilar(a.copia, cena_vazia)
        compila = lambda f: d.compilar(a.copia, lambda: f() if a.gole_cortado else sem_corte(f()))  # noqa: E731
        ficha = lambda z, n, arma, prof, momento, sv, *resto: pessoa(d.mm.pc.nua(molde, z, 0, (n, 0)), efeito, z, n, arma, prof, momento, int(tac0[TABELA[z]][str(n)]), [int(sv[s][str(n)]) for s in ("DEATH", "WANDS", "POLY", "BREATH", "SPELL")], *resto)  # noqa: E731
        onde = lambda c: c if novo or c in PEDIDAS else ""  # noqa: E731
        chao = {c: alcanca_a_pe(ler_("bg2600sr", "bmp"), palco(onde(c))[0]) for c in chefes}
        if fora := [z for c in chefes for z in [palco(onde(c))[1], *(tl.ESPALHADOS(palco(onde(c))[0]) if a.espalha else ()), *lugares_dos_chefes(len(CHEFES[c][3]), onde(c))] if (z[0] // 16, z[1] // 12) not in chao[c]]:
            sys.exit(f"a equipe nao alcanca {fora}: lugar ruim na prova")
        cenas, bases, trocada = {}, {}, {}
        if a.classe:
            import provar_sozinho as so
            travas = so.travas(l)
        for c, w, k in casos:
            jogo, momento, xp, quem, globais, vence = CHEFES[c]
            xp = XP_NORMAL.get(c, xp) if a.normal else xp
            meio, atras = palco(c if novo or c in PEDIDAS else "")
            alcanca = set().union(*(alc[j]["itm"] for j in fere.CAMINHO[jogo])) - NAO_CAI
            nvs = [nivel_de(niveis, z, xp) for z in GENTE_]

            def contra(q):
                """(rodadas para derrubar q, a defesa dele, a pericia, as armas)"""
                alvo = next(iter(fere.inimigos(l, [q], {}).values()), {"imune": (), "res": {}})  # o Matador nao da experiencia: a conta o pula
                if c == "sarevok":
                    alvo = {"imune": alvo["imune"], "res": {}}  # a resistencia cai quando os quatro morrem
                memo, corta = {}, {}

                def serve(x):
                    if x["arq"] not in memo:
                        memo[x["arq"]] = x["arq"] in alcanca and not enfurece(ler_(x["arq"], "itm")) and fere_o_chefe(fere.ler_arma(ler_(x["arq"], "itm")), alvo)
                    return memo[x["arq"]]

                def parte(x):
                    if x["arq"] not in corta:
                        corta[x["arq"]] = passa(fere.ler_arma(ler_(x["arq"], "itm")), alvo["res"])
                    return corta[x["arq"]]
                linhas = contra_ca([{**x, "arq": x["arma"]} for x in contas if x["nivel"] == momento], CA_LEGADO[c] if novo else None, int(tac0["FIGHTER"][str(momento)]) - int(tac0["FIGHTER"][str(min(nvs))]), FORCA_ACERTO, parte)
                pericia = mais_forte(linhas, GENTE_, serve) if w == "forte" else w
                armas = arcos_de(de_longe, momento, alcanca, len(GENTE_), lambda f: struct.unpack_from("<H", ler_(f, "itm"), 0x38)[0]) if w == ARCO else melhores(linhas, pericia, GENTE_, serve)
                armas += [None] * (len(GENTE_) - len(armas))
                return (rodadas(struct.unpack_from("<H", ler_(q, "cre"), 0x24)[0], 75 if c in FIM else 100, armas) if all(armas) else None), alvo, pericia, armas
            contas_q = [contra(q) for q in (quem if novo and c in FIM else quem[:1])]
            qual = mais_rapido([z[0] for z in contas_q])
            n, alvo, pericia, armas = contas_q[qual]
            alvos = (ALVO_LEGADO if novo else PRIMEIRO).get(c, ())
            alvos = na_frente((*alvos[qual:qual + 1], *alvos[:qual], *alvos[qual + 1:]), LIMPA.get(c, ()) if a.limpa else ())
            if k == 0 and w == ARCO:
                print("   aljava: " + "; ".join(" ".join(f"{f} x{q}" for f, q in x["aljava"]) for x in armas if x), flush=True)
            if k == 0:
                print(f"{c}, {w}{' (' + pericia + ')' if w == 'forte' else ''}:", "; ".join(f"{NOME[z]} {m} {x['nome'] if x else 'SEM ARMA'} +{x['enc'] if x else 0}{f" ({x['chance']:.0%}, {x['rodada']:g} por rodada)" if x else ''}" for z, m, x in zip(GENTE_, nvs, armas)), flush=True)
            if not all(armas):
                continue
            if novo and k == 0:
                if len(contas_q) > 1:
                    print(f"   alvo: {alvos[0]} ({', '.join(f'{q} em {z[0]} rodadas' for q, z in zip(quem, contas_q))})", flush=True)
                print(f"   batendo sem parar, {n} rodadas para derrubar{': A ARMA NAO DECIDE esta luta, passa do tempo da prova' if n is None or n * 6 > TETO else ''}", flush=True)
            nome = pasta(c, w, k)
            i, nc = f"{list(CHEFES).index(c)}{'b' * qual}{'a' * (w == ARCO)}", nivel_de(niveis, CLERIGO, xp)  # outro alvo = outro roteiro
            curas, preparo = com_esqueletos(curas_de(vagas_c, nc), preparo_de(vagas_c, nc), 9 if novo else ESQUELETOS.get(c, 0))
            extra = 0
            santo = min(SANTUARIO, curas[1]) if novo and not a.sem_santuario and c not in FOGE else 0  # quem foge e de chefe que ve o invisivel
            medo = min(CORAGEM, curas[1] - santo) if novo else 0
            curas[1] -= medo + santo
            fe = min(FE.get(c, 0), curas[1]) if novo else 0
            curas[1] -= fe
            ve = min(REVELA.get(c, 0), curas[5]) if novo else 0
            curas[5] -= ve
            forca, veloz = (FORCA_LEGADO, VELOZ_LEGADO) if novo else (FORCA.get(c, ()), VELOZ.get(c, 0))
            if novo:  # dois antes da luta, os outros quando faltar gente na frente
                extra = max(0, preparo.count(ANIMAR) - 2)
                preparo = [m for m in preparo if m != ANIMAR] + [ANIMAR] * min(2, preparo.count(ANIMAR))
                if c in SO_ESPADA:
                    extra, preparo = 0, [m for m in preparo if m != ANIMAR]
            seca = SECA.get(c, ()) if novo else ()
            troca = novo and c in HEROI_BATE and a.heroi == "guerreiro"
            foge = FOGE.get(c, ()) if novo and not troca else ()
            epico = [(TABELA[z], epicas(q)) for z, q in zip(GENTE_, nvs)] if novo and c in BEM_VESTIDOS else ()
            for circulo, magia in GUARDA.get(c, ()) if novo else ():
                curas[circulo] -= 4
                preparo = [*preparo, *((magia, q) for q in (1, 2, 3, 4))]
            if f"uvbate{i}.bcs" not in postos:
                postos[f"uvbate{i}.bcs"] = compila(lambda: roteiro(alvos, FIM.get(c, ()), forca, veloz, BEBE_COM.get(c, 50), novo, seca, meio, novo and a.teia and w != ARCO, epico, PERSEGUE.get(c, ()) if novo else (), w == ARCO, a.espalha))
                postos[f"uvreza{i}.bcs"] = compila(lambda: pergunta_dificuldade() + roteiro_clerigo(curas, 60 if novo else 50, extra, seca, tl.reencontro(atras, PUXA.get(c, ()), (meio[0] + LADO, meio[1])) + tl.longe(foge) + tl.fe(fe) + tl.some(santo) + tl.revela(alvos, ve, depois=REVELA_DEPOIS.get(c, 0)) + tl.coragem(medo) if novo else "", atras, foge, a.espalha))
                print(f"   clerigo {nc}: curas {curas}, preparo {preparo}", flush=True)
            calca = VESTE_LEGADO.get(c, {}) if novo else {}
            veste = [{**v, **calca} for v in EQUIPE.get(c, ({},) * (len(GENTE) + 1))]
            veste_mago = [COM_MAGO["sarevok"]] * 2
            if novo and c in BEM_VESTIDOS:
                import provar_sozinho as so
                usadas, sozinhos = set(), so.travas(l)[1]
                veste = [roupa_de(so, *z, alcanca, usadas, ler_, sozinhos) for z in [*((TABELA[q], x["arq"]) for q, x in zip(GENTE_, armas)), ("CLERIC", MACA.lower())]]
                veste = [{**v, **calca} for v in (veste[-1], *veste[:-1])]  # as botas de velocidade do Sarevok valem sobre as que so protegem
                veste_mago = [{**COM_MAGO["sarevok"], **roupa_de(so, "MAGE", BASTAO.lower(), alcanca, usadas, ler_, sozinhos)} for _ in range(2)]
                if k == 0:
                    print("   veste: " + "; ".join(f"{q}: {' '.join(n for n in v.values() if n)}" for q, v in zip(tl.PAPEIS, [*veste, *veste_mago])) + f"; epicas de quem bate {epico}", flush=True)
            fichas = [ficha(CLERIGO, nc, {"arq": MACA, "duas": False}, ler_(MACA, "itm")[0x31], momento, salva_c, False, f"UVREZA{i}", veste[0], seca)]
            gente = list(zip(GENTE_, nvs, armas, veste[1:]))
            if novo:
                nm = nivel_de(niveis, MAGO, xp)
                magias = tl.magias_do_mago(vagas_m[str(nm)], {**(tl.COM_TEIA if a.teia else tl.PLANO), **(tl.COM_BRECHA if c in MAGO_INIMIGO else {}), **(tl.COM_LIMPA if a.limpa and c in LIMPA else {}), **(tl.COM_EPICA if c in BEM_VESTIDOS and nm >= 18 else {})})
                if f"uvmago{i}.bcs" not in postos:
                    postos[f"uvmago{i}.bcs"] = compila(lambda: tl.roteiro_mago(magias, alvos, tl.reencontro(atras if a.magos_atras else meio) + bebe((ANTES[0], *seca)) + (tl.varas(PRENDE.get(c, ())) if c in VARAS else ""), atras=(meio[0] + 60, meio[1]) if a.magos_atras or a.espalha else None, quem_bate=(1, 3, 4) if troca else (2, 3, 4), limpa=LIMPA.get(c, ()) if a.limpa else ()))
                    print(f"   dois magos {nm} {"atras" if a.magos_atras else "na frente"}: {magias}; esqueletos do clerigo na luta: {extra}", flush=True)
            elif c in COM_MAGO:
                nm = nivel_de(niveis, MAGO, xp)
                if f"uvmago{i}.bcs" not in postos:
                    postos[f"uvmago{i}.bcs"] = compila(lambda: roteiro_mago(MAGIAS_DO_MAGO, PRIMEIRO.get(c, ()), BEBE_COM.get(c, 50)))
                    print(f"   mago {nm} no lugar do ultimo: {MAGIAS_DO_MAGO}", flush=True)
                gente.pop()
            fichas += [ficha(z, n, x, ler_(x["arq"], "itm")[0x31], momento, salva, w == UMA, f"UVBATE{i}", m, (*forca, *seca), veloz, (), x.get("aljava", ())) for z, n, x, m in gente]
            goles = 4 + len(seca) if novo else 3 if c in FORCA else 2
            if a.classe:
                if c not in trocada:
                    f, joga, diz, leva = da_classe(so, a.classe, ficha_de(a.fichas, a.classe, xp), alcanca, ler_, alvo, momento, CA_LEGADO[c], travas, efeito, alvos, meio, forca, veloz, seca, f"UVCLAS{i}")
                    postos[f"uvclas{i}.bcs"] = compila(lambda: joga)
                    trocada[c] = f, max(goles, 2 + max(0, min(leva, 90) - 16) // 6 + 1)
                    print(f"   no lugar do patrulheiro: {diz}; preparo {leva} s", flush=True)
                fichas[2], goles = trocada[c]
            for veste_m in (veste_mago if novo else [COM_MAGO[c]] if c in COM_MAGO else []):
                fichas.append(ficha(MAGO, nm, {"arq": BASTAO, "duas": True}, ler_(BASTAO, "itm")[0x31], momento, salva_m, False, f"UVMAGO{i}", {**veste_m, **calca}, seca if novo else (), 0, VARAS.get(c, ()) if novo else ()))
            cenas[nome], bases[nome] = fases(d.E, [f"uvch{list(CHEFES).index(c)}{j}" for j in range(len(quem))], globais, vence, preparo, goles, c in COM_MAGO, novo, a.magos_atras, c if novo or c in PEDIDAS else "", troca, a.forca_magia, ESPERA_LONGE[c] if a.espalha else 0), a.destino / f"base-{nome}"
            if a.listar:
                continue
            cenas[nome] = [(cenas[nome][0][0], DIZ_DIFICULDADE + cenas[nome][0][1]), *cenas[nome][1:]]
            papeis = [NOME_DA_CLASSE[a.classe] if a.classe and q == "Patrulheiro" else q for q in tl.PAPEIS]
            if troca:
                fichas[0], fichas[1], papeis[0], papeis[1] = fichas[1], fichas[0], papeis[1], papeis[0]
            t.por_base(d, bases[nome])
            gam = d.v.gam_de(bases[nome])
            g = bytearray(d.v.montar(marca_legado(gam.read_bytes(), not a.normal), [(reg, f) for f in fichas[1:]]))
            struct.pack_into("<II", g, struct.unpack_from("<I", g, 0x20)[0] + 4, len(g), len(fichas[0]))
            gam.write_bytes((tl.batiza(g, papeis) if novo else bytes(g)) + fichas[0])
        if a.listar:
            return 0
        a.destino.mkdir(parents=True, exist_ok=True)
        passos = ("log:UVREF.salvo0[.] " * 2 if a.classe else "") + receita(TETO)
        for nome, ditas in d.p.rodar(a.copia, a.destino, cenas, dict.fromkeys(cenas, passos), base=bases, juntos=a.juntos, extra=LUA, ini=() if a.normal else LEGADO, ganchos={"name 'WORLD_DEATH'": "uvCapitulo()", "name 'WORLD_DIALOG_CONFIRM'": "uvFala()"}, prazo=TETO + 240,
                                     postos={a.copia / "override" / n: b for n, b in postos.items()}).items():
            print(*(f"   {nome}: {y}" for y in ditas if y.startswith(("ERRO", "nao", "VENCEU", "TEMPO", "DERROTA"))), sep="\n", flush=True)
    tudo = {}
    for c, w, k in casos:
        f = a.destino / pasta(c, w, k) / "jogo.log"
        x = f.read_text(encoding="utf-8", errors="replace") if f.is_file() else ""
        tudo.setdefault((c, w), []).append(ler(x) if a.normal or na_dificuldade(x, True) else None)
    if a.classe:
        for (c, w), v in tudo.items():
            print(f"{c:22} {a.classe:11} venceu {v.count('venceu')} de {len(v)}" + (f", sem prova {v.count(None)}" if None in v else ""))
        return 2 if any(None in v for v in tudo.values()) else 0
    s, linhas = julgar(tudo)
    print(*linhas, sep="\n")
    return s


if __name__ == "__main__":
    import trancada
    sys.exit(trancada.rodar(main))
