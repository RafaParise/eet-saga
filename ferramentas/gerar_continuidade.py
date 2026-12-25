#!/usr/bin/env python3
"""gerar_continuidade.py - monta mods/univo_continuidade: a volta do Icewind Dale sem perder item nem ouro (pedidos P50 e P51).

Medido em 23/12/2026 no mod iwd_eet_end: ao voltar, as listas iwdcrti1/iwdcrti2.2da tomam 194 itens (bolsas BAGH01 a 03 e HOLDING, chaves,
livros, a lamina de Aihonen...) e o roteiro idplres3 devolve so 10% do ouro ganho la. O componente 0 esvazia as listas; o 1 devolve o ouro inteiro.
O componente 2 trata a captura entre o Cerco de Dragonspear e o BG2: tudo o que a equipe levava caia num bau inalcancavel da AR0602 e o ouro numa
variavel que ninguem le. A captura fica igual; depois da cena da saida da masmorra, as coisas e o ouro aparecem nos escombros da AR0700.
O 3 tira a destruicao do equipamento de Edwin, Viconia, Dorn, Rasaad e Neera. O 4 traz a Coroa de Cobre (AR0406) quem so existe no BG1 ou em Dragonspear e ja andou com
a equipe, a MESMA ficha, com as falas de reencontro do proprio jogo; os dialogos e a historia nao mudam (P56 e P57).
O componente 2 so vale para save que ainda nao entrou na AR0700 (o save guarda a area como estava).
Instalar DEPOIS do iwd-fim. Desfazer: --uninstall do WeiDU.
Uso: python3 ferramentas/gerar_continuidade.py [--aplicar]   (sem --aplicar so mostra)
"""
import argparse
import re
from pathlib import Path

PASTA = Path(__file__).resolve().parent.parent / "mods" / "univo_continuidade"
FAIXAS = (500000, 100000, 50000, 10000, 5000, 1000, 500, 100, 50, 10, 5, 1)
VAZIA = "2DA V1.0\n*\n      ITEMS\n"


def roteiro_ouro():
    """O idplres3 com a mesma estrutura do original; cada moeda tirada conta uma, nao um decimo."""
    b = [f'IF\n  PartyGoldGT({v - 1})\nTHEN\n  RESPONSE #100\n    TakePartyGold({v})\n'
         f'    IncrementGlobal("FROM_IWD_PARTY_GOLD","GLOBAL",{v})\nEND\n' for v in FAIXAS]
    b.append('IF\n  PartyGoldLT(1)\nTHEN\n  RESPONSE #100\n    AddGlobals("IWD_PARTY_GOLD","FROM_IWD_PARTY_GOLD")\n'
             '    GiveObjectGoldGlobal("IWD_PARTY_GOLD","GLOBAL",Player1)\n    IncrementGlobal("All_Restored","MYAREA",1)\n    DestroySelf()\nEND\n')
    return "\n".join(b)


def devolvido(texto, ouro):
    """Quanto volta de `ouro`, executando os blocos do roteiro como o jogo: sempre o primeiro que vale."""
    blocos = [(int(g), int(t), int(i or 0)) for g, t, i in re.findall(
        r'PartyGoldGT\((\d+)\)\s*THEN\s*RESPONSE #100\s*TakePartyGold\((\d+)\)\s*(?:IncrementGlobal\("FROM_IWD_PARTY_GOLD","GLOBAL",(\d+)\))?', texto)]
    volta = 0
    while ouro > 0:
        _, tira, soma = next(b for b in blocos if ouro > b[0])
        ouro, volta = ouro - tira, volta + soma
    return volta


TP2 = """BACKUP ~univo_continuidade/backup~
AUTHOR ~Projeto EET~
VERSION ~1~

BEGIN ~Volta do Icewind Dale: nenhum item tomado da equipe~ DESIGNATED 0
REQUIRE_PREDICATE (FILE_EXISTS_IN_GAME ~iwdcrti1.2da~ AND FILE_EXISTS_IN_GAME ~iwdcrti2.2da~) ~Falta o iwd_eet_end (passo iwd-fim)~
COPY ~univo_continuidade/vazia.2da~ ~override/iwdcrti1.2da~
     ~univo_continuidade/vazia.2da~ ~override/iwdcrti2.2da~

BEGIN ~Volta do Icewind Dale: o ouro inteiro, nao 10%~ DESIGNATED 1
REQUIRE_PREDICATE (FILE_EXISTS_IN_GAME ~idplres3.bcs~) ~Falta o iwd_eet_end (passo iwd-fim)~
COMPILE ~univo_continuidade/idplres3.baf~
"""


