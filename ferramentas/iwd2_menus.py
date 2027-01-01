#!/usr/bin/env python3
"""Escreve mods/iwd2_ui/menus/*.menu: os menus do jogo com as posicoes das telas (CHU) do Icewind Dale 2 (P83).

iwd2_menus.py            escreve
iwd2_menus.py --conferir 0 = os arquivos do projeto sao os deste gerador

Posicoes em pontos da tela de 800x600 do IWD2, ampliadas 1,28 (1024x768). A faixa de baixo tem 1366x214 e as telas, 1024x554 acima dela.
O espaco de menus do jogo tem 768 de altura (medido em foto, 24/12/2026), 1:1 na tela 1366x768 do Rafael.
As acoes sao as da LeUI: so mudam lugar, tamanho e arte.
"""
import sys
from pathlib import Path

import opcoes_motor

PASTA = Path(__file__).resolve().parent.parent / "mods" / "iwd2_ui" / "menus"
LADO = 171          # onde comeca o centro de 1024 na faixa de 1366
MENS = 77           # altura da linha de acoes; as mensagens vem abaixo
MUNDO = "worldScreen == e:GetActiveEngine() and showJournal == 0"


def e(v):
    return round(v * 1.28)


def area(x, y, w, h, dx=0, dy=0):
    return f"area {dx + e(x)} {dy + e(y)} {e(x + w) - e(x)} {e(y + h) - e(y)}"


def lua(corpo):
    return '"\n' + "\n".join("\t\t\t" + x for x in corpo.strip("\n").split("\n")) + '\n\t\t"'


def item(tipo, *linhas):
    return f"\t{tipo}\n\t{{\n" + "".join(f"\t\t{x}\n" for x in linhas if x) + "\t}\n"


def menu(nome, corpo, *cabeca):
    return f"menu\n{{\n\tname '{nome}'\n" + "".join(f"\t{x}\n" for x in cabeca) + corpo + "}\n"


LINHAS = "column { width 100 label { area 0 0 690 -1 text lua \"clean(combatLog[rowNumber])\" text style \"normal\" } }"
BAIXO = ("align center bottom", "ignoreEsc")
# dois pontos nos cantos dao ao menu o tamanho da faixa; um rotulo inteiro engole o clique dos menus de baixo
MOLDE = item("label", "area 0 0 1 1") + item("label", "area 1365 213 1 1")
PAUSA = "if showJournal == 0 and e:GetActiveEngine() == worldScreen then\n\twasPaused = worldScreen:CheckIfPaused()\nend\n"
VOLTA = "if showJournal == 1 then\n\te:GetActiveEngine():OnLeftPanelButtonClick(2)\nend\n"


def painel(n):
    return f"e:GetActiveEngine():OnLeftPanelButtonClick({n})"


def esquerda():
    s = MOLDE
    s += "".join(f'\tlabel {{ enabled "codeId({c}) ~= nil" on {chr(c - 32)} action "keyPress({c})"}}\n' for c in range(97, 123))
    mago, clerigo = "getTooltipWithHotkey(5,16309)", "getTooltipWithHotkey(6,14930)"
    # (x, y, w, h na janela GUIW08/0, ciclo do GCOMMBTN, dica, acao, acao do botao direito, extras)
    for x, y, w, h, ciclo, dica, acao, outra, *extra in (
        (600, 22, 40, 30, 2, "getTooltipWithHotkey(1,16306)", PAUSA + painel(4), ""),
        (630, 17, 48, 33, 3, "getTooltipWithHotkey(0,16307)", PAUSA + painel(3), ""),
        (668, 21, 45, 32, 4, f"{mago} .. '\\n' .. {clerigo}", PAUSA + painel(5), PAUSA + painel(6)),
        (600, 57, 39, 32, 7, "getTooltipWithHotkey(4,16310)", VOLTA + painel(1),
         "fromAreaMap = false\nworldMapScreen:StartWorldMap(0)\ne:SelectEngine(worldMapScreen)"),
        (628, 60, 52, 36, 6, "getTooltipWithHotkey(3,16308)", PAUSA + painel(0) + "\n" + painel(2), ""),
        (670, 57, 41, 33, 5, "getTooltipWithHotkey(7,16311)", PAUSA + painel(7), ""),
        (576, 3, 30, 36, 0, "Infinity_FetchString(10485)", "game:SelectAll()", "", f'enabled "{MUNDO}"', 'actionDbl "game:CenterOnGroupLeader()"'),
        (703, 2, 31, 35, 1, "getTooltipWithHotkey(31,11942)", "e:GetActiveEngine():OnRestButtonClick()", ""),
        (575, 72, 31, 35, 8, "getPartyAITooltip()", "game:ToggleAI()", "", f'enabled "{MUNDO}"', "toggle aiButtonToggle"),
    ):
        s += item("button", area(x, y, w, h, LADO, MENS), "bam UI2RODA", f"sequence {ciclo}", *extra, f'tooltip lua "{dica}"',
                  'clickable lua "sidebarsGreyed ~= 1"', "action", lua(acao), "actionAlt" if outra else "", lua(outra) if outra else "")
    # os olhos do mago acendem: destacar objetos. As duas placas das asas levam o que o IWD2 nao tinha
    s += item("button", f'enabled "{MUNDO}"', area(757, 1, 26, 45, LADO, MENS), "bam UI2RODA", "sequence 9", "toggle highlightButtonToggle",
              'tooltip lua "Infinity_FetchString(engine_mode == 0 and 32729 or 103144)"', 'clickable lua "sidebarsGreyed ~= 1"',
              'action "worldScreen:SetHighlightEnabled(highlightButtonToggle == 1)"')
    s += item("button", f'enabled "{MUNDO}"', "area 12 16 146 46", 'text lua "Infinity_FetchString(engine_mode == 0 and 32217 or 99897)"', 'text style "label"',
              "text point 9", "toggle groundItemsButtonToggle", 'clickable lua "sidebarsGreyed ~= 1"', "action",
              lua("if(groundItemsButtonToggle == 1) then\n\tworldScreen:StartGroundItems()\nelse\n\tworldScreen:StopGroundItems()\nend"))
    s += item("button", f'enabled "{MUNDO}"', "area 1208 16 146 46", 'text lua "Infinity_FetchString(engine_mode == 0 and 31813 or 74261)"', 'text style "label"',
              "text point 9", 'clickable lua "sidebarsGreyed ~= 1"', 'action "worldScreen:OnQuickSaveButtonClick(false)"',
              'actionAlt "worldScreen:OnQuickSaveButtonClick(true)"')
    # fora do mundo o motor fecha a janela de mensagens; no IWD2 o texto continua la
    s += item("list", LINHAS, f'enabled "not ({MUNDO})"', area(10, 5, 556, 97, LADO, MENS), "rowheight dynamic", 'table "combatLog"', "hideHighlight",
              "scrollbar 'UI2ROLA'")
    globo = area(736, 43, 64, 64, LADO, MENS)
    s += item("label", globo, "bam UI2GLOBO", 'frame lua "math.floor(timer:GetCurrentTime() / 4) % 32"')
    s += item("button", f'enabled "{MUNDO}"', globo, 'tooltip lua "worldScreen:GetCurrentTimeString()"', 'clickable lua "sidebarsGreyed ~= 1"',
              'action "worldScreen:TogglePauseGame(true)"')
    s += item("button", 'enabled "worldScreen ~= e:GetActiveEngine() or showJournal == 1"', globo, 'tooltip lua "getTooltipWithHotkey(2,16313)"',
              'clickable lua "sidebarsGreyed ~= 1"', "action", lua(VOLTA + painel(0)))
    # a aparencia escolhida e entregue quando a pessoa ja esta no jogo (univo_aparencia); escondido: o item so existe para rodar a cada quadro
    s += item("label", "area 0 0 1 1", 'text lua "uvAparTick and uvAparTick() or \'\'"', "text style 'normal'")
    return menu("LEFT_SIDEBAR", s, *BAIXO)


VIDA = '''`
-- cor da barra de vida do Icewind Dale 2: o motor so entrega a vida no texto do retrato ("12/12")
function ui2Vida(id)
	local a, b = string.match(Infinity_GetPortraitTooltip(id) or "", "(%-?%d+)%s*/%s*(%d+)")
	a, b = tonumber(a), tonumber(b)
	if not a or not b or b <= 0 then return 0 end
	local p = a / b
	if p >= 1 then return 1 elseif p >= 0.5 then return 2 elseif p >= 0.25 then return 3 end
	return 4
end
`
'''


def retrato(i):
    return area(505 + 49 * i, 4, 46, 46, LADO)


def direita():
    # o motor abre a direita ANTES da esquerda: a faixa de fundo tem de estar aqui, senao cobre os retratos
    s = item("label", "name 'rightSidebarBackground'", "area 0 0 1366 214", "mosaic UI2BAIXO")
    for i in range(6):
        tem = f'enabled "Infinity_GetNumCharacters() > {i}"'
        s += item("button", retrato(i), f"portrait {i}", tem, f'glow lua "draggedPortrait and mouseOverPortrait == {i}"',
                  f'action "Infinity_OnPortraitLClick({i})"', f'actionAlt "onPortraitRClick({i})"', f'actionDbl "Infinity_OnPortraitDblClick({i})"',
                  f'actionDrag "Infinity_SwapWithPortrait({i})"', f'actionEnter "mouseOverPortrait = {i}"', 'actionExit "mouseOverPortrait = -1"',
                  f'actionSimpleDrag "draggedPortrait = {i}"', f'actionSimpleDrop "swapPortraits({i})"',
                  f'tooltip lua "Infinity_GetPortraitTooltip({i})"', 'clickable lua "sidebarsGreyed ~= 1"')
        s += item("label", area(506 + 49 * i, 52, 45, 4, LADO), tem, "bam UI2VIDA", f'frame lua "ui2Vida({i})"')
    abre = "if(worldScreen == e:GetActiveEngine() and game:GetPartyAI()) then aiButtonToggle = 1 end\n" \
           "if(worldScreen == e:GetActiveEngine()) then Infinity_PushMenu('WORLD_LEVEL_UP_BUTTONS') end"
    return VIDA + menu("RIGHT_SIDEBAR", s, *BAIXO, "onOpen", lua(abre), "onClose", lua("Infinity_PopMenu('WORLD_LEVEL_UP_BUTTONS')"))


def subir_nivel():
    return menu("WORLD_LEVEL_UP_BUTTONS", MOLDE + "".join(
        item("button", f'enabled "draggedPortrait == nil and Infinity_CanLevelUp({i})"', retrato(i), "sequence 0", f'action "selectPortrait({i})"',
             f'actionAlt "Infinity_OnPortraitRClick({i})"', "pulse 1") for i in range(6)), *BAIXO)


def acoes():
    abre = "Infinity_PushMenu('WORLD_MESSAGES')\nif(groundItemsButtonToggle == 1) then\n\tworldScreen:StartGroundItems()\nend\n" \
           "worldScreen:SetHighlightEnabled(highlightButtonToggle == 1)"
    return menu("WORLD_ACTIONBAR", MOLDE + "".join(
        item("button", area(6 + 41 * i, 12, 38, 38, LADO), f"actionBar {i}", f'enabled "buttonArray:GetButtonEnabled({i})"',
             f'tooltip lua "getActionBarTooltip({i})"', f'action "buttonArray:OnLButtonPressed({i})"',
             f'actionAlt "buttonArray:OnRButtonPressed({i})"') for i in range(12)),
        'enabled "showJournal == 0"', *BAIXO, "onOpen", lua(abre), "onClose", lua("Infinity_PopMenu('WORLD_QUICKLOOT')\nInfinity_PopMenu('WORLD_MESSAGES')"))


def mensagens():
    s = MOLDE + item("label", "name 'messagesRect'", "area 178 74 719 140")  # a altura diz a LeUI onde por o saque rapido (h + 78)
    s += item("list", LINHAS,
              'name "worldMessageBox"', area(10, 5, 556, 97, LADO, MENS), "rowheight dynamic", 'table "combatLog"', "hideHighlight",
              "scrollbar 'UI2ROLA'", 'scrollbar func "chatboxScroll"', "scrollbar skipReset")
    s += item("handle", "name 'messagesHandleY'", "area 0 0 1 1")
    return menu("WORLD_MESSAGES", s, 'enabled "showJournal == 0"', *BAIXO, "onOpen", lua("chatboxScrollToBottom = 1"))


TELA = ("align center top", "ignoreEsc")  # telas de 1024x554 acima da faixa


def rotulo(texto, x, y, w, h, *extra, em=(0, 0), estilo="label"):
    return item("label", area(x, y, w, h, *em), f"text {texto}", f'text style "{estilo}"', "text align center center", *extra)


def botao(texto, x, y, acao, *extra, em=(0, 0), arte="UI2BTN", ciclo=0):
    w, h = {"UI2BTN": (117, 25), "UI2MED": (156, 24), "UI2GRA": (253, 32)}[arte]
    return item("button", area(x, y, w, h, *em), f"bam {arte}", f"sequence {ciclo}", f"text {texto}", 'text style "button"', "text point 10", *extra,
                "action", lua(acao))


def janela(arte, x, y, w, h):
    """Janela por cima da tela: (onde ela comeca, os itens de fundo). Dois pontos nos cantos dao ao menu os 1024 de largura."""
    em = (e(x), e(y))
    return em, (item("label", "area 0 0 1 1") + item("label", "area 1023 0 1 1") + item("label", f"area {em[0]} {em[1]} {e(w)} {e(h)}", f"mosaic {arte}"))


def tecla(nome, acao):
    return item("button", f"on {nome}", "action", lua(acao))


def encaixe(n, x, y, quem, *extra):
    return "\tslot { " + " ".join((f'name "slot_inv_{n}"', area(x, y, 36, 36), "bam UI2SLOT", f'slotinfo "characters[id].equipment.{quem}"', *extra)) + " }\n"