# Os escombros ao lado de onde a equipe chega (cut01: 2753,868). O ponto de uso e chao livre no mapa de busca; o poligono cobre o entulho.
BAU = {"nome": "UVESCOMB", "uso": (2744, 906), "poligono": [(2762, 880), (2850, 880), (2860, 945), (2775, 945)]}


def roteiro_escombros():
    return ('IF\n  Global("CutScene01","AR0700",5)\n  Global("UVDEVOLVE","GLOBAL",0)\nTHEN\n  RESPONSE #100\n'
            '    SetGlobal("UVDEVOLVE","GLOBAL",1)\n'
            f'    MoveContainerContents("AR0602*K#ImportContainer","AR0700*{BAU["nome"]}")\n'
            '    GiveObjectGoldGlobal("K#ImportGold","GLOBAL",Player1)\n    SetGlobal("K#ImportGold","GLOBAL",0)\n'
            f'    AddMapNote([{BAU["uso"][0]}.{BAU["uso"][1]}],%uv_nota%)\n    DisplayStringHead(Player1,%uv_fala%)\n    Continue()\nEND\n')


def tp2_escombros():
    xs, ys = zip(*BAU["poligono"])
    vertices = "\n".join(f"      fj_vertex_{i} = {x} + ({y} << 16)" for i, (x, y) in enumerate(BAU["poligono"]))
    return f"""
BEGIN ~Saida da masmorra de Irenicus: o que tiraram da equipe volta nos escombros~ DESIGNATED 2
REQUIRE_PREDICATE (FILE_EXISTS_IN_GAME ~k#telbgt.bcs~) ~Falta o EET~
OUTER_SET uv_nota = RESOLVE_STR_REF(~Escombros: os pertences da equipe~)
OUTER_SET uv_fala = RESOLVE_STR_REF(~Entre os escombros da masmorra estão as coisas que tiraram de nós.~)
COPY_EXISTING ~ar0700.are~ ~override~
  LPF fj_are_structure
    INT_VAR
      fj_loc_x = {BAU["uso"][0]}
      fj_loc_y = {BAU["uso"][1]}
      fj_type = 8
      fj_trap_loc_x = {BAU["uso"][0]}
      fj_trap_loc_y = {BAU["uso"][1]}
      fj_box_left = {min(xs)}
      fj_box_top = {min(ys)}
      fj_box_right = {max(xs)}
      fj_box_bottom = {max(ys)}
{vertices}
    STR_VAR
      fj_structure_type = container
      fj_name = ~{BAU["nome"]}~
  END
BUT_ONLY
EXTEND_TOP ~ar0700.bcs~ ~univo_continuidade/escombros.baf~ EVALUATE_BUFFER
"""


# (roteiro, pessoa, itens que o EET recria logo depois): quem foi dispensado antes do BG2 perdia tudo o que vestia
DESTROI = [("ar0304", "Edwin", ["MISC89", "MISC89_"]), ("ar0900", "Dorn", ["SW2HD1"]), ("ar1000", "Viconia", []),
           ("ar2000", "Rasaad", ["RSBRAC", "RSBOOT"]), ("ohnmcut1", "Neera", ["NEBELT01", "STAFN1"])]


def tp2_equipamento():
    t = "\nBEGIN ~Recrutaveis que esperam no BG2 nao perdem o que vestiam~ DESIGNATED 3\nREQUIRE_PREDICATE (FILE_EXISTS_IN_GAME ~k#telbgt.bcs~) ~Falta o EET~\n"
    for bcs, nome, itens in DESTROI:
        velho = f'ActionOverride("{nome}",DestroyAllEquipment())'
        novo = "\n    ".join(f'ActionOverride("{nome}",DestroyItem("{i}"))' for i in itens)
        t += (f"COPY_EXISTING ~{bcs}.bcs~ ~override~\n  DECOMPILE_AND_PATCH BEGIN\n    COUNT_REGEXP_INSTANCES EXACT_MATCH ~{velho}~ uv_n\n"
              f"    PATCH_IF uv_n != 1 BEGIN PATCH_FAIL ~{bcs}: %uv_n% destruicoes de {nome}, esperava 1~ END\n"
              f"    REPLACE_TEXTUALLY EXACT_MATCH ~{velho}~ ~{novo}~\n  END\nBUT_ONLY\n")
    return t