def inventario():
    s = item("label", "area 0 0 1024 554", "mosaic UI2INV")
    s += rotulo('lua "characters[id].name"', 22, 23, 206, 28)
    s += item("button", area(22, 23, 206, 28), 'tooltip lua "characters[id].class"')
    for t, x, y, w in (("QUICK_WEAPONS_LABEL", 575, 20, 206), ("QUIVER_LABEL", 574, 130, 111), ("QUICK_ITEMS_LABEL", 574, 200, 111)):
        s += rotulo(f'"{t}"', x, y, w, 22, "text point 11")
    s += rotulo("lua \"getUiString('GROUND_LABEL') .. ' ' .. Infinity_GetCurrentGroundPage() + 1 .. '/' .. Infinity_GetMaxGroundPage() + 1\"",
                574, 270, 111, 22, "text point 11")
    s += item("button", "area 461 130 128 160", "paperdoll 1", 'actionDrag "Infinity_SwapWithAppearance()"')
    s += rotulo('lua "characters[id].gold"', 726, 141, 48, 20, "text point 11")
    # as duas estatuas: classe de armadura e pontos de vida
    s += rotulo('lua "characters[id].AC.current"', 711, 243, 54, 32)
    s += item("button", area(700, 172, 76, 112), "tooltip lua \"getUiString('ARMOR_CLASS_LABEL')\"")
    s += rotulo("lua \"characters[id].HP.current .. '\\n' .. characters[id].HP.max\"", 710, 350, 54, 40)
    s += item("button", area(700, 292, 76, 112), "tooltip lua \"getUiString('HIT_POINTS_LABEL')\"")
    # painel da esquerda: os detalhes, com titulos que abrem e fecham
    titulo = 'enabled "inventoryStats[rowNumber][1] == 1"'
    linha = 'enabled "inventoryStats[rowNumber][1] == 2 or inventoryStats[rowNumber][1] == 3"'
    s += item("list", "column { width 100",
              f"\tlabel {{ area 0 0 244 26 {titulo} text lua \"inventoryStats[rowNumber][2]\" text style 'normal' text color 'D' text align left center text useFontZoom 0 }}",
              "\tlabel { area 224 0 20 26 enabled \"inventoryStats[rowNumber][1] == 1 and inventoryShow[inventoryStats[rowNumber][3]] == 0\" "
              "text lua \"'v'\" text style 'normal' text color 'D' text align center center text useFontZoom 0 }",
              f"\tlabel {{ area 6 0 238 -1 {linha} text lua \"inventoryStats[rowNumber][2]\" text style 'normal' text align left center }}",
              "\tlabel { area 6 0 238 -1 enabled \"inventoryStats[rowNumber][1] == 3\" text lua \"inventoryStats[rowNumber][3]\" text style 'normal' "
              "text align right center }", "}",
              area(23, 82, 206, 324), "rowheight dynamic", "hidehighlight", 'table "buildInventoryStats()"', "var inventoryVar", "scrollbar 'UI2ROLA'",
              'scrollbar func "inventoryScroll"', "action",
              lua("local l = inventoryStats[inventoryVar]\nif l ~= nil and l[1] == 1 and l[3] ~= nil then\n"
                  "\tinventoryShow[l[3]] = inventoryShow[l[3]] == 1 and 0 or 1\nend"))
    # placa da terceira fileira: aviso a esquerda; acerto, dano e ataques a direita
    s += item("text", area(255, 381, 142, 32), 'text lua "TEXT_inventoryError"', "text style normal", "text point 10")
    for i, (v, d) in enumerate((("getInventoryTHAC0()", "THAC0_LABEL"), ("getInventoryDamage()", "DAMAGE_LABEL"),
                                ("characters[id].proficiencies.numAttacks.current", "NUM_ATTACKS_LABEL"))):
        s += rotulo(f'lua "{v}"', 405 + 50 * i, 379, 48, 36, "text point 10")
        s += item("button", area(405 + 50 * i, 379, 48, 36), f"tooltip lua \"getUiString('{d}')\"")
    s += item("button", area(341, 279, 117, 18), "encumbrance")
    s += item("label", "area 487 358 50 22", "mosaic UI2PESO")  # cobre a mochila que o motor desenha entre os dois numeros
    for i, (x, y) in enumerate(((600, 49), (600, 89), (707, 49), (707, 89))):
        s += encaixe(i + 1, x, y, f"weapon{i}")
    for i in range(3):
        s += encaixe(5 + i, 572 + 39 * i, 228, f"personal{i}") + encaixe(15 + i, 572 + 39 * i, 158, f"quiver{i}")
    for n, x, y, q in ((11, 255, 22, "armor"), (12, 255, 136, "gauntlets"), (13, 383, 22, "helmet"), (14, 446, 22, "amulet"), (21, 510, 22, "belt"),
                       (22, 255, 79, "ringleft"), (23, 510, 79, "ringright"), (24, 319, 22, "cloak"), (25, 510, 136, "boots"), (26, 639, 49, "shield")):
        s += encaixe(n, x, y, q)
    for i in range(16):
        s += encaixe(30 + i, 251 + 38 * (i // 2), 299 + 40 * (i % 2), f"group{i}")
    chao = area(572, 299, 114, 116)
    s += item("list", "column { width 100 label { area 0 0 100 106 } }", chao, "hidehighlight", "rowheight 106",
              'table "makeTable(Infinity_GetMaxGroundPage() + 1)"', 'scrollbar func "groundScroll"')
    for i in range(8):
        s += encaixe(68 + i, 572 + 39 * (i % 3), 299 + 40 * (i // 3), f"ground{i}", 'actionScroll "scrollGroundItems()"')
    # o nono lugar do chao passa a pagina
    s += item("button", area(650, 379, 36, 36), 'enabled "Infinity_GetMaxGroundPage() > 0"', "text lua \"'>'\"", 'text style "label"', "action",
              lua("if Infinity_GetCurrentGroundPage() < Infinity_GetMaxGroundPage() then\n\tInfinity_OnGroundPage(1)\nelse\n"
                  "\tInfinity_OnGroundPage(-Infinity_GetMaxGroundPage())\nend\nforceGroundScroll = true"))
    for x, y, cor in ((252, 191, 6), (252, 231, 3), (507, 191, 2), (507, 231, 1)):  # cabelo, pele, roupa maior e menor
        s += item("button", area(x, y, 42, 42), "bam UI2COR", f"colordisplay {cor}", "action \"Infinity_PushMenu('CHARACTER_COLOR', 0, 0)\"")
    s += item("label", "area 0 0 1024 554", 'enabled "shouldGreyOutInventory()"', "fill 0 0 0 200")  # por ultimo: cobre tudo
    return menu("INVENTORY", s, *TELA, "onOpen", lua("Infinity_ActivateInventory()\npushSidebars()\ndoubleClickEventScheduled = nil"),
                "onClose", lua("Infinity_PopMenu('CHARACTER_COLOR')\nInfinity_PopMenu('ITEM_DESCRIPTION')\npopSidebars()"))


def descricao():
    em, s = janela("UI2ITEM", 144, 15, 513, 481)
    s += rotulo('lua "itemDesc.item.name"', 36, 37, 357, 30, em=em)
    s += item("label", area(443, 34, 36, 36, *em), "bam UI2SLOT", 'icon lua "itemDesc.item.icon"')
    s += item("list", "column { width 100",
              "\tlabel { area 0 0 550 26 enabled \"rowNumber == 1 and itemDesc.item.identified == 0\" text lua \"Infinity_FetchString(17108)\" "
              "text style 'normal' text color 'D' text align center center }",
              "\tlabel { area 0 0 550 -1 enabled \"rowNumber == 2\" text lua \"itemDesc.item.description\" text style 'normal' }",
              "\tlabel { area 0 0 550 250 enabled \"rowNumber == 3\" bam lua \"itemDesc.item.descPicture\" sequence 0 frame 0 align center center }", "}",
              area(23, 112, 468, 306, *em), "rowheight dynamic", "hidehighlight", 'table "makeTable(3)"', "scrollbar 'UI2ROLA'")
    pode = 'clickable lua "itemDesc.item.identified == 1 or Infinity_Get{}IdentifyEnabled(itemDesc.id)"'
    s += botao('lua "itemDescLeftButtonText()"', 20, 432, "itemDescLeftButtonAction()", 'enabled "itemDescLeftButtonEnabled()"', pode.format("Spell"),
               em=em, arte="UI2MED")
    tinta = "uvTinta and uvTinta()"  # as tintas do Rupert abrem a janela de cores (univo_aparencia) em vez de serem bebidas
    s += botao(f"lua \"{tinta} and 'Usar a tinta' or itemDescRightButtonText()\"", 179, 432, f"if {tinta} then uvTintaUsa() else itemDescRightButtonAction() end",
               f'enabled "itemDescRightButtonEnabled() or {tinta}"', pode.format("Scroll"),
               em=em, arte="UI2MED", ciclo=1)
    s += botao('"DONE_BUTTON"', 338, 432, "Infinity_PopMenu()", em=em, arte="UI2MED", ciclo=2)
    return menu("ITEM_DESCRIPTION", s, "align center top", "modal", "onOpen",
                lua("Infinity_PlaySound('GAM_03')\ncomputeSplitPosition(itemDesc.item.description, 'itemDescriptionSplit')"),
                "onClose", lua("Infinity_PlaySound('GAM_04')"))


def habilidades():
    em, s = janela("UI2HAB", 252, 35, 299, 386)
    s = item("label", "area 0 0 1024 554", "fill 0 0 0 120") + s
    s += rotulo('"ITEM_ABILITIES_TITLE"', 23, 22, 254, 20, em=em)
    for i in (1, 2, 3):
        a = f"characters[id].equipment[selectedSlot].abilities[{i}]"
        s += item("text", area(71, 12 + 40 * i, 205, 32, *em), f'enabled "{a} ~= nil"', f'text lua "{a}.text"', 'text style "label"', "text point 10",
                  "text align center center", f'action "selectedAbility = {i}"')
        s += item("button", area(20, 10 + 40 * i, 36, 36, *em), "bam UI2SLOT", f'frame lua "selectedAbility == {i} and 2 or 0"', f'enabled "{a} ~= nil"',
                  f'icon lua "{a}.icon"', f'action "selectedAbility = {i}"')
    s += item("text", area(24, 175, 232, 155, *em), "text 11322", "text style normal")
    s += botao('"DONE_BUTTON"', 21, 339, "local itemNum = characters[id].equipment[selectedSlot].abilities[selectedAbility].itemNum\n"
               "Infinity_SelectItemAbility(selectedAbility - 1, itemNum, characters[id].equipment[selectedSlot].id)\nInfinity_PopMenu()", em=em)
    s += botao('"CANCEL_BUTTON"', 162, 339, "Infinity_PopMenu()", em=em, ciclo=1)
    return menu("ITEM_ABILITIES", s, "align center top", 'onOpen "initAbilities()"')




def cores():
    """Modelo, sete cores em quadrados e o boneco em quatro armaduras (P98, P101 a P103, P110, P114). A logica e as artes UVA* e UVF* sao do mod univo_aparencia."""
    s = item("label", "area 0 0 1024 768", "mosaic UI2APAR") + rotulo("lua \"uvModo and uvModoTitulo() or getUiString('COLOR_CHOICES_TITLE')\"", 174, 22, 452, 29, estilo="title")
    s += item("text", "area 222 83 580 26", 'text lua "uvAparNome()"', 'text style "label"', "text point 11", "text align center center")
    s += item("list", "column { width 100", "\tlabel { area 0 0 262 34 fill 90 74 40 160 enabled \"rowNumber == uvLinha\" }",
              "\tlabel { area 6 0 254 34 text lua \"uvModelos[uvVistos[rowNumber]].nome\" text style 'normal' text point 10 text align left center }", "}",
              "area 36 152 288 460", "rowheight 34", "hidehighlight", 'table "uvVistos"', "var uvLinha", "scrollbar 'UI2ROLA'", 'action "uvAparModelo(uvLinha)"')
    s += item("button", "area 36 630 288 32", "bam UI2OPB", 'text lua "uvTodas and \'Só os da raça\' or \'Todos os modelos\'"', 'text style "button"', "text point 10",
              'action "uvTodas = not uvTodas\n\t\t\tuvAparFiltra()"')
    for a in range(1, 5):
        x = 348 + 162 * (a - 1)
        for p in range(1, 8):
            s += item("label", f"area {x + 15} 148 128 160", f'enabled "uvAparTem({a})"', f'bam lua "uvAparBam({p})"', "sequence 0", f'frame lua "uvAparQuadro({a},{p})"')
        s += item("text", f"area {x} 303 158 18", f'text lua "uvAparLegenda({a})"', "text style 'normal'", "text point 10", "text align center center")
    for p in range(1, 8):
        x = 347 + 93 * (p - 1)
        s += item("label", f"area {x + 25} 330 42 42", "bam UVACOR", "sequence 0", f'frame lua "uvEsc[uvPartes[{p}][1]] or 0"')
        s += item("text", f"area {x} 372 91 20", f'text lua "uvModo and uvModoParte({p}) or uvPartes[{p}][2]"', "text style 'normal'", "text point 10", "text align center center")
        s += item("label", f"area {x} 329 91 64", f'enabled "uvParte == {p}"', "fill 220 190 110 45")
        s += item("button", f"area {x} 329 91 64", f'action "uvAparParte({p})"')
    # a grade: os quadrados sao pintura; a lista por cima so marca o escolhido e recebe o clique
    s += item("label", "area 347 402 650 253", "mosaic UVAGRAD")
    n = "(rowNumber - 1) * 25 + {}"
    s += item("list", *(f"column {{ width 4 label {{ area 0 0 26 23 bam UVAMARC sequence 0 frame lua \"uvEsc[uvPartes[uvParte][1]] == {n.format(c)} and 1 or 0\" }} }}" for c in range(1, 26)),
              "area 347 402 650 253", "rowheight 23", "hidehighlight", 'table "makeTable(11)"', "var uvLinhaCor",
              f'action "uvAparPinta({n.replace("rowNumber", "uvLinhaCor").format("math.min(math.max(cellNumber or 1, 1), 25)")})"')
    fecha = "Infinity_PopMenu('CHARACTER_COLOR')"
    aceita = f"if uvModo and not uvModoPode() then return end\nlocal sai = uvAparPronto()\nif (e:GetActiveEngine() == createCharScreen) then\n\tcreateCharScreen:OnDoneButtonClick()\nend\n{fecha}\nif sai then sai() end"
    volta = f"local sai = uvAparVolta()\n{fecha}\nif sai then sai() end"
    s += tecla("return", aceita) + tecla("escape", volta)
    s += botao("lua \"uvModo and uvModoCancela() or getUiString('CANCEL_BUTTON')\"", 342, 550, volta)
    s += botao("lua \"uvModo and 'Pintar agora' or getUiString('DONE_BUTTON')\"", 478, 550, aceita, 'clickable lua "not uvModo or uvModoPode()"', ciclo=1)
    rupert = 'enabled "uvModo ~= nil and uvModo.rupert ~= nil"'
    s += botao("lua \"'Outra pessoa'\"", 32, 550, "uvRupOutra()", rupert, 'clickable lua "Infinity_GetNumCharacters() > 1"')
    s += botao("lua \"'Levar a tinta'\"", 647, 550, "uvRupLeva()", rupert, 'clickable lua "uvModoPode()"', ciclo=1)
    return menu("CHARACTER_COLOR", s, "align center center", "ignoreesc", "modal", "onOpen", lua("Infinity_UpdateLuaStats()\nuvAparAbre()"))


# as quatro abas do IWD2 sobre as listas que a LeUI (e os mods) ja montam: nada do que ela mostra se perde
ABAS = '''`
ui2Aba = 1
function ui2Ficha()
	local r = {}
	local function onde(t, nome)
		for i, l in ipairs(t) do
			if l[2] == getUiString(nome) then return i end
		end
		return #t + 1
	end
	if ui2Aba == 1 or ui2Aba == 3 then
		local p = onde(recordInfos, "PROFICIENCIES_LABEL")
		if ui2Aba == 1 then
			table.insert(r, {4, characterDescString(characters[currentID])})
			table.insert(r, {4, ""})
		end
		for i, l in ipairs(recordInfos) do
			if (i < p) == (ui2Aba == 1) then
				if l[1] == 2 then table.insert(r, {3, l[2]}) else table.insert(r, {4, l[2]}) end
			end
		end
		for _, d in ipairs(ui2Aba == 3 and uvTalDela and {{"Talentos", uvTalDela()}, {"Perícias", uvPerDela()}} or {}) do
			if #d[2] > 0 then
				table.insert(r, {4, ""})
				table.insert(r, {1, d[1]})
				for _, l in ipairs(d[2]) do table.insert(r, {4, l}) end
			end
		end
	elseif ui2Aba == 2 then
		local p = onde(recordStats, "COMBAT_STATS_LABEL")
		for i, l in ipairs(recordStats) do
			if i >= p then table.insert(r, l) end
		end
	else
		table.insert(r, {1, getUiString("KIT_DESC_LABEL")})
		table.insert(r, {4, characters[currentID].kitDesc})
	end
	return r
end
function ui2Tabela()
	ui2Linhas = ui2Ficha()
	return ui2Linhas
end
`
'''


def ficha():
    import iwd2_talentos  # ela usa as pecas daqui
    s = item("label", "area 0 0 1024 554", "mosaic UI2FICHA")
    s += rotulo('lua "characters[currentID].class"', 22, 23, 206, 28, "text point 11") + rotulo('lua "characters[currentID].name"', 258, 23, 115, 28, "text point 11")
    s += item("label", area(21, 80, 208, 328), 'bitmap lua "characters[currentID].portrait"')
    for i, y in enumerate((78, 116, 155, 193, 233, 271)):
        # {atributo, texto}: a lista attributeItems e a mesma da LeUI
        s += rotulo(f'lua "string.upper(string.sub(Infinity_FetchString(attributeItems[{i + 1}][2]), 1, 3))"', 253, y, 45, 30, "text point 11")
        s += item("button", area(253, y, 125, 30), f'tooltip lua "Infinity_FetchString(attributeItems[{i + 1}][2])"')
        s += rotulo(f'lua "displayAttr({i + 1})"', 304, y, 73, 30, 'enabled "characterViewable"')
    abas = ("Infinity_FetchString(13707)", "getUiString('COMBAT_STATS_LABEL')", "getUiString('PROFICIENCIES_LABEL')", "getUiString('KIT_DESC_LABEL')")
    for i, d in enumerate(abas):
        s += item("button", area(430 + 82 * i, 22, 75, 30), "bam UI2ABA", f"sequence {i}", f'frame lua "ui2Aba == {i + 1} and 2 or 0"',
                  f'tooltip lua "{d}"', f'action "ui2Aba = {i + 1}"')
    v = "ui2Linhas[rowNumber]"
    s += item("list", "column { width 100",
              f"\tlabel {{ area 0 0 430 28 enabled \"{v}[1] == 1\" text lua \"{v}[2]\" text style 'normal' text color 'D' text align left center }}",
              f"\tlabel {{ area 0 0 270 23 enabled \"{v}[1] == 2\" text lua \"{v}[2]\" text style 'normal' text align left center }}",
              f"\tlabel {{ area 280 0 150 23 enabled \"{v}[1] == 2\" text lua \"{v}[3]\" text style 'normal' text align left center }}",
              f"\tlabel {{ area 0 2 22 -1 enabled \"{v}[1] == 3\" bam lua \"{v}[2].bam\" sequence lua \"{v}[2].current\" }}",
              f"\tlabel {{ area 26 0 404 -1 enabled \"{v}[1] == 3\" text lua \"getStatusString({v}[2].strRef)\" text style 'normal' text align left center }}",
              f"\tlabel {{ area 0 0 430 -1 enabled \"{v}[1] == 4\" text lua \"{v}[2]\" text style 'normal' text align left center }}", "}",
              'enabled "characterViewable"', area(408, 66, 372, 262), "rowheight dynamic", "hidehighlight", 'table "ui2Tabela()"', "scrollbar 'UI2ROLA'")
    s += iwd2_talentos.BOTAO + rotulo('lua "characters[currentID].AC.current"', 455, 381, 48, 30)
    s += item("button", area(403, 362, 106, 56), "tooltip lua \"getUiString('ARMOR_CLASS_LABEL')\"")
    s += rotulo("lua \"characters[currentID].HP.current .. '\\n' .. characters[currentID].HP.max\"", 585, 376, 54, 40)
    s += item("button", area(535, 362, 106, 56), "tooltip lua \"getUiString('HIT_POINTS_LABEL')\"")
    jogo = "CurrentlyInGame() and characterScreen:"
    s += botao("'INFORMATION_BUTTON'", 256, 307, "Infinity_PushMenu('CHARACTER_INFORMATION')", 'clickable lua "characterViewable"')
    s += botao("'REFORM_PARTY_BUTTON'", 256, 334, "characterScreen:OnReformPartyButtonClick()", f'clickable lua "{jogo}IsReformPartyButtonClickable()"', ciclo=1)
    s += botao("'CUSTOMIZE_BUTTON'", 256, 361, "characterScreen:OnCustomizeButtonClick()", f'clickable lua "{jogo}IsMultiPlayerModifyable()"', ciclo=2)
    s += botao("'EXPORT_BUTTON'", 256, 388, "characterScreen:OnExportButtonClick()", f'clickable lua "{jogo}IsExportButtonClickable()"')
    # as travas uv* sao as do univo_eet (pericias e classe dupla): sem elas a nossa tela de pericias nao abre
    s += botao("'LEVEL_UP_BUTTON'", 655, 365, "uvKitGuarda() uvPericias()", 'enabled "CurrentlyInGame()"',
               f'clickable lua "uvPericiasAbre() and uvKitVolta() and {jogo}IsLevelUpButtonClickable()"')
    s += botao("'DONE_BUTTON'", 655, 365, "Infinity_PopMenu()", "on escape", 'enabled "not CurrentlyInGame()"')
    s += botao("'DUAL_CLASS_BUTTON'", 655, 392, "uvGuarda() uvDuplaGuarda() characterScreen:OnDualClassButtonClick()",
               f'clickable lua "uvDuplaVolta() and {jogo}IsDualClassButtonClickable()"', ciclo=1)
    abre = "if(CurrentlyInGame()) then\n\tpushSidebars()\nend\ncharacterViewable = characterScreen:IsCharacterViewable()\nupdateAttrTable()"
    return ABAS + menu("CHARACTER", s, 'modal lua "not CurrentlyInGame()"', *TELA,
                       "onopen", lua(abre), "onclose", lua("popSidebars()"))


def informacao():
    em, s = janela("UI2INFO", 144, 3, 509, 485)
    est = "characters[currentID].Stats."
    s += rotulo('lua "Infinity_FetchString(13707)"', 24, 23, 465, 28, em=em)
    s += rotulo('lua "characters[currentID].name"', 43, 63, 206, 20, "text point 11", em=em)
    s += rotulo('lua "characters[currentID].class"', 261, 63, 208, 20, "text point 11", em=em)
    for i, n in enumerate(("bestenemy", "timespent", "favspell", "favweapon")):
        s += rotulo(f'lua "Infinity_FetchString({est}{n}.strRef)"', 41, 97 + 38 * i, 208, 28, "text point 10", em=em)
        s += rotulo(f'lua "{est}{n}.current"', 263, 97 + 38 * i, 203, 28, "text point 10", em=em, estilo="normal")
    s += rotulo('"CHAPTER_LABEL"', 39, 254, 67, 18, "text point 10", em=em) + rotulo('"GAME_LABEL"', 404, 254, 67, 18, "text point 10", em=em)
    for i, (a, b, sinal) in enumerate((("partychapxp", "partygamexp", " .. '%'"), ("partychapkills", "partygamekills", " .. '%'"),
                                       ("chapxpvalue", "gamexpvalue", ""), ("chapkills", "gamekills", ""))):
        y = 287 + 38 * i
        s += rotulo(f'lua "{est}{a}.current{sinal}"', 39, y, 67, 28, "text point 10", em=em, estilo="normal")
        s += rotulo(f'lua "Infinity_FetchString({est}{a}.strRef)"', 116, y, 278, 28, "text point 10", em=em)
        s += rotulo(f'lua "{est}{b}.current{sinal}"', 404, y, 67, 28, "text point 10", em=em, estilo="normal")
    s += tecla("escape", "Infinity_PopMenu()")
    s += botao('"BIOGRAPHY_BUTTON"', 39, 438, "Infinity_PushMenu('CHARACTER_BIO')", em=em, arte="UI2MED", ciclo=1)
    s += botao('"DONE_BUTTON"', 315, 438, "Infinity_PopMenu()", em=em, arte="UI2MED", ciclo=2)
    return menu("CHARACTER_INFORMATION", s, "align center top", "modal", "ignoreesc")


# o livro do IWD2: magias iguais juntas, com a conta no circulo. As acoes e as contas (bottomSpells) seguem as da LeUI, que o motor atualiza
MAGIAS = """`
ui2Mem, ui2Con, ui2Quadro, ui2Luz = {}, {}, 0, {}
function ui2Monta(tipo)
	ui2Quadro = ui2Quadro + 1
	local n = currentSpellLevel or 1
	ui2Con = (characters[id][tipo .. 'Spells'] or {})[n] or {}
	ui2Mem = {}
	for _, v in ipairs(ui2Con) do
		if (v.memorizedCount or 0) > 0 then table.insert(ui2Mem, v) end
	end
	return false
end
function ui2Conta(n)
	local v = ui2Mem[n]
	if v.castableCount < v.memorizedCount then return v.castableCount .. '/' .. v.memorizedCount end
	return tostring(v.memorizedCount)
end
function ui2Vagas(tipo)
	local d = (characters[id][tipo .. 'Details'] or {})[currentSpellLevel or 1]
	if d == nil then return '' end
	if characters[id].hasSorcererBook and tipo == 'mage' or characters[id].hasShamanBook and tipo == 'priest' then
		return d.slotsRemaining .. '/' .. d.maxMemorized
	end
	return #bottomSpells .. '/' .. d.maxMemorized
end
function ui2VagasNome(tipo)
	if characters[id].hasSorcererBook and tipo == 'mage' or characters[id].hasShamanBook and tipo == 'priest' then
		return getUiString('SPELLS_CAN_CAST_LABEL')
	end
	return getUiString('MEMORIZED_LABEL')
end
function ui2Linhas8()
	local r = {}
	for i = 1, math.max(8, #ui2Con) do r[i] = i end
	return r
end
function ui2Acende(resref)
	ui2Luz = {resref, ui2Quadro}
end
function ui2Aceso(n)
	return ui2Mem[n] ~= nil and ui2Mem[n].resref == ui2Luz[1] and ui2Quadro - ui2Luz[2] < 24
end
function ui2Tira(n, tira)
	local v = ui2Mem[n]
	if v == nil then return end
	for i, b in ipairs(bottomSpells) do
		if b.resref == v.resref then
			if v.memorizedCount > v.castableCount or Infinity_GetOption(41, 9) == 0 then
				tira(i)
			else
				popup2Button(11824, 'DELETE_BUTTON', function() tira(i) end)
			end
			return
		end
	end
end
unmemorizingMageSpell = ui2Acende
function ui2MontaSequencia()
	ui2Con = bookSpells or {}
	return false
end
`
"""


def livro(nome, tipo, abre, fecha, *cabeca):
    """GUISPL08: MAGE e PRIEST sao a mesma tela, com as abas de classe em cima."""
    grande = tipo.capitalize()
    s = tecla("escape", "e:SelectEngine(worldScreen)").replace("{\n", '{\n\t\tenabled "CurrentlyInGame()"\n', 1)
    s += item("label", f"enabled \"ui2Monta('{tipo}')\"", "area 0 0 1 1") + item("label", "area 0 0 1024 554", "mosaic UI2LIVRO")
    s += rotulo('lua "characters[id].name"', 22, 23, 206, 28)
    s += item("label", area(21, 80, 208, 328), 'bitmap lua "characters[id].portrait"')
    for i, (t, motor) in enumerate((("mage", 5), ("priest", 6))):
        s += item("button", area(273 + 108 * i, 19, 102, 24), "bam UI2ABCLA", f"sequence {i}", f"text lua \"'{('Mago', 'Sacerdote')[i]}'\"", 'text style "button"',
                  "text point 9", "frame 2" if t == tipo else "", "action", lua("" if t == tipo else painel(motor)))
    if tipo == "mage":
        s += item("button", area(489, 19, 102, 24), 'enabled "#characters[id].contingencySpells > 0 or #characters[id].sequencerSpells > 0"', "bam UI2ABCLA",
                  "sequence 2", 'text "CONTINGENCY_BUTTON"', 'text style "button"', "text point 8", "action \"Infinity_PushMenu('MAGE_CONTINGENCY')\"")
    s += rotulo('lua "Infinity_FetchString(11944)"', 253, 50, 228, 19, "text point 10") + rotulo('lua "Infinity_FetchString(11945)"', 492, 50, 228, 19, "text point 10")
    s += rotulo(f"lua \"ui2VagasNome('{tipo}')\"", 253, 391, 187, 19, "text point 9") + rotulo(f"lua \"ui2Vagas('{tipo}')\"", 449, 390, 32, 20, "text point 9", estilo="normal")
    s += rotulo('lua "currentSpellLevel"', 742, 20, 39, 38)
    s += item("button", area(742, 20, 39, 38), "tooltip lua \"getUiString('LEVEL_LABEL')\"")
    for n in range(1, 10 if tipo == "mage" else 8):
        s += item("button", area(740, 62 + 39 * (n - 1), 42, 38), "bam UI2NIVEL", f"sequence {n - 1}", f'frame lua "getSpellHighlight({n})"',
                  f'enabled "max{grande}Page > {n - 1}"', f'action "set{grande}BookLevel({n})"')
    for n in range(1, 25):
        x, y = 254 + 79 * ((n - 1) % 3), 78 + 39 * ((n - 1) // 3)
        tem, caixa = f'enabled "ui2Mem[{n}] ~= nil"', area(x + 37, y, 32, 32)
        s += rotulo(f'lua "ui2Conta({n})"', x, y, 29, 32, tem, "text point 9", estilo="normal")
        s += item("label", caixa, tem, f'bam lua "ui2Mem[{n}].icon"', f'opacity lua "ui2Mem[{n}].castableCount == 0 and 100 or 255"', "align center center")
        s += item("label", caixa, f'enabled "ui2Aceso({n})"', "bam FLASHBR", 'usealpha lua "true"', 'frame lua "math.floor((ui2Quadro - ui2Luz[2]) / 3)"',
                  "align center center")
        s += item("button", caixa, tem, f'tooltip lua "Infinity_FetchString(ui2Mem[{n}].name)"', f'action "ui2Tira({n}, remove{grande}Spell)"',
                  f'actionAlt "showSpellDetails(ui2Mem[{n}])"')
    ha = 'enabled "ui2Con[rowNumber] ~= nil"'
    guarda = (f"local v = ui2Con[currentBookSpell]\nif v and #bottomSpells < #bottomSpellsPlaceHolder then\n\tInfinity_PlaySound('GAM_24')\n"
              f"\t{tipo}Screen:MemorizeSpell(v.level, v.index)\n\tui2Acende(v.resref)\nend")
    s += item("list", "column { width 100", "\tlabel { area 0 0 272 53 bam UI2LINHA }",
              f"\tlabel {{ area 3 4 42 42 {ha} bam lua \"ui2Con[rowNumber].icon\" align center center }}",
              f"\tlabel {{ area 52 2 212 47 {ha} text lua \"Infinity_FetchString(ui2Con[rowNumber].name)\" text style 'normal' text align left center }}", "}",
              area(491, 77, 230, 332), "rowheight 53", "hidehighlight", 'table "ui2Linhas8()"', "var currentBookSpell", "scrollbar 'UI2ROLA'", 'sound ""',
              "action", lua(guarda), "actionAlt", lua("if ui2Con[currentBookSpell] then\n\tshowSpellDetails(ui2Con[currentBookSpell])\nend"))
    return menu(nome, s, *TELA[:1], *cabeca, f'greyscale lua "{tipo}BookEnabled == false"', "onOpen", lua(abre), *(("onClose", lua(fecha)) if fecha else ()))


def mago():
    return MAGIAS + livro("MAGE", "mage", "setMageBookLevel(1, true)\nif bookMode == 1 then\n\tInfinity_PopMenu()\n\tInfinity_PushMenu('MAGE_CHOOSE_CONTINGENCY')\nend", "")


def sacerdote():
    # aqui, e nao com as outras: o bloco de Lua antes do PRIEST define esta funcao de novo
    return "`\nunmemorizingPriestSpell = ui2Acende\n`\n" + livro("PRIEST", "priest", "pushSidebars()\nsetPriestBookLevel(1, true)", "popSidebars()")


def magia():
    """GUISPL/3: a descricao, com as setas para a magia anterior e a seguinte que a LeUI tem."""
    em, s = janela("UI2MAGIA", 187, 18, 429, 446)
    s += rotulo("16189", 22, 22, 343, 20, "text point 11", em=em) + rotulo('lua "Infinity_FetchString(currentSpell.name)"', 60, 52, 267, 20, "text point 11", em=em)
    s += item("label", area(375, 22, 32, 32, *em), 'bam lua "currentSpell.icon"', "align center center")
    for i, (x, d) in enumerate(((26, -1), (344, 1))):
        s += item("button", area(x, 49, 17, 26, *em), "bam UI2SETA", f"sequence {i}", 'enabled "inSpellBook()"', f'action "incrSpellDescription({d})"')
    s += item("list", "column { width 100 label { area 0 0 462 -1 text lua \"Infinity_FetchString(currentSpell.description)\" text style 'normal' } }",
              area(23, 83, 387, 312, *em), "rowheight dynamic", "hidehighlight", 'table "makeTable(1)"', "scrollbar 'UI2ROLA'")
    s += item("label", 'name "spellDescriptionSplit"', 'enabled "false"', "area 0 0 480 -1", "text lua \"''\"", "text style normal")  # as setas da LeUI medem nele
    s += tecla("escape", "Infinity_PopMenu('SPELL_DESCRIPTION')")
    s += botao('"DONE_BUTTON"', 135, 402, "Infinity_PopMenu('SPELL_DESCRIPTION')", em=em, arte="UI2MED")
    s += botao('"REMOVE_BUTTON"', 294, 401, "popup2Button(engine_mode == 0 and 24485 or 63745, 'REMOVE_BUTTON', function() "
               "mageScreen:EraseKnownSpell(currentSpell.resref); Infinity_PopMenu('SPELL_DESCRIPTION') end)", 'enabled "isWizSpellMode() and showEraseButton"', em=em, ciclo=1)
    pausa = "if(e:GetActiveEngine() == worldScreen) then\n"
    return menu("SPELL_DESCRIPTION", s, "align center top", "modal", "onOpen",
                lua(f"Infinity_PlaySound('GAM_03')\n{pausa}\tworldScreenWasPaused = worldScreen:CheckIfPaused()\n\tif worldScreenWasPaused == false then\n"
                    "\t\tworldScreen:TogglePauseGame(true)\n\tend\nend\nshowEraseButton = not characters[id].hasSorcererBook"),
                "onClose", lua(f"{pausa}\tif worldScreenWasPaused == false then\n\t\tworldScreen:TogglePauseGame(true)\n\tend\n\tworldScreenWasPaused = false\nend\n"
                               "Infinity_PlaySound('GAM_04')"))


def niveis():
    return "".join(item("button", area(740, 62 + 39 * (n - 1), 42, 38), "bam UI2NIVEL", f"sequence {n - 1}", f'frame lua "getSpellHighlight({n})"',
                        f'enabled "maxMagePage > {n - 1}"', f'action "setMageBookLevel({n})"') for n in range(1, 10))


def sequencia():
    """Montar contingencia ou sequenciador, que o IWD2 nao tem: a tela do livro dele, com a grade trocada por condicoes, alvos e as magias escolhidas."""
    s = item("label", 'enabled "ui2MontaSequencia()"', "area 0 0 1 1") + item("label", "area 0 0 1024 554", "mosaic UI2SEQ")
    s += rotulo('lua "mageBookTitle()"', 22, 23, 206, 28, "text point 10")
    s += item("list", "column { width 100 label { area 0 0 236 -1 text lua \"Infinity_FetchString(contingencyDescription)\" text style 'normal' } }",
              area(24, 83, 206, 322), "rowheight dynamic", "hidehighlight", 'table "makeTable(1)"', "scrollbar 'UI2ROLA'")
    ve = 'enabled "showContingency == true"'
    for y, alto, nome, titulo in ((50, 144, "Condition", "CONDITION_NORMAL"), (226, 72, "Target", "TARGET_NORMAL")):
        var, tab = f"currentContingency{nome}", f"contingency{nome}s"
        s += rotulo(f'"{titulo}"', 253, y, 228, 19, ve, "text point 10")
        linhas = "".join(f"\tlabel {{ enabled \"{cond}\" area 0 0 270 -1 text lua \"Infinity_FetchString({tab}[rowNumber].strref)\" text style 'normal' text color {cor} "
                         "text align left center }\n" for cond, cor in (
                             (f"rowNumber ~= {var} and rowNumber ~= {var}_hover", "D"), (f"rowNumber == {var} and rowNumber ~= {var}_hover", "S"),
                             (f"rowNumber == {var}_hover", "H")))
        s += item("list", "column { width 100\n" + linhas + "}", ve, area(255, y + 29, 226, alto), "rowheight dynamic", "hidehighlight", f'table "{tab}"',
                  f"var {var}", "scrollbar 'UI2ROLA'", f'action "if {tab}[{var}] then contingencyDescription = {tab}[{var}].desc end"', f'actionEnter "{var}_hover = mouseoverRow"',
                  f'actionExit "{var}_hover = 0"')
    for n in (1, 2, 3):
        caixa, tem = area(270 + 78 * (n - 1), 337, 36, 36), f'enabled "#bottomSpellsPlaceHolder >= {n}"'
        ha = f'enabled "bottomSpells[{n}] ~= nil"'
        s += item("label", caixa, tem, "bam UI2SLOT") + item("label", caixa, ha, f'bam lua "bottomSpells[{n}].icon"', "align center center")
        s += item("button", caixa, ha, f'tooltip lua "Infinity_FetchString(bottomSpells[{n}].name)"', "action",
                  lua(f"Infinity_PlaySound('GAM_44')\nmageScreen:UnSequenceSpell(bottomSpells[{n}].resref, bottomSpells[{n}].masterResref)\n"
                      f"table.remove(sequencerSpells, {n})\nbottomSpells = sequencerSpells"))
    s += rotulo('"SPELLS_LABEL"', 253, 391, 187, 19, "text point 9")
    s += rotulo("lua \"#bottomSpells .. '/' .. #bottomSpellsPlaceHolder\"", 449, 390, 32, 20, "text point 9", estilo="normal")
    s += rotulo('lua "Infinity_FetchString(11945)"', 492, 50, 228, 19, "text point 10") + rotulo('lua "currentSpellLevel"', 742, 20, 39, 38) + niveis()
    ha = 'enabled "ui2Con[rowNumber] ~= nil"'
    s += item("list", "column { width 100", "\tlabel { area 0 0 272 53 bam UI2LINHA }",
              f"\tlabel {{ area 3 4 42 42 {ha} bam lua \"ui2Con[rowNumber].icon\" align center center }}",
              f"\tlabel {{ area 52 2 212 47 {ha} text lua \"Infinity_FetchString(ui2Con[rowNumber].name) .. ' (' .. ui2Con[rowNumber].castableCount .. ')'\" "
              "text style 'normal' text align left center }", "}",
              area(491, 77, 230, 332), "rowheight 53", "hidehighlight", 'table "ui2Linhas8()"', "var currentBookSpell", "scrollbar 'UI2ROLA'", 'sound ""', "action",
              lua("local v = bookSpells[currentBookSpell]\nif v then\n\tif #bottomSpells < #bottomSpellsPlaceHolder then\n\t\tInfinity_PlaySound('GAM_24')\n"
                  "\t\tmageScreen:SequenceSpell(v.resref, v.masterResref)\n\tend\n\tcontingencyDescription = v.description\nend"),
              "actionAlt", lua("if bookSpells[currentBookSpell] then\n\tcontingencyDescription = bookSpells[currentBookSpell].description\nend"))
    faz, larga = ("Infinity_PopMenu()\nmageScreen:%sSequencingSpells()\ne:SelectEngine(worldScreen)" % x for x in ("Done", "Cancel"))
    s += item("button", "on return", 'clickable lua "contingencyComplete()"', "action", lua(faz)) + tecla("escape", larga)
    s += botao('"CANCEL_BUTTON"', 254, 18, larga) + botao('"DONE_BUTTON"', 602, 18, faz, 'clickable lua "contingencyComplete()"', ciclo=1)
    return menu("MAGE_CHOOSE_CONTINGENCY", s, "align center top", "ignoreesc", "modal",
                'onOpen "currentContingencyCondition = 0 currentContingencyTarget = 0"')


def preparadas():
    """As contingencias ja prontas; a setima coluna (X) desfaz, por isso as sete colunas ficam."""
    em, s = janela("UI2ITEM", 144, 15, 513, 481)
    v = "preparedSpells[rowNumber]"
    s += rotulo('"CONTINGENCY_TITLE"', 36, 37, 357, 30, em=em)
    for t, x, w in (("CONDITION_LABEL", 151, 125), ("TARGET_LABEL", 276, 78), ("SPELL_LABEL", 354, 110)):
        s += rotulo(f'"{t}"', x, 114, w, 20, "text point 10", em=em)
    cols = "".join(f"column {{ width {w} label {{ area 2 0 {e(468 * w / 100) - 8} -1 text lua \"{t}\" text style 'normal' text align left center }} }}\n" for w, t in (
        (27, f"getUiString(mageBookStrings[{v}.resref].title)"), (27, f"Infinity_FetchString({v}.condition)"), (16, f"Infinity_FetchString({v}.target)")))
    cols += "".join(f'column {{ width 8 label {{ enabled "{v}.spells[{i}] ~= nil" area 0 0 -1 -1 bam lua "{v}.spells[{i}].icon" align center center }} }}\n' for i in (1, 2, 3))
    cols += f"column {{ width 5 label {{ area 0 0 -1 -1 text lua \"'X'\" text style 'label' align center center enabled \"{v}.dispellable\" }} }}"
    s += item("list", cols, area(23, 138, 468, 280, *em), "rowheight 60", "hidehighlight", 'table "preparedSpells"', 'var "currentContingencySpell"', "scrollbar 'UI2ROLA'",
              "action", lua("if cellNumber == 7 and preparedSpells[currentContingencySpell] and preparedSpells[currentContingencySpell].dispellable then\n\tif Infinity_GetOption(41, 9) == 1 then\n"
                            "\t\tpopup2Button(engine_mode == 0 and 24398 or 32665, 'YES_BUTTON', function() mageScreen:OnDispellButtonClick(currentContingencySpell) end, "
                            "'NO_BUTTON')\n\telse\n\t\tmageScreen:OnDispellButtonClick(currentContingencySpell)\n\tend\nend"))
    s += botao('"DONE_BUTTON"', 338, 432, "Infinity_PopMenu('MAGE_CONTINGENCY')", em=em, arte="UI2MED", ciclo=2)
    return menu("MAGE_CONTINGENCY", s, "align center top", "modal", 'onOpen "refreshMageContingency()"')


def fila(jeito, n, x, y, lado=36, *extra):
    """Um lugar de recipiente, da mochila do grupo ou do chao, com as propriedades que a LeUI le."""
    return item("button", area(x, y, lado, lado), "bam UI2SLOT", *(f'{q} lua "get{jeito}ItemProperty({n},\'{v}\')"' for q, v in (
        ("tooltip", "name"), ("tint", "tint"), ("icon", "icon"), ("count", "count"), ("usages", "usages"))), *extra)


def recipiente():
    """GUIW08/8 por cima das mensagens. O motor rola de 3 em 3 (recipiente) e de 2 em 2 (mochila); a barra do IWD2 mostra os mesmos passos."""
    s = item("label", area(0, 0, 800, 124), "mosaic UI2CAIXA") + item("label", area(62, 28, 75, 68), 'bam lua "loot.containerIcon"', "align center center")
    for tab, var, x in ((20, "lootScroll", 150), (7, "groupScroll", 509)):
        w = 238 if x == 150 else 106
        s += item("list", f"column {{ width 100 label {{ area 0 0 {e(w) - 24} 106 }} }}", area(x, 20, w, 84), "hidehighlight", "rowheight 106",
                  f'table "makeTable({tab})"', "scrollbar 'UI2ROLA'", f'scrollbar func "{var}"')
    for i in range(10):
        s += fila("Container", i, (150, 195, 239, 283, 327)[i % 5], 22 + 43 * (i // 5), 36, f'action "worldScreen:OnContainerButtonClick({i})"',
                  f'actionAlt "showContainerItemDescription({i})"', 'actionScroll "scrollContainerItems()"')
    s += item("label", area(430, 28, 58, 66), "encumbrance")
    for i in range(4):
        s += fila("Group", i, 509 + 44 * (i % 2), 22 + 43 * (i // 2), 36, f'action "worldScreen:OnContainerButtonClick({10 + i})"',
                  f'actionAlt "showGroupItemDescription({i})"', 'actionScroll "scrollGroupItems()"')
    s += item("button", area(684, 28, 23, 24), "bam UI2OPC", "sequence 0", 'action "worldScreen:TakeAllFromContainer()"')
    s += item("label", area(661, 78, 70, 20), 'text lua "game:GetPartyGold()"', 'text style "gold"')
    return menu("WORLD_CONTAINER", s, *BAIXO, 'onOpen "lootPage = 0 itemPage = 0"')


def saque():
    s = ""
    for x, d, c in ((0, -1, 0), (576, 1, 1)):
        s += item("button", f"area {x} 6 34 40", "bam UI2VIRA", "scaleToClip", f"sequence {c}", f'enabled "worldScreen:GroundScrollEnabled({d})"', f'action "worldScreen:OnGroundScroll({d})"')
    for i in range(10):
        s += item("button", f"area {36 + 54 * i} 0 52 52", "bam STONSLOT", f'enabled "getSlotContainerId({i})"', *(
            f'{q} lua "getGroundItemProperty({i},\'{v}\')"' for q, v in (("tooltip", "name"), ("tint", "tint"), ("icon", "icon"), ("count", "count"), ("usages", "usages"))),
            f'action "groundItemClick({i})"', f'actionAlt "showGroundItemDescription({i})"',
            f'actionEnter "mouseOverQuicklootContainer = getSlotContainerId({i},\'containerId\')"', 'actionExit "mouseOverQuicklootContainer = nil"')
    return menu("WORLD_QUICKLOOT", s, 'enabled "showJournal == 0"', "align center bottom", "offset 0 -218", "ignoreEsc", 'onOpen "setQuickLootOffset()"')


def morte():
    s = item("label", area(0, 0, 800, 139), "mosaic UI2MORTE") + rotulo('lua "worldDeathText()"', 266, 24, 270, 64)
    s += botao('"LOAD_BUTTON"', 238, 95, "Infinity_PopMenu('WORLD_DEATH')\nworldScreen:OnDeathLoad()", 'clickable lua "worldDeathLoadClickable()"', arte="UI2MED", ciclo=2)
    s += botao('lua "worldDeathQuitText()"', 405, 95, "Infinity_PopMenu('WORLD_DEATH')\nworldScreen:OnDeathQuit()", 'clickable lua "worldDeathQuitClickable()"',
               arte="UI2MED", ciclo=1)
    return menu("WORLD_DEATH", s, *BAIXO, "modal", "onopen", lua("Infinity_PopMenu('WORLD_MESSAGES')"))  # por cima, o texto delas cobria o aviso


# as contas da lista sao as da LeUI (makeDialogTable): so mudam lugar, tamanho e moldura
def dialogo():
    s = item("label", 'name "worldDialogBackground"', area(0, 0, 800, 284), "mosaic UI2FALA")
    s += item("label", 'name "worldDialogPortraitArea"', area(22, 24, 70, 110), 'bitmap lua "getDialogPortrait()"')
    s += item("handle", 'name "dialogHandleY"', "area 0 0 1 1")
    s += rotulo('lua "game:GetPartyGold()"', 711, 35, 70, 20, estilo="gold")
    caixa = area(111, 11, 578, 222)
    s += item("text", 'name "worldPlayerDialogFake"', 'enabled "step == 1"', caixa, 'text lua "getDialogText(2)"', 'text style "normal"')
    resp = "rowNumber >= B3DialogResponsesStart and rowNumber <= B3DialogResponsesEnd"
    solto = "area 0 0 -1 -1 text style 'normal'"
    s += item("list", "column { width 100",
              f"\ttext {{ enabled \"rowNumber < B3DialogTextI\" opacity lua \"step == 1 and 0 or 255\" {solto} text lua \"B3DialogTable[rowNumber]\" }}",
              f"\ttext {{ enabled \"rowNumber == B3DialogTextI\" pad 0 0 0 12 {solto} text lua \"B3DialogTable[rowNumber]\" }}",
              f"\tlabel {{ enabled \"{resp} and dialogEntryGreyed()\" area 0 0 -1 -1 rectangle 1 rectangle opacity 100 }}",
              f"\ttext {{ enabled \"{resp}\" {solto} text lua \"getDialogEntryText(rowNumber - B3DialogResponsesStart + 1)\" }}",
              f"\ttext {{ enabled \"rowNumber > B3DialogResponsesEnd\" {solto} text lua \"B3DialogTable[rowNumber]\" }}", "}",
              'name "worldPlayerDialogChoicesList"', caixa, "rowheight dynamic", "hideHighlight", 'table "makeDialogTable()"', 'var "worldPlayerDialogSelection"',
              "scrollbar 'UI2ROLA'", 'scrollbar func "dialogScroll"', "actionEnter",
              lua("if(gameOptions.m_bConfirmDialog == true) then return end\nworldPlayerDialogSelection = (mouseoverRow or 0) - B3DialogResponsesStart + 1"), "actionExit",
              lua("if(gameOptions.m_bConfirmDialog == true) then return end\nworldPlayerDialogSelection = 0"), "action",
              lua("worldPlayerDialogSelection = (mouseoverRow or 0) - B3DialogResponsesStart + 1\n"
                  "if((gameOptions.m_bConfirmDialog == true) or (worldPlayerDialogSelection <= 0) or (worldPlayerDialogSelection > #worldPlayerDialogChoices)) then return end\n"
                  "worldScreen:OnDialogReplyClick(worldPlayerDialogChoices[worldPlayerDialogSelection].marker)\nworldPlayerDialogSelection = 0"))
    lados = "if(isTouchActionbar() and not dialogViewMode) then\n"
    abre = ("step = 1\nInfinity_PopMenu('ITEM_DESCRIPTION')\nInfinity_PopMenu('POPUP_DETAILS')\nInfinity_PushMenu('WORLD_DIALOG_CONFIRM')\n" + lados +
            "\tInfinity_PushMenu('WORLD_DIALOG_LEFT')\n\tInfinity_PushMenu('WORLD_DIALOG_RIGHT')\nend\ngreySidebars()")
    fecha = "\n".join(f"Infinity_PopMenu('WORLD_DIALOG_{n}')" for n in ("CONFIRM", "LEFT", "RIGHT")) + "\nungreySidebars()"
    return menu("WORLD_DIALOG", s, *BAIXO, "onOpen", lua(abre), "onClose", lua(fecha))


def continuar():
    s = item("button", "area 0 0 324 41", "bam UI2GRA", 'text lua "dialogButtonText"', 'enabled "getDialogButtonEnabled()"', 'clickable lua "getDialogButtonClickable()"',
             'text style "button"', "action",
             lua("if(gameOptions.m_bConfirmDialog == true and #worldPlayerDialogChoices > 0) then\n"
                 "\tworldScreen:OnDialogReplyClick(worldPlayerDialogChoices[worldPlayerDialogSelection].marker)\n\tworldPlayerDialogSelection = 0\n"
                 "else\n\tworldScreen:StepDialog()\nend"))
    return menu("WORLD_DIALOG_CONFIRM", s, *BAIXO, "offset 0 -2")


def pagina(titulo):
    return item("label", "area 0 0 1024 554", "mosaic UI2DIARI") + rotulo(titulo, 234, 24, 205, 28)


FOLHA = area(66, 68, 674, 300)  # texto e barra de rolagem do diario


def fecho(n, texto, acao, *extra):
    return botao(texto, 49 + 117 * n, 378, acao, *extra)


def diario():
    """GUIJRNL: o IWD2 so tem as paginas; as abas, o Guia e o "acrescentar" da LeUI vao na faixa trancada de baixo."""
    s = item("label", "area 0 0 1 1", 'mosaic lua "pauseJournal()"') + pagina('lua "chapterText()"')
    for i, d in enumerate((-1, 1)):
        s += item("button", area(460 + 65 * i, 18, 47, 39), "bam UI2VIRA", f"sequence {i}", f'action "incrChapter({d})"')
    modo = "getFinished(rowNumber) == journalMode"
    t = "text style 'normal'"
    s += item("list", "column { width 100",
              f"\tlabel {{ enabled \"questEnabled(rowNumber) and {modo}\" area 0 0 -1 -1 text lua \"LeUIquestDisplay(rowNumber) and '-' or '+'\" {t} text color 'D' }}",
              f"\tlabel {{ enabled \"questEnabled(rowNumber) and {modo}\" area 12 0 -1 -1 pad 0 0 0 10 text lua \"getQuestText(rowNumber)\" {t} text color 'D' }}",
              f"\tlabel {{ enabled \"objectiveEnabled(rowNumber) and {modo}\" area 20 0 -1 -1 text lua \"getObjectiveText(rowNumber)\" {t} text color 140 200 140 255 }}",
              f"\tlabel {{ enabled \"entryEnabled(rowNumber) and {modo}\" area 20 0 -1 -1 text lua \"getEntryText(rowNumber)\" {t} }}", "}",
              'enabled "journalMode == 0 or journalMode == 1"', FOLHA, "rowheight dynamic", "hidehighlight", 'table "questDisplay"', "var selectedQuest", "scrollbar 'UI2ROLA'",
              "action", lua("local q = questDisplay[selectedQuest]\nif q and q.quest then\n\tlocal c = journalCollapsed and 'expanded' or 'hidden'\n"
                            "\tif q[c] then q[c] = nil else q[c] = 1 end\nend"))
    for n, tab, var in ((2, "journalDisplay", "selectedJournal"), (3, "userDisplay", "selectedUser")):
        s += item("list", "column { width 100",
                  f"\tlabel {{ enabled \"getTitleEnabled({tab}, rowNumber)\" area 0 0 -1 -1 pad 0 16 0 0 text lua \"getTitleText({tab}, rowNumber)\" {t} text color 140 200 140 255 }}",
                  f"\tlabel {{ enabled \"getJournalEnabled({tab}, rowNumber)\" area 0 0 -1 -1 pad 0 16 0 0 text lua \"getJournalText({tab}, rowNumber)\" {t} }}", "}",
                  f'enabled "journalMode == {n}"', FOLHA, "rowheight dynamic", "hidehighlight", f'table "{tab}"', f"var {var}", "scrollbar 'UI2ROLA'", "action",
                  lua(f"journalNoteEditRef = getJournalEntryRef({tab}, {var})\njournalNoteEdit = Infinity_FetchString(journalNoteEditRef)\nInfinity_PushMenu('EDIT_JOURNAL')"))
    for i, b in enumerate(("QUESTS", "DONE_QUESTS", "JOURNAL", "USER")):
        s += fecho(i, f'"{b}_BUTTON"', f"journalMode = {i}", f'glow lua "journalMode == {i}"', "text point 8")
    s += fecho(4, "\"Guia\"", "uvGuiaAbre(1)")
    s += fecho(5, '"ADD_BUTTON"', "journalNoteEdit = ''\njournalNoteEditRef = nil\nInfinity_PushMenu('EDIT_JOURNAL')", 'enabled "journalMode == 3"',
               'clickable lua "chapter == Infinity_GetMaxChapterPage()"')
    abre = ("reinitQuests()\nbuildQuestDisplay()\nchapter = math.max(0, Infinity_GetMaxChapterPage())\njournalMode = 0\nlocal tf = next(textflashes)\nif tf then\n"
            "\tsetSelectedQuest(textflashes[tf][5])\n\ttextflashes[tf] = nil\nend\npushSidebars()")
    return menu("JOURNAL", s, TELA[0], "modal", "onOpen", lua(abre), "onClose", lua("showJournal = 0\nif not wasPaused then\n\tworldScreen:TogglePauseGame(true)\nend"))


def anotar():
    s = item("label", "area 0 0 1 1", 'mosaic lua "pauseJournal()"') + pagina('"JOURNAL_LABEL"')
    s += item("edit", 'name "journalNoteEditArea"', FOLHA, 'text style "edit"', "var journalNoteEdit", "scrollbar 'UI2ROLA'")
    s += fecho(0, '"DONE_BUTTON"', "if journalNoteEditRef == nil then\n\tInfinity_OnAddUserEntry(journalNoteEdit)\nelse\n"
               "\tInfinity_OnEditUserEntry(journalNoteEditRef, journalNoteEdit)\nend\nInfinity_PopMenu()")
    s += fecho(1, '"CANCEL_BUTTON"', "Infinity_PopMenu()")
    s += fecho(5, '"DELETE_BUTTON"', "Infinity_OnEditUserEntry(journalNoteEditRef, nil)\nInfinity_PopMenu()", 'clickable lua "journalNoteEditRef and journalMode == 3"')
    return menu("EDIT_JOURNAL", s, TELA[0], "modal", "onOpen", lua("editMode = 1\nInfinity_FocusTextEdit('journalNoteEditArea')"), 'onClose "editMode = 0"')


def guia():
    s = pagina('lua "uvGuiaTitulo()"') + rotulo('lua "uvGuiaResumo()"', 66, 70, 651, 20, estilo="normal")
    s += item("list", "column { width 100 label { area 0 0 -1 -1 pad 6 6 6 6 text lua \"uvGuiaLinha(rowNumber)\" text style 'normal' } }", area(66, 94, 674, 274),
              "rowheight dynamic", 'table "uvGuiaLinhas"', "var uvGuiaSel", "hidehighlight", "scrollbar 'UI2ROLA'", 'action "uvGuiaClique()"')
    s += fecho(0, '"Este lugar"', "uvGuiaPag = 1\nuvGuiaMonta()", 'glow lua "uvGuiaPag == 1"') + fecho(1, '"O que falta"', "uvGuiaPag = 2\nuvGuiaMonta()", 'glow lua "uvGuiaPag == 2"')
    s += fecho(5, '"DONE_BUTTON"', "Infinity_PopMenu()", "on escape")
    return menu("UV_GUIA", s, TELA[0], "modal")


MUNDI = "fromAreaMap = true\nworldMapScreen:StartWorldMap(0)\ne:SelectEngine(worldMapScreen)"


def mapa():
    """O motor pinta o mapa da area na tela inteira e as notas pelos pontos dela (`map { areamap }` nao pinta nada, provado em foto):
    a faixa de baixo cobriria um quarto dele, entao sai, e o painel da direita do IWD2 vai por cima (mapa_painel)."""
    nota = ("mapScreen:OnColorChoice(mapnoteSettings[instanceId].sequence)\n"
            "mapScreen:OnUserNoteClick(instanceId, mapnoteSettings[instanceId].worldCoord.x, mapnoteSettings[instanceId].worldCoord.y)\nInfinity_PushMenu('NOTE_ADD',0,0)")
    s = "\ttemplate\n\t{\n" + item("button", 'enabled "showNote(instanceId)"', "area 0 0 45 42", "bam UI2MARCA", 'sequence lua "mapnoteSettings[instanceId].sequence"',
                                     'tooltip force lua "areaMapHover == instanceId"', "tooltip force top", 'tooltip lua "Infinity_FetchString(mapnoteSettings[instanceId].text)"',
                                     "tooltip position 3", "actionAlt", lua(nota), 'actionEnter "areaMapHover = instanceId"', 'actionExit "areaMapHover = -1"')
    s += '\t\tname "TEMPLATE_mapnote"\n\t}\n'
    return menu("AREA_MAP", s, "align left top", "ignoreesc", "onOpen \"Infinity_PushMenu('AREA_MAP_TITLE') notesAlpha = 0\"",
                "onClose \"popSidebars() Infinity_PopMenu('AREA_MAP_TITLE')\"", 'opacity lua "getAndIncrementNotesAlpha()"')


def mapa_painel():
    em, ve = (-e(656), 0), 'enabled "ui2Painel == 1"'
    s = "".join(f'\tlabel {{ enabled "codeId({c}) ~= nil" on {chr(c - 32)} action "keyPress({c})"}}\n' for c in range(97, 123))  # as teclas moravam na faixa
    s += item("label", "area 0 0 184 768", ve, "mosaic UI2MAPA")
    nome = 'lua "Infinity_FetchString(16310)"'
    s += rotulo(nome, 666, 18, 113, 22, ve, "text point 9", em=em) + item("button", area(666, 18, 113, 22, *em), ve, 'action "ui2Painel = 0"')
    s += botao(nome, 664, 16, "ui2Painel = 1", 'enabled "ui2Painel == 0"', em=em)  # recolhido: mapa largo passa por baixo do painel
    s += item("button", area(664, 54, 23, 24, *em), ve, "bam UI2OPC", 'sequence lua "showNotes == 1 and 1 or 0"', "toggle showNotes")
    s += rotulo('"WORLD_MAP_NOTES_LABEL"', 689, 56, 90, 20, ve, "text point 7", em=em)
    s += item("text", area(669, 92, 107, 164, *em), ve,
              "text lua \"areaMapHover ~= -1 and mapnoteSettings[areaMapHover] and Infinity_FetchString(mapnoteSettings[areaMapHover].text) or ''\"",
              "text style normal", "text point 10")
    s += item("button", area(664, 280, 23, 24, *em), ve, "bam UI2OPC", 'sequence lua "mapScreen:DisplayExploredMap() and 1 or 0"', 'action "mapScreen:ToggleDisplayExploredMap()"')
    s += rotulo("lua \"'Explorado'\"", 689, 282, 90, 20, ve, "text point 7", em=em)
    s += botao('"WORLD_MAP_BUTTON"', 664, 340, MUNDI, ve, em=em) + botao('"BACK_BUTTON"', 664, 380, painel(0), ve, em=em, ciclo=1)
    s += item("button", area(680, 455, 84, 111, *em), ve, "bam UI2ESFER", "tooltip lua \"getUiString('WORLD_MAP_BUTTON')\"", "action", lua(MUNDI))
    return "`\nui2Painel = 1\n`\n" + menu("AREA_MAP_TITLE", s, "align right top", "ignoreesc")


def nota():
    s = item("label", area(0, 0, 278, 264), "mosaic UI2ANOTA")
    s += item("edit", 'name "mapNoteEditArea"', area(21, 22, 236, 100), "var mapNoteEdit", "scrollbar 'UI2ROLA'", 'text style "edit"')
    for i in range(8):
        s += item("button", f'name "BUTTON_mapNoteColor_{i}"', area(21 + 30 * i, 127, 26, 25), "bam UI2NOTA", "highlightgroup colorChoice", f"sequence {i}",
                  f'action "mapScreen:OnColorChoice({i})"')
    fim = "Infinity_PopMenu('NOTE_ADD',0,0)"
    for i, (t, a) in enumerate((("DONE", "mapScreen:OnUserNoteDoneButtonClick()\n"), ("DELETE", "mapScreen:OnUserNoteDeleteButtonClick()\n"), ("CANCEL", ""))):
        s += botao(f'"{t}_BUTTON"', 61, 157 + 30 * i, a + fim, arte="UI2MED", ciclo=i)
    return menu("NOTE_ADD", s, "align center center", "modal", "onOpen",
                lua("if colorChoice == nil then\n\tcolorChoice = Infinity_FindUIItemByName('BUTTON_mapNoteColor_' .. mapScreen:GetColorChoice())\nend"),
                'onClose "colorChoice = nil"')


def mundi():
    """GUIMAPWB na tela inteira: aqui a faixa de baixo nao aparece e o mapa da saga e bem maior que o do IWD2."""
    s = item("label", "area 0 0 1366 768", "fill 0 0 0 255")
    s += item("map", "area 22 20 1170 730", "worldmap", "action",
              lua("worldMapScreen:OnMapMouseDown(eventXCoord,eventYCoord)\nif singleClickTravel and worldMapScreen:IsTravelButtonClickable() then\n"
                  "\tworldMapScreen:TravelToSelected()\nend"),
              'actionDbl "worldMapScreen:TravelToSelected()"', 'actionDrag "worldMapScreen:OnMapMouseMove(eventXCoord,eventYCoord)"')
    s += item("label", "area 0 0 1366 768", "mosaic UI2MUNDI", "ignoreEvents")
    em = (342, 0)
    s += rotulo('"WORLD_MAP_TITLE"', 666, 18, 113, 22, "text point 9", em=em)
    s += botao('"TRAVEL_BUTTON"', 664, 300, "worldMapScreen:TravelToSelected()", 'clickable lua "worldMapScreen:IsTravelButtonClickable()"', em=em)
    volta = ("if worldMapScreen:IsTravelButtonVisible() or fromAreaMap then\n\tworldMapScreen:OnCancelButtonClick()\nelse\n"
             "\te:GetActiveEngine():OnLeftPanelButtonClick(0)\nend\nfromAreaMap = false")
    s += botao('"BACK_BUTTON"', 664, 340, volta, "on escape", em=em, ciclo=1)
    s += item("button", area(680, 455, 84, 111, *em), "bam UI2ESFER", "action", lua(volta))
    return menu("WORLD_MAP", s, "align center center")


def opcoes():
    """STONEOPT: as opcoes de dentro do jogo. Os textos e as perguntas de confirmacao sao os da LeUI."""
    s = item("label", "area 0 0 1024 554", "mosaic UI2OPCOE") + rotulo('"OPTIONS_TITLE"', 279, 23, 242, 30, estilo="title")
    sair = ("if e:IsTouchUI() then\n\tpopup3Button(16456,\n\t'CANCEL_BUTTON', nil,\n\t'MAIN_MENU_BUTTON', function() optionsScreen:QuitGame() end,\n"
            "\t'SAVE_BUTTON', function() optionsScreen:SaveGame(0) end\n\t)\nelse\n\tpopup4Button(16456,\n\t'CANCEL_BUTTON', nil,\n"
            "\t'QUIT_BUTTON', function() flushDeferredOptions() Infinity_ShutdownGame() end,\n\t'MAIN_MENU_BUTTON', function() optionsScreen:QuitGame() end,\n"
            "\t'SAVE_BUTTON', function() optionsScreen:SaveGame(0) end\n\t)\nend")
    for i, (y, t, acao, *extra) in enumerate((
            (68, "LOAD_GAME", "popup2Button(19531, 'LOAD_BUTTON', function() optionsScreen:LoadGame() end)", 'clickable lua "canClickSaveLoad()"'),
            (98, "SAVE_GAME", "optionsScreen:SaveGame(0)", 'clickable lua "canClickSaveLoad()"'), (128, "QUIT_GAME", sair),
            (168, "GRAPHICS", "Infinity_PushMenu('OPTIONS_GRAPHICS')"), (198, "SOUND", "Infinity_PushMenu('OPTIONS_SOUND')"),
            (228, "GAMEPLAY", "Infinity_PushMenu('OPTIONS_GAMEPLAY')"), (268, "ASSIGN_KEYS", "Infinity_PushMenu('OPTIONS_KEYBINDINGS')"),
            (298, "Todas as Opções", "Infinity_PushMenu('OPTIONS_UVTODAS')"))):
        s += item("button", area(497, y, 232, 28), "bam UI2OPB", f"sequence {i % 4}", f'text "{t}_BUTTON"' if t.isupper() else f"text lua \"'{t}'\"", 'text style "button"', "text point 11", *extra, "action", lua(acao))
    s += botao('"RETURN_GAME_BUTTON"', 555, 338, "e:SelectEngine(worldScreen)", "text point 9")
    return menu("ESC_MENU", s, *TELA, 'onOpen "pushSidebars()"', 'onClose "popSidebars()"')


# --- opcoes (GUIOPT 6 a 13) --------------------------------------------------------------------------------------------------------

OPCOES_LUA = r"""`
-- na lista de jogabilidade estas sao do painel de mensagens (9)
ui2Do9 = {[38] = true, [45] = true, [41] = true, [43] = true, [44] = true, [46] = true}
function ui2PainelDe(v, p)
	return p == 8 and ui2Do9[v[3]] and 9 or p
end
function ui2LeOpcoes(t, p)
	for _, v in ipairs(t) do
		if v[3] == 104 then
			v[5] = clickToLevelUp and 1 or 0
		elseif v[3] == 106 then
			v[5] = reverseButtonPosition and 1 or 0
		elseif v[3] == 107 then
			v[5] = singleClickTravel and 1 or 0
		elseif v[3] == 108 then
			v[5] = journalCollapsed and 1 or 0
		else
			v[5] = Infinity_GetOption(v[3], ui2PainelDe(v, p))
		end
		v[4] = v[5] == 0 and 0 or 2
		v[6] = 0
	end
end
function ui2GravaOpcoes(t, p, soMudadas)
	for _, v in ipairs(t) do
		local s = nil
		if soMudadas and v[6] ~= 1 then
			s = nil
		elseif v[3] == 104 then
			clickToLevelUp, s = v[5] == 1, 'LEUI_CLICK_TO_LEVEL_UP_LABEL'
		elseif v[3] == 106 then
			reverseButtonPosition, s = v[5] == 1, 'LEUI_REVERSE_BUTTON_POSITIONS_LABEL'
		elseif v[3] == 107 then
			singleClickTravel, s = v[5] == 1, 'LEUI_SINGLE_CLICK_TRAVEL_LABEL'
		elseif v[3] == 108 then
			journalCollapsed, s = v[5] == 1, 'LEUI_JOURNAL_COLLAPSED_LABEL'
		else
			Infinity_ChangeOption(v[3], v[5], ui2PainelDe(v, p))
		end
		if s then
			options['LeUI'][LeUI_uiStrings[s]] = v[5] == 1 and '1' or '0'
		end
	end
end
-- clique no texto explica; no botao redondo, liga ou desliga
function ui2CliqueOpcao(t, i)
	local v = t[i]
	if v == nil then return end
	helpString = v[2]
	if cellNumber == 2 then
		v[4] = toggleFrame(v[4])
		v[5] = v[4] == 0 and 0 or 1
		v[6] = 1
	end
end
function ui2EscolheUma(t, i, ajuda)
	helpString = ajuda
	for k, v in ipairs(t) do v[4] = k == i and 2 or 0 end
end
function ui2GravaUma(t, p)
	for _, v in ipairs(t) do
		if v[4] == 2 then Infinity_ChangeOption(v[3], 1, p) end
	end
end
-- so o texto na tela: LeUI_uiStrings fica em ingles porque e a chave em que a opcao esta gravada
function ui2OpcoesEmPt()
	for n, v in pairs({
		LEUI_CLICK_TO_LEVEL_UP = {'Subir de Nível com um Clique', 'Ative esta opção para subir de nível clicando no retrato do personagem.'},
		LEUI_REVERSE_BUTTON_POSITIONS = {'Inverter Pronto e Cancelar', 'Ative esta opção para trocar de lugar os botões Pronto e Cancelar nas telas que ainda usam a disposição antiga.'},
		LEUI_SINGLE_CLICK_TRAVEL = {'Viajar com um Clique', 'Ative esta opção para viajar com um clique só no mapa do mundo.'},
		LEUI_JOURNAL_COLLAPSED = {'Diário Recolhido', 'Ative esta opção para o diário abrir com as missões recolhidas.'},
	}) do
		uiStrings[n .. '_LABEL'], uiStrings[n .. '_DESCRIPTION'] = v[1], v[2]
	end
end
-- as opcoes que o motor so conhece por nome (tabela TELA de opcoes_motor.py) moram todas na pagina Todas as Opcoes: saem das outras listas
function ui2TiraNomeadas(t)
	for i = #t, 1, -1 do
		if t[i][3] < 0 then table.remove(t, i) end
	end
end
-- de fabrica: na primeira vez grava o nosso valor; depois vale o que o jogador escolher. O motor le de novo ao carregar um jogo
function ui2DeFabrica()
	for _, v in ipairs(ui2Todas) do
		if (tonumber(Infinity_GetINIValue('Univo Opcoes', v[8], 0)) or 0) == 0 then
			Infinity_SetINIValue(v[7], v[8], v[9])
			Infinity_SetINIValue('Univo Opcoes', v[8], 1)
		end
	end
end
function ui2LeTodas()
	for _, v in ipairs(ui2Todas) do
		v[5] = getDeferredOption(v[7], v[8]) == 0 and 0 or 1
		v[4], v[6] = v[5] == 0 and 0 or 2, 0
	end
end
-- grava ja no perfil e outra vez ao sair: fechar as opcoes faz o motor escrever o valor velho por cima
function ui2GravaTodas()
	for _, v in ipairs(ui2Todas) do
		if v[6] == 1 then
			setDeferredOption(v[7], v[8], v[5])
			Infinity_SetINIValue(v[7], v[8], v[5])
		end
	end
end
-- os botoes que a faixa do IWD2 nao tem saem da lista de graficos
function ui2SemBarraAntiga()
	for i = #graphicsToggles, 1, -1 do
		local n = graphicsToggles[i][3]
		if n >= 100 and n <= 103 then table.remove(graphicsToggles, i) end
	end
end
ui2Pausas = {}
function ui2JuntaPausas()
	ui2Pausas = {}
	for _, t in ipairs({characterPauseToggles, autoPauseToggles}) do
		for _, v in ipairs(t) do table.insert(ui2Pausas, v) end
	end
end
""" + opcoes_motor.lua() + "ui2DeFabrica()\n`\n"
OP_X, OP_Y, OP_PASSO = 71, 67, 30


def opcao_pagina(nome, titulo, corpo, abre, grava, volta="", *cabeca, arte="UI2OPCAO", ajuda=257, texto="getStringFromAmbiguousSource(helpString)", antes=""):
    """Uma pagina de opcoes: linhas a esquerda, a explicacao a direita, Cancelar e Pronto embaixo dela."""
    s = item("label", "area 0 0 1024 554", f"mosaic {arte}") + rotulo(titulo, 279, 23, 242, 30, estilo="title") + corpo
    if texto:
        s += item("text", area(442, 73, 287, ajuda - 12), f'text lua "{texto}"', 'text style "normal"', "text align left top", "pad 0 0 14 0", "scrollbar 'UI2ROLA'")
    s += botao('"CANCEL_BUTTON"', 491, 338, volta + "Infinity_PopMenu()", "on escape")
    s += botao('"DONE_BUTTON"', 614, 338, grava + volta + "Infinity_PopMenu()", ciclo=1)
    return antes + menu(nome, s, *TELA, "modal", *cabeca, "onOpen", lua(abre))


def opcao_barra(n, texto, var, casas, ajuda, *extra, grava=""):
    """Linha com a barra que desliza; n = a posicao dela na pagina."""
    y = OP_Y + OP_PASSO * n
    faz = f"helpString = {ajuda}"
    s = item("label", area(OP_X, y, 346, 25), "bam UI2OPBAR")
    s += item("text", area(76, y, 184, 25), f'text "{texto}"', 'text style "label"', "text point 11", "text align right center", "action", lua(faz))
    return s + item("slider", area(268, y, 142, 25), f'position "{var}"', "mosaic UI2OPTRI", "bam UI2OPPUX", "frame 0", f"settings {casas}", "pad 14 6 14 0", *extra,
                    "action", lua(grava + faz))


def opcao_lista(tabela, var, y, h, passo=38, acao=None):
    """Lista de opcoes de ligar e desligar com a moldura do IWD2 em cada linha."""
    return item("list", "column { width 88", "\tlabel { area 0 0 412 32 bam UI2OPLIN }",
                f"\tlabel {{ area 6 0 382 32 text lua \"getUiString({tabela}[rowNumber][1])\" text style 'label' text point 11 text align right center }}", "}",
                "column { width 12", f"\tlabel {{ area 2 0 29 31 bam UI2OPLIG frame lua \"{tabela}[rowNumber][4]\" }}", "}",
                f"area {e(OP_X)} {e(y)} 467 {h}", f"rowheight {passo}", "hidehighlight", f'table "{tabela}"', f"var {var}", "scrollbar 'UI2ROLA'",
                "action", lua(acao or f"ui2CliqueOpcao({tabela}, {var})"))


def opcao_uma(tabela, var, x, y, ajuda):
    """Meia coluna em que so uma das linhas fica acesa."""
    return item("list", "column { width 100", "\tlabel { area 0 0 184 32 bam UI2OPMEI }",
                f"\tlabel {{ area 6 0 170 32 text lua \"getUiString({tabela}[rowNumber][1])\" text style 'label' text point 11 text align right center }}",
                f"\tlabel {{ area 188 0 29 31 bam UI2OPLIG frame lua \"{tabela}[rowNumber][4]\" }}", "}",
                f"area {e(x)} {e(y)} 222 116", "rowheight 38", "hidehighlight", f'table "{tabela}"', f"var {var}", "action", lua(f"ui2EscolheUma({tabela}, {var}, {ajuda})"))


def opcao_jogo():
    s = opcao_barra(0, "KEYBOARD_SCRLSPEED_LABEL", "keyboardSLDR", 40, "'KEYBOARD_SCRLSPEED_DESCRIPTION'")
    s += opcao_barra(1, "MOUSE_SCRLSPEED_LABEL", "mouseSLDR", 40, "'MOUSE_SCRLSPEED_DESCRIPTION'")
    s += opcao_barra(2, "DIFFICULTY_LABEL", "difficultySLDR", 5, "'DIFFICULTY_DESCRIPTION'", 'enabled "Infinity_GetOption(59, 8) == 0 and toggleTitles[1][4] == 0"')
    for quando, t in (("Infinity_GetOption(59, 8) ~= 0", "LEGACYOFBHAAL"), ("Infinity_GetOption(59, 8) == 0 and toggleTitles[1][4] ~= 0", "STORYMODE")):
        s += item("label", area(268, 127, 142, 25), f'enabled "{quando}"', f'text "DIFFICULTY_LABEL_{t}"', 'text style "label"', "text point 11", "text align center center")
    s += opcao_lista("toggleTitles", "selectedOpt", 157, 228)
    s += botao('"FEEDBACK_BUTTON"', 71, 338, "Infinity_PushMenu('OPTIONS_FEEDBACK')", "text point 9", ciclo=1)
    s += botao('"AUTO_PAUSE_BUTTON"', 194, 338, "Infinity_PushMenu('OPTIONS_AUTOPAUSE')", "text point 9", ciclo=2)
    for y, t, m, *extra in ((274, "ASSIGN_KEYS", "OPTIONS_KEYBINDINGS"), (304, "SCS_DIFFICULTY", "DW_DIFFICULTY_FINETUNE", 'enabled "dwAnyDifficultyActive"')):
        s += item("button", area(467, y, 232, 28), "bam UI2OPB", "sequence 0", f'text "{t}_BUTTON"', 'text style "button"', "text point 11", *extra, f"action \"Infinity_PushMenu('{m}')\"")
    abre = ("panelID = 8\nhelpString = 'GAMEPLAY_DESCRIPTION'\nselectedOpt = 0\nif Infinity_GetOption(59, 8) ~= 0 and toggleTitles[1][3] == 65 then\n\tremoveStoryModeOption()\n"
            "elseif Infinity_GetOption(59, 8) == 0 and toggleTitles[1][3] ~= 65 then\n\taddStoryModeOption()\nend\n"
            "if Infinity_CanCloudSave() == false and (toggleTitles[1][3] == 60 or toggleTitles[2][3] == 60) then\n\tremoveOptionFromList(toggleTitles, 60)\nend\n"
            "keyboardSLDR = Infinity_GetOption(3, 8)\nmouseSLDR = Infinity_GetOption(2, 8)\ndifficultySLDR = Infinity_GetOption(12, 8)\nui2TiraNomeadas(toggleTitles)\nui2LeOpcoes(toggleTitles, 8)")
    grava = ("Infinity_ChangeOption(3, keyboardSLDR, 8)\nInfinity_ChangeOption(2, mouseSLDR, 8)\nInfinity_ChangeOption(12, difficultySLDR + 1, 8)\n"
             "ui2GravaOpcoes(toggleTitles, 8)\n")
    return opcao_pagina("OPTIONS_GAMEPLAY", '"GAMEPLAY_TITLE"', s, abre, grava, "panelID = 8\n", arte="UI2OPJOG", ajuda=196, antes=OPCOES_LUA)


def opcao_todas():
    """P157: as opcoes que o motor so conhece por nome, todas numa lista; a tabela e a de opcoes_motor.py."""
    return opcao_pagina("OPTIONS_UVTODAS", "lua \"'Todas as Opções'\"", opcao_lista("ui2Todas", "ui2Uma", 67, 378, 34),
                        "ui2Uma = 0\nhelpString = 'As que mudam o motor passam a valer ao carregar uma partida; as que pedem fechar o jogo dizem isso.'\nui2LeTodas()", "ui2GravaTodas()\n")


def opcao_pausa():
    return opcao_pagina("OPTIONS_AUTOPAUSE", '"AUTO_PAUSE_TITLE"', opcao_lista("ui2Pausas", "selOptAP", 67, 378, 34),
                        "panelID = 10\nselOptAP = 0\nhelpString = 18044\nui2JuntaPausas()\nui2LeOpcoes(ui2Pausas, 10)", "ui2GravaOpcoes(ui2Pausas, 10)\n",
                        "panelID = 8\nhelpString = 'GAMEPLAY_DESCRIPTION'\n")


def opcao_imagem():
    s = opcao_barra(0, "FONT_SIZE_LABEL", "fontSizeSLDR", 7, 17204, grava="Infinity_ChangeOption(22, fontSizeSLDR, 6)\n") + opcao_lista("graphicsToggles", "selectedGraphicOpt", 97, 342)
    abre = ("if e:HasDirectX() then\n\tappendDirectXOption()\nend\nappendNewOptions()\nui2OpcoesEmPt()\nui2SemBarraAntiga()\nui2TiraNomeadas(graphicsToggles)\npanelID = 6\nhelpString = 18038\nselectedGraphicOpt = 0\n"
            "fontSizeSLDR = Infinity_GetOption(22, 6)\nfontSizeCancel = fontSizeSLDR\nui2LeOpcoes(graphicsToggles, 6)")
    s_volta = "Infinity_ChangeOption(22, fontSizeSLDR, 6)\nui2GravaOpcoes(graphicsToggles, 6, true)\n"
    m = opcao_pagina("OPTIONS_GRAPHICS", '"GRAPHICS_TITLE"', s, abre, s_volta,
                     texto="getStringFromAmbiguousSource(helpString) .. (helpString == 18038 and '\\n\\n' .. formatGraphicsInfoString() or '')")
    # cancelar devolve o tamanho da letra, que muda na hora
    return m.replace("\t\t\tInfinity_PopMenu()", "\t\t\tInfinity_ChangeOption(22, fontSizeCancel, 6)\n\t\t\tInfinity_PopMenu()", 1)


def opcao_som():
    barras = (("AMBIENT", "ambient", 1, 18008), ("SFX", "sfx", 2, 18009), ("VOICE", "voice", 3, 18010), ("MUSIC", "music", 4, 18011), ("MOVIE", "movie", 22, 18012))
    s = "".join(opcao_barra(i, f"{t}_VOLUME_LABEL", f"{v}SLDR", 40, ajuda) for i, (t, v, _, ajuda) in enumerate(barras))
    s += item("button", area(125, 247, 232, 28), "bam UI2OPB", "sequence 0", 'text "CHARACTER_SOUNDS_LABEL"', 'text style "button"', "text point 11",
              "action \"Infinity_PushMenu('OPTIONS_CHARACTER_SOUND')\"")
    return opcao_pagina("OPTIONS_SOUND", '"SOUND_TITLE"', s, "panelID = 7\nhelpString = 18040\n" + "\n".join(f"{v}SLDR = Infinity_GetOption({n}, 7)" for _, v, n, _ in barras),
                        "".join(f"Infinity_ChangeOption({n}, {v}SLDR, 7)\n" for _, v, n, _ in barras), "panelID = 8\n")


def opcao_vozes():
    s = opcao_lista("soundsToggles", "ui2Som", 67, 116)
    for x, t, tab, var, ajuda in ((71, "COMMAND_SOUNDS_BUTTON", "command", "commandSel", 18016), (247, "SELECTION_BUTTON", "selectOpt", "selectSel", 11352)):
        s += item("label", area(x, 157, 170, 25), "bam UI2OPTIT")
        s += item("text", area(x + 4, 157, 162, 25), f'text "{t}"', 'text style "label"', "text point 11", "text align center center", f'action "helpString = {ajuda}"')
        s += opcao_uma(tab, var, x, 187, ajuda)
    return opcao_pagina("OPTIONS_CHARACTER_SOUND", '"CHARACTER_SOUNDS_LABEL"', s,
                        "panelID = 7\nhelpString = 18041\nui2Som = 0\ncommandSel = 0\nselectSel = 0\nfor _, t in ipairs({soundsToggles, command, selectOpt}) do\n\tui2LeOpcoes(t, 7)\nend",
                        "ui2GravaUma(command, 7)\nui2GravaUma(selectOpt, 7)\nui2GravaOpcoes(soundsToggles, 7)\n", "helpString = 18040\n")


def opcao_mensagens():
    barras = (("MARKER_FEEDBACK", "markerFeed", 6, "HELP", "8, {}9"), ("LOCATOR_FEEDBACK", "locatorFeed", 5, "HELP", "9, {}9"),
              ("TOOLTIP_DELAY", "ttDelay", 40, "DESCRIPTION", "1, {}8"))
    s = "".join(opcao_barra(i, f"{t}_LABEL", f"{v}SLDR", n, f"'{t}_{a}'") for i, (t, v, n, a, _) in enumerate(barras))
    s += item("label", area(OP_X, 157, 346, 25), "bam UI2OPFAI") + rotulo('"FEEDBACK_MESSAGES_LABEL"', OP_X, 157, 346, 25, "text point 11")
    s += opcao_lista("messagesToggles", "ui2Som", 187, 222, 37)
    return opcao_pagina("OPTIONS_FEEDBACK", '"FEEDBACK_TITLE"', s,
                        "panelID = 9\nui2Som = 0\nhelpString = 'FEEDBACK_HELP'\n" + "\n".join(f"{v}SLDR = Infinity_GetOption({c.format('')})" for _, v, _, _, c in barras)
                        + "\nui2LeOpcoes(messagesToggles, 9)",
                        "".join(f"Infinity_ChangeOption({c.format(v + 'SLDR, ')})\n" for _, v, _, _, c in barras) + "ui2GravaOpcoes(messagesToggles, 9)\n",
                        "panelID = 8\nhelpString = 'GAMEPLAY_DESCRIPTION'\n")


def opcao_teclas():
    """GUIKEYS do IWD2 e uma folha com tudo; aqui, as categorias a esquerda e as teclas a direita, nas molduras das opcoes. Sem modal: o jogo precisa ouvir a tecla."""
    s = item("label", "area 0 0 1024 554", "mosaic UI2OPLIS") + rotulo('"ASSIGN_KEYS_TITLE"', 279, 23, 242, 30, estilo="title")
    s += item("list", "column { width 100", "\tlabel { area 0 0 184 32 bam UI2OPMEI }",
              "\tlabel { area 6 0 172 32 text lua \"getUiString(keycategories[rowNumber][2])\" text style 'label' text point 10 text align center center }",
              "\tlabel { area 188 0 29 31 bam UI2OPLIG frame lua \"rowNumber == keyCategory and 2 or 0\" }", "}",
              f"area {e(71)} {e(67)} 222 266", "rowheight 38", "hidehighlight", 'table "keycategories"', "var keyCategory",
              # clicar abaixo da ultima categoria deixa keyCategory sem linha e a lista da direita da erro (P165, 16 erros em 377 acoes)
              "action", lua("if keybindings[keyCategory] == nil then keyCategory = 1 end\nkeyString = ''\nInfinity_StopKeybind()\nkey = 0"))
    s += item("list", "column { width 100", "\tlabel { area 0 0 278 32 bam UI2OPTEC frame 0 }", "\tlabel { area 278 0 278 32 bam UI2OPTEC frame 1 }",
              "\tlabel { area 10 0 390 32 text lua \"getHotkeyName(keyCategory,rowNumber)\" text style 'label' text point 11 text align left center }",
              "\tlabel { area 400 0 146 32 text lua \"formatKeyCode(keybindings[keyCategory][rowNumber][6])\" text style 'normal' text upper text align right center }",
              "\tlabel { area 560 0 29 31 bam UI2OPLIG frame lua \"rowNumber == key and 2 or 0\" }", "}",
              f"area {e(250)} {e(67)} 616 342", "rowheight 38", "hidehighlight", 'table "keybindings[keyCategory]"', "var key", "scrollbar 'UI2ROLA'",
              "action", lua("keyString = ''\nif keybindings[keyCategory][key] ~= nil then\n\tInfinity_StartKeybind(key)\nend"),
              "actionDbl", lua("if keybindings[keyCategory][key] ~= nil then\n\tInfinity_StopKeybind()\n\tkey = 0\nend"))
    s += item("label", area(71, 336, 412, 30), "text lua \"displayHelp() == '' and getUiString('ASSIGN_KEYS_SUBTITLE') or displayHelp()\"", 'text style "label"', "text point 10",
              "text align left center")
    s += botao('"REVERT_BUTTON"', 491, 338, "keyString = ''\nrevertKeymap()")
    s += botao('"DONE_BUTTON"', 614, 338, "helpString = 'GAMEPLAY_DESCRIPTION'\nInfinity_StopKeybind()\nInfinity_PopMenu()", ciclo=1)
    return menu("OPTIONS_KEYBINDINGS", s, TELA[0], "onOpen", lua("key = 0\nkeyCategory = 1\nkeyString = ''"))


def opcao_lingua():
    s = item("list", "column { width 100", "\tlabel { area 0 0 412 32 bam UI2OPLIN }",
             "\tlabel { area 6 0 398 32 text lua \"languages[rowNumber][4]\" text style 'label' text point 11 text align center center }",
             "\tlabel { area 413 0 29 31 bam UI2OPLIG frame lua \"rowNumber == language_idx and 2 or 0\" }", "}",
             f"area {e(OP_X)} {e(67)} 467 304", "rowheight 38", "hidehighlight", 'table "languages"', "var language", "scrollbar 'UI2ROLA'",
             "action", lua("if language > 0 then\n\tlanguage_idx = language\nend"))
    s += item("label", f"area {e(OP_X)} {e(337)} 412 32", "bam UI2OPLIN") + rotulo('"SHOW_SUBTITLES_LABEL"', 76, 337, 310, 25, "text point 11")
    s += item("text", f"area {e(OP_X) + 413} {e(337)} 29 31", "bam UI2OPLIG", 'frame lua "showsubtitles == 0 and 0 or 2"', 'action "showsubtitles = showsubtitles == 0 and 1 or 0"')
    t = "Infinity_FetchString(engine_mode == 0 and {} or {})"
    return opcao_pagina("OPTIONS_LANGUAGE", '"LANGUAGE_TITLE"', s, "showsubtitles = Infinity_GetINIValue('Program Options', 'Display Subtitles', 1)\nfindCurrentLanguage()",
                        "Infinity_SetLanguage(languages[language_idx][1], showsubtitles)\n",
                        texto=f"{t.format(32208, 102626)} .. '\\n\\n' .. languageDetails() .. '\\n\\n' .. {t.format(32129, 102624)}")


def opcoes_do_inicio():
    """GUIOPT/13: as opcoes do menu inicial, na mesma janela das de dentro do jogo."""
    s = item("label", "area 0 0 1366 768", "mosaic UI2INICI") + rotulo('"OPTIONS_TITLE"', 279, 23, 242, 30, em=(LADO, 0), estilo="title")
    for i, (y, t, acao) in enumerate(((68, "SOUND", "Infinity_PushMenu('OPTIONS_SOUND')"), (98, "GRAPHICS", "Infinity_PushMenu('OPTIONS_GRAPHICS')"),
                                      (128, "GAMEPLAY", "Infinity_PushMenu('OPTIONS_GAMEPLAY')"), (168, "LANGUAGE", "Infinity_PushMenu('OPTIONS_LANGUAGE')"),
                                      (198, "MOVIES", "e:SelectEngine(moviesScreen)"),
                                      (238, "Todas as Opções", "Infinity_PushMenu('OPTIONS_UVTODAS')"))):
        s += item("button", area(497, y, 232, 28, LADO), "bam UI2OPB", f"sequence {i % 4}", f'text "{t}_BUTTON"' if t.isupper() else f"text lua \"'{t}'\"", 'text style "button"', "text point 11",
                  "action", lua(acao))
    s += botao('"BACK_BUTTON"', 555, 338, "Infinity_PopMenu()\ne:SelectEngine(startEngine)", "on escape", em=(LADO, 0))
    return menu("START_OPTIONS", s, *TELA)


def capitulo():
    """GUICHAP: a moldura do IWD2 (a pintura ja vem dentro, pele_iwd2.capitulo) e o texto rolando embaixo dela."""
    s = item("label", "area 0 0 1024 768", 'mosaic lua "chapterBackground"') + rotulo('lua "chapterTitle"', 193, 35, 412, 30, estilo="title")
    n = "text style normal"
    s += item("label", 'name "chapterSplit"', 'enabled "false"', "area 44 0 772 -1", 'text lua "text_CHAPTERSCROLL:sub(startPos, curPos)"', n, "scrollbar 'UI2ROLA'")
    vis = 'opacity lua "textOpacity"'
    onde = ("area 96 478 832 148", )
    rola = ("scrollbar 'UI2ROLA'", "scrollbar func 'UpdateChapterScroll'", "scrollbar hide lua 'text_CHAPTERSCROLL_auto == 1'", 'action "text_CHAPTERSCROLL_auto = 0"')
    s += item("list", "column { width 100",
              f'\tlabel {{ enabled "rowNumber == 1" {vis} area 0 0 40 38 bam INITIALS sequence lua "text_CHAPTERSCROLL:byte(startPos - 1) - 1" }}',
              f'\tlabel {{ enabled "rowNumber == 1" {vis} area 44 0 772 -1 text lua "text_CHAPTERSCROLL:sub(startPos, splitPos - 1)" {n} }}',
              f'\tlabel {{ enabled "rowNumber == 2" {vis} area 0 0 -1 -1 pad 0 0 16 0 text lua "text_CHAPTERSCROLL:sub(splitPos + 1)" {n} }}', "}",
              'enabled "splitPos ~= -1"', "rowheight dynamic", "hidehighlight", 'table "makeTable(2)"', *onde, *rola)
    s += item("text", 'enabled "splitPos == -1"', 'name "text_CHAPTERSCROLL_item"', *onde, 'text lua "text_CHAPTERSCROLL"', n, *rola)
    for x, c, t, a in ((183, 1, "DONE", "chapterScreen:OnDoneButtonClick()"), (412, 2, "REPLAY", "text_CHAPTERSCROLL_top = nil\nchapterScreen:OnReplayButtonClick()")):
        s += item("button", area(x, 529, 205, 39), "bam UI2BFRM", f"sequence {c}", f'text "{t}_BUTTON"', 'text style "button"',
                  f'clickable lua "chapterScreen:Is{t.capitalize()}ButtonClickable()"', "action", lua(a))
    return menu("CHAPTER", s, "align center center", "ignoreEsc", "onOpen",
                lua("text_CHAPTERSCROLL_top = nil\ntextOpacity = 0\ncomputeSplitPosition(text_CHAPTERSCROLL, 'chapterSplit')\nInfinity_SetBackground('BACKGROUND')"),
                'onClose "Infinity_SetBackground(nil)"')


ROLA_SAVES = '''`
function ui2SavesRola(top, height, contentHeight)
	if forceScroll then
		forceScroll = false
		return -currentPage * 127
	end
	currentPage = math.floor((-top + 63) / 127)
	return nil
end
`
'''


def saves(nome):
    """GUILOAD e GUISAVE: cinco partidas por vez, retratos em duas fileiras de tres."""
    grava = nome == "SAVE"
    titulo = '"SAVE_TITLE"' if grava else "lua \"getUiString(gameSaves.isImporting ~= 1 and 'LOAD_TITLE' or 'IMPORT_TITLE')\""
    s = item("label", "area 0 0 1024 768", "mosaic UI2SALVO") + rotulo(titulo, 175, 22, 450, 28, estilo="title")
    s += item("list", "column { width 100 label { area 0 0 0 0 } }", "area 0 100 995 638", "rowheight 127", "hidehighlight",
              f'table "{"makeSaveTable()" if grava else "makeTable(#gameSaves.files)"}"', "scrollbar 'UI2ROLA'", 'scrollbar func "ui2SavesRola"')
    rola = 'actionScroll "onScroll(length(gameSaves.files) - 5)"'
    for i in range(5):
        y, v = 102 * i, f"gameSaves.files[currentPage + {i + 1}]"
        s += item("button", f'enabled "{v} and {v}.hasScreenShot"', area(30, 84 + y, 103, 77), f'bitmap res "{v}.screenshot"', "bitmap area 10 0 170 128", rola)
        for k, t in ((93, f"{v}.slotName"), (118, f"{v}.chapter"), (137, f"{v}.time")):
            s += item("label", f'enabled "{v} ~= nil"', area(159, k + y, 345, 18), f'text lua "{t}"', 'text style "normal"', "text align left center")
        for n in range(6):
            s += item("button", f'enabled "{v} and {v}.hasPortrait{n}"', area(538 + 28 * (n % 3), 91 + 41 * (n // 3) + y, 19, 30), f'bitmap res "{v}.portrait{n}"', rola)
        if grava:
            faz, texto = f"currentSave = currentPage + {i + 1}\nInfinity_PushMenu('SAVE_NEWSAVE')", '"SAVE_BUTTON"'
        else:
            faz, texto = f"if uvAparCarregou then uvAparCarregou(gameSaves.isImporting) end\nloadScreen:LoadGame({v}.fileName)", "lua \"getUiString(gameSaves.isImporting ~= 1 and 'LOAD_BUTTON' or 'IMPORT_BUTTON')\""
        s += botao(texto, 627, 89 + y, faz, f'clickable lua "{v} ~= nil"', rola)
        apaga = f"popup2Button(15305, 'DELETE_BUTTON', function() {nome.lower()}Screen:DeleteGame({v}.slotIndex) end)"
        s += botao('"DELETE_BUTTON"', 627, 130 + y, apaga, f'clickable lua "{v} ~= nil{" and currentPage > 0" if grava and i == 0 else ""}"', rola)
    s += botao('"BACK_BUTTON"', 656, 22, f"{nome.lower()}Screen:OnMainCancelButtonClick()", "on escape")
    return ROLA_SAVES + menu(nome, s, "align center center", "ignoreEsc", 'onOpen "currentPage = 0"')


def nome_do_save():
    """GUISAVE/1: a janela do nome; a foto e os retratos que a LeUI repetia aqui ja estao na linha de tras."""
    s = item("label", area(0, 0, 325, 161), "mosaic UI2SALVA") + rotulo('"ENTER_SAVE_LABEL"', 23, 23, 280, 20, "text point 10")
    s += item("edit", 'name "newSaveNameArea"', area(27, 54, 272, 18), "var newSaveName", 'text style "edit"', "maxlines 1", "action",
              lua("if (key_pressed == 13) then\n\tInfinity_FocusTextEdit('')\n\tcompleteSave()\n\treturn -1\nend\nreturn 1"))
    s += rotulo("lua \"gameSaves.currentGameInfo.chapter .. ' ' .. gameSaves.currentGameInfo.time\"", 23, 84, 280, 20, "text point 10")
    s += item("button", area(149, 114, 156, 24), "bam UI2MED", "sequence 2", "text lua \"getUiString(currentSave == 1 and 'SAVE_BUTTON' or 'OVERWRITE_BUTTON')\"",
              'text style "button"', "text point 10", 'action "completeSave()"')
    s += item("button", area(21, 114, 102, 24), "bam UI2ABCLA", "sequence 0", 'text "CANCEL_BUTTON"', 'text style "button"', "text point 10", "on escape",
              "action \"Infinity_PopMenu('SAVE_NEWSAVE')\"")
    return menu("SAVE_NEWSAVE", s, "align center center", "modal", "onOpen",
                lua("if currentSave ~= 1 then\n\tnewSaveName = gameSaves.files[currentSave].slotName\nelse\n\tnewSaveName = ''\n\tInfinity_FocusTextEdit('newSaveNameArea')\nend"))


# --- loja (GUISTORE) ---------------------------------------------------------------------------------------------------------------

LOJA_LUA = r"""`
-- linhas da lista da loja: no minimo as que cabem na tela, para as molduras vazias aparecerem como no IWD2
function ui2Loja(t, n)
	return makeTable(math.max(n, t and #t or 0))
end
-- a lista de identificar traz tambem os itens que nao servem: aqui ficam so os que servem
ui2Ident = {}
function ui2LojaIdent()
	ui2Ident = {}
	for k, v in ipairs(store.identifyItems or {}) do
		if v.valid and v.valid ~= 0 then table.insert(ui2Ident, k) end
	end
	return ui2Loja(ui2Ident, 6)
end
function ui2Item()
	return store.identifyItems[ui2Ident[rowNumber]]
end
function ui2EscolheGrupo(v, k)
	local n, s = v.item.count, v.numInStock or 0
	storeScreen:SelectGroupItem(k - 1, true)
	if n > 1 then
		storeScreen:SetGroupItemCount(k - 1, n)
	elseif s > 1 then
		storeScreen:SetGroupItemCount(k - 1, s)
	end
end
function ui2TudoDaLoja()
	for k, v in ipairs(store.storeItems) do
		if v.valid == 1 and v.highlight == 0 then
			storeScreen:SelectStoreItem(k - 1, true)
			if v.maxCount > 1 then storeScreen:SetStoreItemCount(k - 1, v.maxCount) end
			if not storeScreen:IsBuyItemButtonClickable() then
				storeScreen:SelectStoreItem(k - 1, false)
				break
			end
		end
	end
end
function ui2TudoDoGrupo()
	for k, v in ipairs(store.groupItems) do
		if v.valid == 1 and v.highlight == 0 then
			ui2EscolheGrupo(v, k)
			if not storeScreen:IsSellItemButtonClickable() then
				storeScreen:SelectGroupItem(k - 1, false)
				break
			end
		end
	end
end
function ui2Rouba()
	local nomes = {}
	for k, v in pairs(store.storeItems) do
		if v.highlight == 1 then
			for i = 1, math.max(1, v.amountSelected) do table.insert(nomes, v.item.name) end
			storeScreen:SelectStoreItem(k - 1, false)
		end
	end
	for _, nome in pairs(nomes) do
		local qual = 0
		for k, v in pairs(store.storeItems) do
			if v.highlight == 1 then
				qual = 0
				break
			end
			if v.item.name == nome then qual = k end
		end
		if qual == 0 then break end
		storeScreen:SelectStoreItem(qual - 1, true)
		storeScreen:OnStealItemButtonClick()
	end
end
`
"""
LOJA_FUNDO = {"UI2LVEND": "UI2LTRES", "UI2LIDEN": "UI2LUM", "UI2LQUAR": "UI2LUM", "UI2LBEBE": "UI2LUM", "UI2LDOAR": "UI2LUM"}
CHEIA = "store.storeItems[rowNumber]"
MINHA = "store.groupItems[rowNumber]"


def loja(nome, arte, titulo, abre, corpo):
    """Uma pagina da loja: o meio (126 a 650) e a coluna da direita (650 a 800, ate 380). O resto e do STORE_CHOOSER, que fica por baixo."""
    s = item("label", "area 0 0 1 1") + item("label", "area 1023 553 1 1")
    s += item("label", area(126, 0, 524, 433), f"mosaic {arte}") + item("label", area(650, 0, 150, 380), f"mosaic {LOJA_FUNDO[arte]}")
    s += rotulo(titulo, 134, 23, 238, 28) + rotulo('lua "Infinity_FetchString(storeScreen:GetStoreName())"', 400, 23, 238, 28)
    s += rotulo('lua "game:GetPartyGold()"', 692, 90, 80, 20, estilo="gold")
    return menu(nome, s + corpo, *TELA, "onOpen", lua(abre))


def loja_custo(valor, x=138, texto="COST_LABEL", *extra):
    return rotulo(f'"{texto}"', x, 387, 125, 20, *extra, "text point 10") + rotulo(f'lua "{valor}"', x + 147, 387, 80, 20, *extra, "text point 10", estilo="normal")


def loja_texto(var, y=82):
    # lista de uma linha so, e nao "text": o text quebra a frase por baixo da barra de rolagem
    return item("list", f"column {{ width 100 label {{ area 0 0 266 -1 text lua \"{var}\" text style 'normal' }} }}", area(404, y, 234, 407 - y),
                "rowheight dynamic", "hidehighlight", 'table "makeTable(1)"', "scrollbar 'UI2ROLA'")


def loja_lista(x, tabela, var, linha, preco, apagada, *acoes, nome, icone):
    """Seis linhas de 56 com a moldura do IWD2 em cada uma. linha = o objeto da linha; vazio nas que so tem moldura."""
    ha = f"{linha} ~= nil"
    s = ["column { width 100", "\tlabel { area 0 0 279 56 bam UI2LLIN }",
         f"\tlabel {{ area 1 3 46 46 enabled \"{ha}\" bam UI2SLOT frame lua \"getStoreSlotHighlight({linha}.highlight)\" {icone} align center center }}",
         f"\tlabel {{ area 62 3 {156 if preco else 212} 48 enabled \"{ha}\" text lua \"{nome}\" text style 'normal' text point 11 text align left center }}"]
    if preco:
        s.append(f"\tlabel {{ area 218 3 56 48 enabled \"{preco[0]}\" text lua \"{preco[1]}\" text style 'gold' text point 10 text align center center }}")
    if apagada:
        s.append(f"\tlabel {{ area 0 1 278 50 enabled \"{ha} and ({apagada})\" rectangle 1 rectangle opacity 150 }}")
    return item("list", *s, "}", area(x, 111, 238, 264), "hidehighlight", "rowheight 56", f'table "{tabela}"', f"var {var}", "scrollbar 'UI2ROLA'", *acoes)


def compra_venda():
    vende = 'enabled "not storeScreen:IsContainer()"'
    s = rotulo("lua \"checkContainerText('STORE_LABEL', 'CONTAINER_TITLE')\"", 162, 83, 184, 18, "text point 10")
    s += rotulo('"GROUP_LABEL"', 428, 83, 184, 18, "text point 10")
    s += item("button", "area 444 104 20 29", 'enabled "storeScreen:IsContainer()"', "bam UI2TUDO", "action \"ui2TudoDaLoja()\"")
    s += item("button", "area 785 104 20 29", "bam UI2TUDO", "action \"ui2TudoDoGrupo()\"")
    s += loja_custo("storeScreen:GetStoreCost()", 138, "COST_LABEL", vende) + loja_custo("storeScreen:GetGroupCost()", 403, "PRICE_LABEL", vende)
    s += loja_lista(134, "ui2Loja(store.storeItems, 6)", "storeItemsVar", CHEIA, (f"{CHEIA} ~= nil and not storeScreen:IsContainer()", f"{CHEIA}.value"),
                    f"{CHEIA}.valid == 0 and {CHEIA}.highlight == 0",
                    "action", lua("local v = store.storeItems[storeItemsVar]\nif v then\n\tlocal marca = v.highlight ~= 1\n"
                                  "\tstoreScreen:SelectStoreItem(storeItemsVar - 1, marca)\n\tif marca and storeScreen:IsContainer() and v.maxCount > 1 then\n"
                                  "\t\tstoreScreen:SetStoreItemCount(storeItemsVar - 1, v.maxCount)\n\tend\nend"),
                    "actionalt", lua("if store.storeItems[storeItemsVar] then\n\tshowItemDescription(store.storeItems[storeItemsVar], 2)\nend"),
                    "actionDbl", lua("local v = store.storeItems[storeItemsVar]\nif v and v.valid ~= 0 and v.maxCount > 1 then\n"
                                     "\tpopupRequester(v.maxCount, storeSplitStack, storeScreen:IsContainer())\nend"),
                    nome=f"{CHEIA}.label",
                    icone=f'icon lua "{CHEIA}.item.icon" tint lua "{CHEIA}.item.tint" usages lua "getItemUsages()" count lua "{CHEIA}.amountSelected"')
    s += loja_lista(400, "ui2Loja(store.groupItems, 6)", "storeGroupItemsVar", MINHA, (f"{MINHA} ~= nil and not storeScreen:IsContainer()", f"{MINHA}.value"),
                    f"{MINHA}.valid == 0 and {MINHA}.item.isBag ~= 1",
                    "action", lua("local v = store.groupItems[storeGroupItemsVar]\nif v == nil then\n\treturn\nend\nif v.item.isBag == 1 then\n"
                                  "\tshowItemDescription(v, 1)\n\titemDescRightButtonAction()\nelseif v.valid ~= 0 then\n\tif v.highlight ~= 1 then\n"
                                  "\t\tui2EscolheGrupo(v, storeGroupItemsVar)\n\telse\n\t\tstoreScreen:SelectGroupItem(storeGroupItemsVar - 1, false)\n\tend\nend"),
                    "actionalt", lua("if store.groupItems[storeGroupItemsVar] then\n\tshowItemDescription(store.groupItems[storeGroupItemsVar], 1)\nend"),
                    "actionDbl", lua("local v = store.groupItems[storeGroupItemsVar]\nif v and v.valid ~= 0 then\n\tlocal n = v.item.count\n"
                                     "\tif n <= 1 then n = v.numInStock or 0 end\n\tif n > 1 then popupRequester(n, groupSplitStack, true) end\nend"),
                    nome=f"{MINHA}.label",
                    icone=f'icon lua "{MINHA}.item.icon" tint lua "{MINHA}.item.tint" usages lua "{MINHA}.item.usages" count lua "{MINHA}.count"')
    s += item("button", area(668, 123, 109, 59), "encumbrance")
    s += botao("lua \"checkContainerText('BUY_BUTTON', 'TO_BACKPACK_BUTTON')\"", 663, 191, "storeScreen:OnBuyItemButtonClick()",
               'clickable lua "storeScreen:IsBuyItemButtonClickable() and storeScreen:GetStoreCost() <= game:GetPartyGold()"')
    s += botao("lua \"checkContainerText('SELL_BUTTON', 'TO_CONTAINER_BUTTON')\"", 663, 220, "storeScreen:OnSellItemButtonClick()",
               'clickable lua "storeScreen:IsSellItemButtonClickable()"', ciclo=1)
    s += botao('"STEAL_BUTTON"', 663, 249, "ui2Rouba()", 'enabled "(not storeScreen:IsContainer()) and storeScreen:IsStealEnabled()"', 'clickable lua "canSteal()"', ciclo=2)
    s += botao('"CLOSE_CONTAINER_BUTTON"', 663, 249, "storeScreen:OnCloseBagButtonClick()", 'enabled "storeScreen:IsCloseBagButtonClickable()"', ciclo=2)
    return LOJA_LUA + loja("STORE_BUYSELL", "UI2LVEND", "lua \"checkContainerText('BUY_SELL_TITLE','CONTAINER_TITLE')\"", "storeScreen:UpdateBuySellPanel()\nuvRupVista = nil",
                             s + item("label", "area 0 0 1 1", "text lua \"uvRupLoja and uvRupLoja() or ''\"", "text style 'normal'"))  # no onOpen a loja ainda nao tem nome


def identificar():
    s = rotulo('"GROUP_LABEL"', 141, 83, 225, 18, "text point 10") + loja_custo("storeScreen:GetIdentifyCost()")
    s += loja_lista(134, "ui2LojaIdent()", "identifyItemsVar", "ui2Item()", None, None,
                    "action", lua("local k = ui2Ident[identifyItemsVar]\nif k then\n\tstoreScreen:SelectIdentifyItem(k - 1, store.identifyItems[k].highlight ~= 1)\nend"),
                    nome="ui2Item().label", icone='icon lua "ui2Item().item.icon" tint lua "ui2Item().item.tint"')
    s += botao('"IDENTIFY_BUTTON"', 663, 123, "local ks = {}\nfor k, v in pairs(store.identifyItems) do\n\tif v.highlight == 1 then table.insert(ks, k) end\nend\n"
               "storeScreen:OnIdentifyItemButtonClick()\nfor _, k in pairs(ks) do\n\tlocal i = store.identifyItems[k].item\n"
               "\tidentifyText = trim(identifyText .. '\\n\\n' .. '^0xFF60C8F0' .. i.name .. '^-\\n' .. i.description)\nend",
               'clickable lua "storeScreen:IsIdentifyItemButtonClickable() and storeScreen:GetIdentifyCost() <= game:GetPartyGold()"')
    return loja("STORE_IDENTIFY", "UI2LIDEN", '"IDENTIFY_TITLE"', "storeScreen:UpdateIdentifyPanel()\nstore.identifyText = ''", s + loja_texto("identifyText"))


def doar():
    s = rotulo('"ENTER_DONATION_LABEL"', 141, 83, 225, 18, "text point 10") + rotulo('lua "getUiString(\'DONATE_TITLE\')"', 138, 387, 125, 20, "text point 10")
    s += item("label", "area 179 160 290 249", "bam UI2PRATO", 'frame lua "getDonationFrame()"')
    s += item("edit", 'name "storeDonateAmountEditArea"', area(285, 385, 80, 24), "var storeDonateAmountEdit", 'text style "edit"', "text point 12", "text align center center",
              "maxlines 1", "action", lua("-- so algarismos\nif tonumber(letter_pressed) ~= nil or not letter_pressed then\n\treturn 1\nelse\n\treturn 0\nend"))
    for x, inverso, quadro in ((278, "reverseButtonPosition", "1 or 3"), (323, "not reverseButtonPosition", "0 or 4")):
        s += item("button", f"area {x} 426 45 42", "bam GUIOSW", f'clickable lua "isStorePlusMinusButtonClickable({inverso})"',
                  f'sequence lua "reverseButtonPosition and {quadro}"', "action", lua(f"storePlusMinusButtonClick({inverso})"), "actionHold",
                  lua(f"storePlusMinusButtonClick({inverso})"))
    s += botao('"DONATE_BUTTON"', 663, 123, "storeScreen:OnDonateButtonClick()", 'clickable lua "storeScreen:IsDonateButtonClickable()"')
    return loja("STORE_DONATE", "UI2LDOAR", '"DONATE_TITLE"', "storeScreen:UpdateDonatePanel()\nstore.donateText = ''", s + loja_texto("store.donateText"))


def quartos():
    s = rotulo("lua \"'Qualidade do quarto'\"", 141, 83, 225, 18, "text point 10") + loja_custo("storeScreen:GetRoomCost()")
    for i, nome in enumerate(("peasant", "merchant", "noble", "royal")):
        x, y, n = 123 * (i % 2), 136 * (i // 2), i + 1
        pode = f'clickable lua "storeScreen:IsRoomTypeClickable({n})"'
        s += item("button", area(136 + x, 114 + y, 112, 95), "bam UI2QUART", f"sequence {i}", pode, "action",
                  lua(f"storeScreen:SetRoomType({n})\nselectedRoom = Infinity_FindUIItemByName('BUTTON_room_{nome}')"))
        s += item("button", f'name "BUTTON_room_{nome}"', area(133 + x, 216 + y, 117, 25), "bam UI2BTN", f"sequence {i % 3}", f'text "{nome.upper()}_BUTTON"',
                  'text style "button"', "text point 10", f'glow lua "storeScreen:GetRoomType() == {n}"', pode, f'action "storeScreen:SetRoomType({n})"')
    s += botao('"RENT_BUTTON"', 663, 123, "storeScreen:OnRentRoomButtonClick()",
               'clickable lua "storeScreen:GetRoomType() > 0 and storeScreen:GetRoomCost() <= game:GetPartyGold()"')
    return loja("STORE_ROOMS", "UI2LQUAR", '"ROOMS_TITLE"', "storeScreen:SetRoomType(0)\nstoreScreen:UpdateRentRoomPanel()\nstore.roomText = ''", s + loja_texto("store.roomText"))


def curas():
    v = "store.healingSpells[rowNumber]"
    s = rotulo('"STORE_LABEL"', 141, 83, 225, 18, "text point 10") + loja_custo("storeScreen:GetSpellCost()")
    s += loja_lista(134, "ui2Loja(store.healingSpells, 6)", "healingSpellsVar", v, (f"{v} ~= nil", f"{v}.value"), f"{v}.valid == 0 or {v}.value > game:GetPartyGold()",
                    "action", lua("local v = store.healingSpells[healingSpellsVar]\nif v == nil then\n\treturn\nend\nif v.highlight == 1 then\n"
                                  "\tstoreScreen:SelectSpellItem(healingSpellsVar - 1, false)\n\tstore.spellText = ''\n"
                                  "elseif v.valid == 1 and v.value <= game:GetPartyGold() then\n\tstoreScreen:SelectSpellItem(healingSpellsVar - 1, true)\nend"),
                    "actionAlt", lua("local v = store.healingSpells[healingSpellsVar]\nif v then\n\tpopupDetails(16189, v.name, v.description, v.icon)\nend"),
                    nome=f"Infinity_FetchString({v}.name)", icone=f'icon lua "{v}.icon" tint lua "{v}.tint"')
    s += botao('"BUY_BUTTON"', 663, 123, "storeScreen:OnBuySpellButtonClick()\nstore.spellText = ''", 'clickable lua "storeScreen:GetSpellCost() > 0"')
    return loja("STORE_HEALING", "UI2LIDEN", '"HEALING_TITLE"', "storeScreen:UpdateBuySpellPanel()", s + loja_texto("store.spellText"))


def bebidas():
    v = "store.drinks[rowNumber]"
    s = rotulo('"COST_LABEL"', 135, 83, 50, 18, "text point 9") + rotulo('"DRINKS_TITLE"', 199, 83, 166, 18, "text point 10")
    s += rotulo('"RUMORS_LABEL"', 407, 83, 225, 18, "text point 10")
    s += item("list", "column { width 100", "\tlabel { area 0 0 279 49 bam UI2LBEB frame lua \"rowNumber == selectedDrinks and 1 or 0\" }",
              f"\tlabel {{ area 4 6 58 34 enabled \"{v} ~= nil\" text lua \"{v}.value\" text style 'gold' text point 10 text align center center }}",
              f"\tlabel {{ area 84 3 186 40 enabled \"{v} ~= nil\" text lua \"{v}.name\" text style 'normal' text point 11 text align center center }}",
              f"\tlabel {{ area 0 1 278 44 enabled \"{v} ~= nil and ({v}.valid == 0 or {v}.value > game:GetPartyGold())\" rectangle 1 rectangle opacity 150 }}", "}",
              area(134, 109, 238, 307), "hidehighlight", "rowheight 49", 'table "ui2Loja(store.drinks, 8)"', "var storeDrinksVar", "scrollbar 'UI2ROLA'", "action",
              lua("local v = store.drinks[storeDrinksVar]\nif v == nil then\n\treturn\nend\nif selectedDrinks == storeDrinksVar then\n\tselectedDrinks = 0\n"
                  "elseif v.valid == 1 and v.value <= game:GetPartyGold() then\n\tselectedDrinks = storeDrinksVar\nend"))
    s += botao("lua \"'BEBER'\"", 663, 123, "storeScreen:OnBuyDrinkButtonClick(selectedDrinks - 1)\nif store.drinks[selectedDrinks].value > game:GetPartyGold() then\n"
               "\tselectedDrinks = 0\nend",
               'clickable lua "selectedDrinks ~= 0 and store.drinks[selectedDrinks] ~= nil and store.drinks[selectedDrinks].value <= game:GetPartyGold()"')
    s += item("label", "area 584 150 132 90", 'mosaic lua "store.qualityIcon"')
    return loja("STORE_DRINKS", "UI2LBEBE", '"DRINKS_TITLE"', "storeScreen:UpdateBuyDrinksPanel()\nstore.drinkText = ''", s + loja_texto("store.drinkText", 192))


def loja_paginas():
    """GUISTBBB: as quatro placas da esquerda e o Pronto. Abre primeiro e fica por baixo das paginas."""
    s = item("label", "area 0 0 1 1") + item("label", "area 1023 553 1 1")
    s += item("label", area(0, 0, 126, 433), "mosaic UI2LLADO") + item("label", area(650, 380, 150, 53), "mosaic UI2LPE")
    s += botao('"DONE_BUTTON"', 663, 384, "storeScreen:OnMainDoneButtonClick()", "on escape")
    for i in range(4):
        dica = "getBuySellTooltip()" if i == 0 else f"Infinity_FetchString(storeScreen:GetPanelButtonToolTip({i}))"
        s += item("button", f"name 'BUTTON_storechooser_{i}'", area(24, 78 + 85 * i, 81, 77), f'enabled "storeScreen:GetPanelButtonEnabled({i})"', "bam UI2LABA",
                  "highlightgroup storePanelButtonHighlightGroup", f'sequence lua "storeScreen:GetPanelButtonSequence({i})"', f'tooltip lua "{dica}"',
                  f'action "setStoreMainPanel({i})"')
    return menu("STORE_CHOOSER", s, *TELA, "onOpen",
                lua("identifyText = ''\nlocal nome = storeScreen:GetMenuName(storeCurMenuId)\nInfinity_PushMenu(nome)\npushSidebars()\n"
                    "storePanelButtonHighlightGroup = Infinity_FindUIItemByName('BUTTON_storechooser_' .. storeScreen:GetPanelButtonId(storeCurMenuId))"),
                "onClose", lua("Infinity_PopMenu(storeScreen:GetMenuName(storeCurMenuId))\npopSidebars()"))


def console():
    """O console da LeUI, acima da faixa: embaixo, a lista de mensagens que ele mesmo abre por cima engolia o clique no campo."""
    s = item("label", "area 0 0 811 50", "bam GUWBTP20")
    s += item("edit", 'name "luaEditArea"', "area 12 8 790 24", "var luaEdit", "scrollbar 'GUISCRC'", 'text style "edit"', "fill 112 111 111 64", "text useFontZoom 0", "action",
              lua("if (key_pressed == 13) then\n\tupdateLuaHistory()\n\tsaveLuaHistory()\n\tInfinity_LuaConsoleInput(luaEditObjectId,luaEditDebugDump)\n\treturn -1\nend\n"
                  "if (key_pressed == 27) then\n\treturn 0\nend\nreturn 1"))
    s += item("button", "area 816 6 32 32", "bam ROUNDBUT", "toggle luaEditShowHistoryList", "action",
              lua("if(luaEditShowHistoryList == 0) then\n\tInfinity_PopMenu('luaHistoryMenu',0,0)\nelse\n\tInfinity_PushMenu('luaHistoryMenu',0,0)\nend"))
    for t, f in (("up", "Up"), ("down", "Down")):
        s += item("button", 'enabled "Infinity_TextEditHasFocus()"', f"on {t}", f'action "luaEditHistory{f}()"')
    return menu("cheatConsole", s, "align center bottom", "offset 0 -214", "ignoreEsc", "onOpen",
                lua("Infinity_PushMenu('WORLD_MESSAGES')\nInfinity_PushMenu('cheatMenu', 0, 0)\nluaEdit = ''\nluaEditShowHistoryList = 0\nloadLuaHistory()\n"
                    "Infinity_FocusTextEdit('luaEditArea')"), "onClose", lua("Infinity_PopMenu('cheatMenu', 0, 0)\nInfinity_PopMenu('luaHistoryMenu', 0, 0)"))


def historico():
    s = item("label", "area 0 0 808 300", "bam GUWBTP30")
    s += item("list", 'column { width 100 label { area 0 0 -1 -1 text lua "luaEditHistory[rowNumber]" text style "list" } }', "area 20 10 400 298", "rowheight 24",
              "var luaEditHistoryListSelected", 'table "luaEditHistory"', "scrollbar 'GUISCRC'", 'action "luaEdit = luaEditHistory[luaEditHistoryListSelected]"')
    return menu("luaHistoryMenu", s, "align right bottom", "offset 500 -246")


def aviso():
    """"Seu diario foi atualizado": o mesmo aviso do jogo, com a pedra no lugar da moldura de cobre do motor (P100)."""
    s = item("label", "area 0 0 500 140", "mosaic UI2AVISO")
    s += item("label", "area 92 12 348 26", 'text lua "getTitleString()"', 'text style "label"', "text align left center", "text point 14", "text color C")
    rola = ("scrollbar 'GUISCRC'", 'scrollbar hide lua "1"')
    s += item("text", "area 92 36 350 26", 'text lua "getSubtitleString()"', 'text style "label"', "text align left top", "text point 14", "text color D", *rola)
    s += item("text", "area 20 64 460 62", 'text lua "getBodyString()"', 'text style "normal"', "text align left top", *rola,
              "action", lua("if(sidebarsGreyed ~= 1) then\n\twasPaused = worldScreen:CheckIfPaused()\n\te:GetActiveEngine():OnLeftPanelButtonClick(2)\nend"),
              'actionEnter "hoverPopup = true"', 'actionExit "hoverPopup = false"')
    s += item("label", "area 14 12 72 55", "bam GUILS10", "sequence 2", "frame 0")
    s += item("button", "bam GUIOSW", "on escape", "area 440 16 45 42", "sequence 2",
              "action", lua("local tf = next(textflashes)\ntextflashes[tf] = nil"))
    return menu("textflash", s, "opacity lua 'hoverPopup and 1 or getOpacityForInfoBlock(1000)'", "enabled 'hoverPopup and 1 or getOpacityForInfoBlock(1000) ~= 0'",
                "align center top", "offset 0 10")


def vazio(nome):
    return menu(nome, item("label", "area 0 0 1 1"), *BAIXO)  # o motor recusa menu sem nenhum item


def menus():
    import iwd2_criacao  # elas usam as pecas daqui
    import iwd2_talentos
    r = {n: vazio(n) for n in ("LEFT_SIDEBAR_BOTTOM", "LEFT_SIDEBAR_HIDDEN", "RIGHT_SIDEBAR_BOTTOM", "RIGHT_SIDEBAR_HIDDEN")}
    r.update(LEFT_SIDEBAR=esquerda(), RIGHT_SIDEBAR=direita(), WORLD_LEVEL_UP_BUTTONS=subir_nivel(), WORLD_ACTIONBAR=acoes(), WORLD_MESSAGES=mensagens(), INVENTORY=inventario(), ITEM_DESCRIPTION=descricao(),
             ITEM_ABILITIES=habilidades(), CHARACTER_COLOR=cores(), CHARACTER=ficha(), CHARACTER_INFORMATION=informacao(),
             MAGE=mago(), PRIEST=sacerdote(), SPELL_DESCRIPTION=magia(), MAGE_CHOOSE_CONTINGENCY=sequencia(), MAGE_CONTINGENCY=preparadas(),
             WORLD_CONTAINER=recipiente(), WORLD_QUICKLOOT=saque(), WORLD_DEATH=morte(), WORLD_DIALOG=dialogo(), WORLD_DIALOG_CONFIRM=continuar(),
             JOURNAL=diario(), EDIT_JOURNAL=anotar(), UV_GUIA=guia(), UV_TALENTOS=iwd2_talentos.talentos(), AREA_MAP=mapa(), AREA_MAP_TITLE=mapa_painel(), NOTE_ADD=nota(), WORLD_MAP=mundi(),
             ESC_MENU=opcoes(), OPTIONS_GAMEPLAY=opcao_jogo(), OPTIONS_AUTOPAUSE=opcao_pausa(), OPTIONS_GRAPHICS=opcao_imagem(),
             OPTIONS_SOUND=opcao_som(), OPTIONS_CHARACTER_SOUND=opcao_vozes(), OPTIONS_FEEDBACK=opcao_mensagens(), OPTIONS_KEYBINDINGS=opcao_teclas(),
             OPTIONS_LANGUAGE=opcao_lingua(), OPTIONS_UVTODAS=opcao_todas(), START_OPTIONS=opcoes_do_inicio(),
             CHAPTER=capitulo(), LOAD=saves("LOAD"), SAVE=saves("SAVE"), SAVE_NEWSAVE=nome_do_save(),
             STORE_BUYSELL=compra_venda(), STORE_IDENTIFY=identificar(), STORE_DONATE=doar(), STORE_ROOMS=quartos(), STORE_HEALING=curas(),
             STORE_DRINKS=bebidas(), STORE_CHOOSER=loja_paginas(), textflash=aviso(), cheatConsole=console(), luaHistoryMenu=historico(), **iwd2_criacao.menus())
    return r


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    novos = menus()
    if argv == ["--conferir"]:
        ruins = [n for n, s in novos.items() if not (PASTA / f"{n}.menu").is_file() or (PASTA / f"{n}.menu").read_text(encoding="utf-8") != s]
        print("diferentes:", *ruins) if ruins else print(f"{len(novos)} menus iguais ao gerador")
        return 1 if ruins else 0
    if argv:
        print(__doc__)
        return 2
    PASTA.mkdir(parents=True, exist_ok=True)
    for n, s in novos.items():
        (PASTA / f"{n}.menu").write_text(s, encoding="utf-8")
    print(f"{len(novos)} menus em {PASTA}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