# Quem so existe no BG1: (nome interno, dialogo de reencontro do proprio jogo, lugar na Coroa de Cobre medido com posicoes_livres.py).
# Fora, de proposito: Khalid, Dynaheir e Skie (a historia os mata). Garrick e Quayle so entram porque rebatiza() da outro nome interno as fichas do BG2.
COMPANHEIROS = [("Kivan", "KIVANP", (1480, 1914)), ("Coran", "CORANP", (1416, 1914)), ("Safana", "SAFANP", (1480, 1866)),
                ("Ajantis", "AJANTP", (1480, 1962)), ("Branwen", "BRANWP", (1544, 1914)), ("Yeslick", "YESLIP", (1416, 1866)),
                ("Alora", "ALORAP", (1416, 1962)), ("Xan", "XANP", (1544, 1866)), ("Faldorn", "FALDOP", (1464, 2010)),
                ("Kagain", "KAGAIP", (1608, 1902)), ("Sharteel", "SHARTP", (1352, 1938)), ("Eldoth", "ELDOTP", (1528, 1818)),
                ("Xzar", "XZARP", (1400, 2010)), ("Montaron", "MONTAP", (1608, 1854)), ("Tiax", "TIAXP", (1336, 1986)),
                ("Baeloth", "BAELOTHP", (1336, 1830)),
                # os quatro de Dragonspear: a fala de reencontro deles pede bd_joined = 0
                ("Corwin", "BDCORWIN", (1592, 1806)), ("Glint", "BDGLINT", (1288, 1866)),
                ("Mkhiin", "BDMKHIIN", (1544, 1770)), ("Voghiln", "BDVOGHIL", (1384, 2058)),
                ("Garrick", "GARRIP", (1336, 1782)), ("Quayle", "QUAYLP", (1272, 1818))]


# O BG2 tem outra ficha com o MESMO nome interno: (ficha, nome novo com o mesmo numero de letras, roteiros, dialogos). So o que se refere a PESSOA muda;
# variavel, temporizador ("Garrick","GLOBAL"), arquivo (CreateCreatureEffect("Quayle")) e a Quaylem ficam. Nenhuma fala muda.
REBATIZA = [("garrick", "UVGARRI", [], ["tcyrando"]),
            ("quayle", "UVQUAY", ["aerie", "ar0607"], ["aemess", "aerie", "aeriej", "aeriep", "baerie", "jaheiraj", "kalah2", "raelis"])]
PESSOA = r"Dead\|See\|StateCheck\|ActionOverride\|Heard\|Allegiance"


def tp2_rebatiza():
    def pessoa(velho, novo):
        return rf'REPLACE_TEXTUALLY CASE_INSENSITIVE ~\({PESSOA}\)("{velho}"~ ~\1("{novo}"~' + "\n"
    t = "\n// Garrick e Quayle do BG2 com outro nome interno, para os do BG1 poderem chegar\n"
    for velho, novo, roteiros, dialogos in REBATIZA:
        t += f"COPY_EXISTING ~{velho}.cre~ ~override~\n  WRITE_ASCIIE 0x280 ~{novo}~ #32\nBUT_ONLY\n"
        for b in roteiros:  # a morte tambem se le na variavel SPRITE_IS_DEAD
            t += (f"COPY_EXISTING ~{b}.bcs~ ~override~\n  DECOMPILE_AND_PATCH BEGIN\n    " + pessoa(velho, novo)
                  + f'    REPLACE_TEXTUALLY CASE_INSENSITIVE ~SPRITE_IS_DEAD{velho}"~ ~SPRITE_IS_DEAD{novo}"~\n  END\nBUT_ONLY\n')
        for d in dialogos:  # mesmo numero de letras: troca direta no arquivo, sem recompilar a conversa
            t += f"COPY_EXISTING ~{d}.dlg~ ~override~\n  " + pessoa(velho, novo) + "BUT_ONLY\n"
    return t


def roteiro_companheiros():
    fecha = "".join(f'    SetGlobal("cd_no_travel_{i}_all","GLOBAL",1)\n' for i in ("fai", "jugg", "nashi", "esong"))
    t = ('IF\n  Global("UVESTALAGENS","GLOBAL",0)\nTHEN\n  RESPONSE #100\n    SetGlobal("UVESTALAGENS","GLOBAL",1)\n' + fecha + "    Continue()\nEND\n\n")
    for nome, dlg, (x, y) in COMPANHEIROS:
        def faz(acao, quem=nome):
            return f'    ActionOverride("{quem}",{acao})\n'
        t += (f'IF\n  Global("UV{nome}","GLOBAL",0)\n  BeenInParty("{nome}")\n  !InPartyAllowDead("{nome}")\n'
              f'  !StateCheck("{nome}",STATE_REALLY_DEAD)\nTHEN\n  RESPONSE #100\n    SetGlobal("UV{nome}","GLOBAL",1)\n'
              + "".join(faz(f'ChangeAIScript("",{v})') for v in ("OVERRIDE", "CLASS", "RACE", "GENERAL", "DEFAULT"))
              + faz(f'SetDialog("{dlg}")') + faz('SetGlobal("KickedOut","LOCALS",1)') + faz('SetGlobal("bd_joined","LOCALS",0)')
              + f'    MoveGlobal("AR0406","{nome}",[{x}.{y}])\n' + faz("Face(S)") + "    Continue()\nEND\n\n")
    return t


TP2_COMPANHEIROS = """
BEGIN ~Os companheiros do BG1 e de Dragonspear esperam na Coroa de Cobre~ DESIGNATED 4
REQUIRE_PREDICATE (FILE_EXISTS_IN_GAME ~k#telbgt.bcs~) ~Falta o EET~
EXTEND_TOP ~ar0406.bcs~ ~univo_continuidade/companheiros.baf~
"""


# Na ida ao BG2 o jogo tira da equipe 35 itens unicos (Varscona, Elmo de Balduran...) para espalha-los como achado; o que nao tem lugar certo some (visto em jogo:
# o Chapeu de Bardo do Garrick, 23/12). Pela regra do Rafael (P51 e P56) o dono fica com o dele: o bloco continua la, mas nunca vale.
GUARDA_ITENS = r"""
BEGIN ~Na ida ao BG2 ninguem perde os itens unicos que leva~ DESIGNATED 5
REQUIRE_PREDICATE (FILE_EXISTS_IN_GAME ~k#telbgt.bcs~) ~Falta o EET~
ACTION_FOR_EACH uv_b IN ~k#telbgt~ ~bdsodimp~ BEGIN
  ACTION_IF FILE_EXISTS_IN_GAME ~%uv_b%.bcs~ BEGIN
    COPY_EXISTING ~%uv_b%.bcs~ ~override~
      DECOMPILE_AND_PATCH BEGIN
        COUNT_REGEXP_INSTANCES ~PartyHasItem(~ uv_n
        PATCH_IF uv_n < 5 BEGIN PATCH_FAIL ~%uv_b%: so %uv_n% itens na lista, esperava mais~ END
        REPLACE_TEXTUALLY ~PartyHasItem(\("[^"]+"\))~ ~False() PartyHasItem(\1)~
      END
    BUT_ONLY
  END
END
"""


def arquivos():
    return {"univo_continuidade.tp2": TP2 + tp2_escombros() + tp2_equipamento() + TP2_COMPANHEIROS + tp2_rebatiza() + GUARDA_ITENS, "companheiros.baf": roteiro_companheiros(),
            "escombros.baf": roteiro_escombros(), "vazia.2da": VAZIA, "idplres3.baf": roteiro_ouro()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    for nome, texto in arquivos().items():
        if a.aplicar:
            PASTA.mkdir(parents=True, exist_ok=True)
            (PASTA / nome).write_text(texto, encoding="utf-8", newline="\n")
        print(("gravado " if a.aplicar else "simulado ") + str(PASTA / nome))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
