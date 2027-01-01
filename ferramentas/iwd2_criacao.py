"""As telas da criacao de personagem e de subir de nivel com as janelas GUICG do Icewind Dale 2 (P83). Usado pelo iwd2_menus.py.

GUICG/0 e a pagina inteira (1024x768): retrato a esquerda, passos no meio, texto a direita. As outras sao janelas de 530x515 em (252, 61) por cima dela;
os dois botoes de baixo caem no lugar dos dois do meio da pagina. Fora da criacao (subir de nivel, classe dupla) a pagina vai por baixo, em ui2Fundo.
"""
from iwd2_menus import area, botao, e, item, lua, menu, rotulo, tecla

EM = (e(252), e(61))
CANTOS = item("label", "area 0 0 1 1") + item("label", "area 1023 767 1 1")
SOLTO = "createCharScreen:IsDoneButtonClickable()"
PRONTO, VOLTA = "createCharScreen:OnDoneButtonClick()", "createCharScreen:OnCancelButtonClick()"
SAI = "Infinity_PopMenu()\n"
CRIACAO_LUA = """`
-- fora da criacao nao ha pagina por baixo da janela: ela desenha a propria
function ui2SemPagina()
	return not (Infinity_IsMenuOnStack('CHARGEN') or Infinity_IsMenuOnStack('CHARGEN_DUALCLASS'))
end
function ui2RetratoCg()
	local c = characters and characters[currentID]
	return c and c.portrait or ''
end
-- grade de magias de seis por linha
function ui2Grade(t)
	return makeTable(math.max(4, math.ceil(#t / 6)))
end
function ui2NaGrade(linha, coluna)
	return (linha - 1) * 6 + coluna
end
-- a equipe do Rafael abre a lista dos prontos, sempre nesta ordem (P97); os outros ficam como o jogo os da
function ui2EquipePrimeiro()
	local lugar = {}
	for i, v in ipairs(character_select) do
		lugar[v] = 100 + i
		for k, n in ipairs({'Rafael Parise', 'Elowen Aster', 'Valkyrja Hilde', 'Astrid Siefried', 'Kaira Solveig', 'Boddil Gunnhildr',
			'Rafael Parise', 'Elowen Aster', 'Valkyrja Seamfinder', 'Astrid Ironthew', 'Kaira Underbough', 'Bodil Hornraven'}) do -- os nomes de antes e os de hoje
			if v.name:sub(1, #n) == n then lugar[v] = (k - 1) % 6 + 1 end
		end
	end
	table.sort(character_select, function(a, b) return lugar[a] < lugar[b] end)
end
`
"""


def pagina(titulo, sub="", *extra):
    """GUICG/0: o fundo inteiro e as duas placas do alto."""
    s = item("label", "area 0 0 1024 768", "mosaic UI2CG", *extra) + rotulo(titulo, 174, 22, 452, 29, *extra, estilo="title")
    return s + (rotulo(sub, 173, 65, 453, 20, "text point 11", *extra) if sub else "")


def janela(arte, titulo, placa="LEVEL_UP_TITLE"):
    """placa: o titulo da pagina que ela mesma desenha quando nao ha criacao por baixo"""
    so = 'enabled "ui2SemPagina()"'
    s = CANTOS + pagina(f'"{placa}"', "", so)
    s += item("label", area(23, 151, 210, 330), so, 'bitmap lua "ui2RetratoCg()"')
    s += item("label", f"area {EM[0]} {EM[1]} 678 659", f"mosaic {arte}")
    return s + rotulo(titulo, 8, 3, 360, 22, "text point 12", em=EM)


def explica(texto, *extra):
    return item("text", area(318, 92, 208, 326, *EM), f"text {texto}", 'text style "normal"', "text align left top", "pad 0 0 16 0", "scrollbar 'UI2ROLA'", *extra)


def fecho(pronto, volta, solto=SOLTO, texto='"DONE_BUTTON"', voltar='"BACK_BUTTON"'):
    trava = f'clickable lua "{solto}"' if solto else ""
    s = item("button", "on return", trava, "action", lua(pronto)) + tecla("escape", volta)
    s += botao(voltar, 90, 489, volta, em=EM) + botao(texto, 226, 489, pronto, trava, em=EM, ciclo=1)
    return s


def monta(nome, corpo, abre="", fecha=True, som=True, *cabeca):
    s = "Infinity_PlaySound('GAM_03')\n" if som else ""
    return menu(nome, corpo, "align center center", "modal", "ignoreesc", *cabeca, *(("onOpen", lua(s + abre)) if s + abre else ()),
                *(("onClose", lua("Infinity_PlaySound('GAM_04')")) if fecha and som else ()))


def escolhe(tabela, var, texto, acao, *extra, y=52, h=412, em=EM, x=22, ponto=11):
    """Coluna de botoes GBTNLRG que rola; o escolhido fica aceso."""
    return item("list", "column { width 100", f"\tlabel {{ area 0 0 324 41 bam UI2GRA sequence 0 frame lua \"rowNumber == {var} and 2 or 0\" }}",
                f"\tlabel {{ area 8 0 308 41 text lua \"{texto}\" text style 'button' text point {ponto} text align center center }}", "}",
                f"area {em[0] + e(x)} {em[1] + e(y)} 345 {e(h)}", "rowheight 45", "hidehighlight", f'table "{tabela}"', f"var {var}", "scrollbar 'UI2ROLA'", *extra,
                "action", lua(acao))


def nome_de(tabela):
    return f"Infinity_FetchString({tabela}[rowNumber].name)"


def genero():
    """O IWD2 comeca pelo genero, com as duas pinturas; a LeUI pulava esta janela."""
    s = janela("UI2CGSEX", '"GENDER_BUTTON"')
    for n, yp, yb, t in ((1, 55, 210, "Masculino"), (2, 251, 406, "Feminino")):
        faz = f"gender = {n}\nui2Genero = {n}\ncreateCharScreen:OnGenderSelectButtonClick({n})"
        s += item("button", area(24, yp, 249, 147, *EM), "action", lua(faz))
        s += item("button", area(22, yb, 253, 32, *EM), "bam UI2GRA", "sequence 0", f'frame lua "ui2Genero == {n} and 2 or 0"', f"text lua \"'{t}'\"",
                  'text style "button"', "text point 11", "action", lua(faz))
    s += explica('lua "Infinity_FetchString(17236)"') + fecho(SAI + PRONTO, SAI + VOLTA, "ui2Genero ~= nil")
    return monta("CHARGEN_GENDER", s, "ui2Genero = nil")


def retrato():
    """GUICG/11: o retrato com as setas; a lista de todos fica na caixa da direita."""
    # quem usa um rosto fora da lista (companheiros) abre com o primeiro dela marcado: sem escolher nada, o Pronto nao troca (P83)
    aceita = "if ui2SemRosto then\n\t" + (SAI + VOLTA).replace("\n", "\n\t") + "\nelse\n\tsetCurrentPortrait(selPortrait)\n\t" + (SAI + PRONTO).replace("\n", "\n\t") + "\nend"
    ant = "ui2SemRosto = false\nselPortrait = selPortrait - 1\nif selPortrait < 1 then\n\tselPortrait = #portraitTable\nend\nscrollPortrait = nil"
    seg = "ui2SemRosto = false\nselPortrait = selPortrait + 1\nif selPortrait > #portraitTable then\n\tselPortrait = 1\nend\nscrollPortrait = nil"
    s = janela("UI2CGRET", '"APPEARANCE_TITLE"', "CUSTOMIZE_TITLE")
    s += item("label", area(43, 54, 210, 330, *EM), 'bitmap lua "portraitTable[selPortrait]"')
    s += item("button", area(8, 197, 27, 46, *EM), "bam UI2PORTA", "sequence 0", "action", lua(ant))
    s += item("button", area(260, 197, 27, 46, *EM), "bam UI2PORTA", "sequence 1", "action", lua(seg))
    s += rotulo("lua \"getPortrait(selPortrait) .. '   ' .. selPortrait .. '/' .. #portraitTable\"", 22, 394, 253, 32, "text point 11", em=EM, estilo="normal")
    s += item("list", "column { width 100", "\tlabel { area 2 2 57 90 bitmap lua \"portraitTable[rowNumber]\" }",
              *(f"\tlabel {{ enabled \"selPortrait {c} rowNumber\" area 66 0 176 94 text lua \"getPortrait(rowNumber)\" text style 'normal' text color {k} text align left center }}"
                for c, k in (("==", "S"), ("~=", "D"))), "}", area(317, 92, 208, 326, *EM), "rowheight 94", "hidehighlight",
              'table "portraitTable"', "var selPortrait", "action", lua("ui2SemRosto = false"), "scrollbar 'UI2ROLA'", 'scrollbar func "portraitScroll"')
    s += tecla("'left'", ant) + tecla("'right'", seg)
    for t, n in (("up", -1), ("down", 1), ("pageup", -4), ("pagedown", 4)):
        s += tecla(t, f"scrollPortrait = {n}")
    s += fecho(aceita, SAI + VOLTA, "")
    abre = """portraitTable = {}
selPortrait = 0
local primeiro = createCharScreen:GetCurrentPortrait():upper()
local sexo, atual = gender == 1 and 'M#' or 'F#', primeiro
if CurrentlyInGame() then
	sexo = characters[currentID].gender == 15729749 and 'M#' or 'F#'
	atual = characters[currentID].portrait
end
local p = primeiro
repeat
	local dele = p:sub(1, 2)
	if (dele ~= 'M#' and dele ~= 'F#') or dele == sexo then
		table.insert(portraitTable, p)
		if comparePortrait(p, atual) then selPortrait = #portraitTable end
	end
	createCharScreen:IncCurrentPortrait()
	p = createCharScreen:GetCurrentPortrait():upper()
until p == primeiro
ui2SemRosto = selPortrait == 0 and CurrentlyInGame()
if selPortrait == 0 then selPortrait = 1 end
scrollPortrait = selPortrait - 1"""
    return monta("CHARACTER_PORTRAIT", s, abre)


def raca():
    s = janela("UI2CGLIS", 'lua "getRaceSubraceTitle(getSubrace)"')
    s += escolhe("chargen.races", "currentChargenRace", nome_de("chargen.races"),
                 "if currentChargenRace ~= zZchgenRaceRow then currSubrace = 10 end\nif chargen.races[currentChargenRace] then\n"
                 "\tcreateCharScreen:OnRaceSelectButtonClick(chargen.races[currentChargenRace].id)\n\tzZchgenRaceRow = currentChargenRace\nend",
                 'enabled "getSubrace == 0"', h=364)
    s += escolhe("sbSubraceData", "currChargenSubrace", "Infinity_FetchString(sbSubraceData[rowNumber][1])",
                 "local x = sbSubraceData[currChargenSubrace or 0]\nif x then\n\tcurrSubrace = x[3]\nelse\n\tcurrChargenSubrace, currSubrace = nil, 10\nend", 'enabled "getSubrace == 1"')
    s += explica('lua "SubRaceAndRaceOrGeneralHelp(currSubrace)"', 'enabled "getSubrace == 0"')
    s += explica('lua "SubRaceOrGeneralHelp(sbSubraceData[currChargenSubrace or 0] and currChargenSubrace or nil)"', 'enabled "getSubrace == 1"')
    s += botao('lua "uvSubNome()"', 22, 427, "createSubraceTable(chargen.races[currentChargenRace].id)\ngetSubrace = 1\ncurrChargenSubrace = 1",
               'enabled "getSubrace == 0"', 'clickable lua "zzSubrClaickable()"', em=EM, arte="UI2GRA", ciclo=1)
    s += fecho("uvSubPronto()", "uvSubVolta()", f"{SOLTO} and currentChargenRace")
    return monta("CHARGEN_RACE", s, "currChargenSubrace = nil\ncurrSubrace = 10\nzZchgenRaceRow = -1\ncurrentChargenRace = nil")


def classe():
    s = janela("UI2CGLIS", '"CLASS_TITLE"')
    s += escolhe("chargen.class", "currentChargenClass", nome_de("chargen.class"),
                 "createCharScreen:OnClassSelectButtonClick(0)\nif chargen.class[currentChargenClass] then\n"
                 "\tcreateCharScreen:OnClassSelectButtonClick(chargen.class[currentChargenClass].id)\nelse\n\tcurrentChargenClass = nil\nend")
    s += explica('lua "classOrGeneralHelp()"')
    s += fecho(SAI + PRONTO, SAI + f"if createCharScreen:GetCurrentStep() ~= const.STEP_DUALCLASS_CLASS then\n\t{VOLTA}\nend", f"{SOLTO} and currentChargenClass")
    return monta("CHARGEN_CLASS", s, "currentChargenClass = nil\ncurrentChargenKit = nil")


def kit():
    s = janela("UI2CGLIS", '"CLASS_KIT_TITLE"')
    s += escolhe("chargen.kit", "currentChargenKit", nome_de("chargen.kit"),
                 "if chargen.kit[currentChargenKit] then\n\tcreateCharScreen:OnKitSelectButtonClick(chargen.kit[currentChargenKit].id)\nelse\n\tcurrentChargenKit = nil\nend")
    s += explica('lua "kitOrGeneralHelp()"') + fecho(SAI + PRONTO, SAI + VOLTA, f"{SOLTO} and currentChargenKit")
    return monta("CHARGEN_KIT", s, "currentChargenKit = 1")


def tendencia():
    s = janela("UI2CGLIS", '"ALIGNMENT_TITLE"')
    s += escolhe("chargen.alignment", "currentChargenAlignment", nome_de("chargen.alignment"),
                 "createCharScreen:OnAlignmentSelectButtonClick(0)\nif chargen.alignment[currentChargenAlignment] then\n"
                 "\tcreateCharScreen:OnAlignmentSelectButtonClick(chargen.alignment[currentChargenAlignment].id)\nelse\n\tcurrentChargenAlignment = nil\nend")
    s += explica('lua "alignmentOrGeneralHelp()"') + fecho(SAI + PRONTO, SAI + VOLTA, f"{SOLTO} and currentChargenAlignment")
    return monta("CHARGEN_ALIGNMENT", s, "currentChargenAlignment = nil")


def segura(corpo, antes=""):
    """action e actionUpdate da LeUI: um clique soma um; segurar mais de 10 quadros vai somando."""
    dentro = "\n".join("\t" + x for x in corpo.split("\n"))
    return ("action", lua(f"{antes}if ticksStarting <= 10 then\n{dentro}\nend\ncellNumber = nil\nticksPassed = 0\nticksStarting = 0"),
            "actionUpdate", lua(f"{antes}ticksStarting = ticksStarting + 1\nif ticksStarting > 10 then\n{dentro}\nend"))


def mais_menos(mais, menos, *extra, larg=8):
    """As colunas 2 e 3 de uma linha: os botoes + e - do IWD2. mais e menos = o quadro de cada um."""
    ex = " ".join(extra)
    return tuple(f"column {{ width {larg} label {{ area 0 0 23 45 {ex} bam {b} frame lua \"{q}\" }} }}" for b, q in (("UI2MAIS", mais), ("UI2MENOS", menos)))


def atributos():
    s = janela("UI2CGATR", '"ABILITIES_TITLE"')
    s += rotulo('"TOTAL_ROLL_NORMAL"', 27, 57, 205, 28, "text point 11", em=EM)
    s += rotulo('lua "chargen.totalRoll"', 243, 57, 30, 28, "text point 11", em=EM)
    muda = ("if cellNumber == 2 then\n\tcreateCharScreen:OnAbilityPlusMinusButtonClick(currentChargenAbility, true)\n"
            "elseif cellNumber == 3 then\n\tcreateCharScreen:OnAbilityPlusMinusButtonClick(currentChargenAbility, false)\nend")
    s += item("list", "column { width 82", "\tlabel { area 2 0 212 40 text lua \"getUiString(chargen.ability[rowNumber].name)\" text style 'label' text point 11 text align right center }",
              "\tlabel { area 228 0 42 40 text lua \"chargen.ability[rowNumber].roll\" text style 'label' text point 11 text align center center }", "}",
              *mais_menos("currentCellCheck(2)", "currentCellCheck(3)", larg=9), area(24, 91, 252, 216, *EM), "rowheight 46", "hidehighlight",
              'table "chargen.ability"', "var currentChargenAbility", *segura(muda))
    s += rotulo("lua \"'Pontos livres: ' .. chargen.extraAbilityPoints\"", 22, 312, 253, 26, "text point 11", em=EM)
    for y, t, k, acao, *ex in ((342, "REROLL", "R", "ReRoll"), (378, "STORE", "S", "Store"),
                               (414, "RECALL", "C", "Recall", 'clickable lua "createCharScreen:IsAbilityRecallButtonClickable()"')):
        s += botao(f'"{t}_BUTTON"', 22, y, f"createCharScreen:OnAbility{acao}ButtonClick()", f"on {k}", *ex, em=EM, arte="UI2GRA", ciclo=1 if t == "STORE" else 0)
    s += item("button", "on '8'", 'action "createCharScreen:OnCheatyMcCheaterson()"')
    s += explica('lua "abilityOrGeneralHelp()"') + fecho(SAI + PRONTO, SAI + VOLTA, "")
    return monta("CHARGEN_ABILITIES", s, "ticksPassed = 0\nticksStarting = 0")


PONTOS = "".join(f"\tlabel {{ area {196 + 15 * i} 16 14 14 enabled \"chargen.proficiency[rowNumber].value > {i}\" bam UI2PONTO frame 0 }}\n" for i in range(5)).rstrip()


def pericias():
    """GUICG/55 (os talentos com as cinco bolinhas) para as armas e GUICG/6 para as habilidades de ladrao, na mesma coluna."""
    s = janela("UI2CGLIS", 'lua "getProficienciesTitle()"')
    tem, sem = "#chargen.thief_skill > 0", "#chargen.thief_skill == 0"
    s += item("label", area(20, 50, 257, 39, *EM), "bam UI2CABEC")
    s += rotulo('"PROF_SLOTS_LABEL"', 27, 57, 205, 28, "text point 10", em=EM) + rotulo('lua "chargen.extraProficiencySlots"', 243, 57, 30, 28, "text point 11", em=EM)
    muda = ("local v = chargen.proficiency[currentChargenProficiency]\nif v and ((cellNumber == 2 and plusButtonClickable(currentChargenProficiency)) or "
            "(cellNumber == 3 and minusButtonClickable(currentChargenProficiency))) then\n\tlocal antes = v.value\n"
            "\tcreateCharScreen:OnProficiencyPlusMinusButtonClick(v.id, cellNumber == 2)\n\tcannotFurtherSpecialize = antes == chargen.proficiency[currentChargenProficiency].value\nend")
    for quando, h in ((tem, 185), (sem, 370)):
        s += item("list", "column { width 85", "\tlabel { area 0 0 274 46 bam UI2CGLIA }",
                  "\tlabel { area 8 2 186 42 text lua \"Infinity_FetchString(chargen.proficiency[rowNumber].name)\" text style 'normal' text align left center }", *PONTOS.split("\n"), "}",
                  *mais_menos("getPlusFrame(2)", "getMinusFrame(3)"), f'enabled "{quando}"',
                  area(24, 91, 268, h, *EM), "rowheight 46", "hidehighlight", 'table "chargen.proficiency"', "var currentChargenProficiency", "scrollbar 'UI2ROLA'",
                  *segura(muda, "currentChargenThiefSkill = nil\nif cellNumber ~= 2 and cellNumber ~= 3 then cannotFurtherSpecialize = false end\n"))
    ha = f'enabled "{tem}"'
    s += item("label", area(20, 280, 257, 39, *EM), ha, "bam UI2CABEC")
    s += rotulo('"SKILLS_LABEL"', 27, 287, 205, 28, ha, "text point 10", em=EM) + rotulo('lua "chargen.extraSkillPoints"', 243, 287, 30, 28, ha, "text point 11", em=EM)
    ladrao = ("local v = chargen.thief_skill[currentChargenThiefSkill]\nif v and createCharScreen:IsThiefSkillPlusMinusButtonClickable() and (cellNumber == 2 or cellNumber == 3) then\n"
              "\tfor i = 1, 5 do createCharScreen:OnThiefSkillPlusMinusButtonClick(v.id, cellNumber == 2) end\nend")
    pode = 'enabled "createCharScreen:IsThiefSkillPlusMinusButtonClickable()"'
    s += item("list", "column { width 85", "\tlabel { area 0 0 274 46 bam UI2CGLIN }",
              "\tlabel { area 8 2 206 42 text lua \"Infinity_FetchString(chargen.thief_skill[rowNumber].name)\" text style 'normal' text align left center }",
              "\tlabel { area 216 2 52 42 text lua \"chargen.thief_skill[rowNumber].value\" text style 'normal' text align center center }", "}",
              *mais_menos("currentCellCheck(2)", "currentCellCheck(3)", pode), ha,
              area(24, 321, 268, 144, *EM), "rowheight 46", "hidehighlight", 'table "chargen.thief_skill"', "var currentChargenThiefSkill", "scrollbar 'UI2ROLA'",
              *segura(ladrao, "currentChargenProficiency = nil\n"))
    s += explica('lua "proficiencyOrGeneralHelp()"')
    s += item("button", area(362, 428, 117, 25, *EM), 'enabled "chargen.levelingUp"', "bam UI2BTN", "sequence 0", 'text "INFORMATION_BUTTON"', 'text style "button"',
              "text point 10", 'toggle "levelUpInfoToggle"', "action", lua("currentChargenProficiency = nil\ncurrentChargenThiefSkill = nil"))
    alto = "chargen.levelingUp and createCharScreen:IsHighLevelAbilitiesButtonClickable()"
    larga = """for k, v in pairs(chargen.proficiency) do
	while plusButtonClickable(k) do
		local points = chargen.extraProficiencySlots
		createCharScreen:OnProficiencyPlusMinusButtonClick(v.id, true)
		if points == chargen.extraProficiencySlots then break end
	end
end
for k, v in pairs(chargen.thief_skill) do
	while createCharScreen:IsThiefSkillPlusMinusButtonClickable() do
		local points = chargen.extraSkillPoints
		createCharScreen:OnThiefSkillPlusMinusButtonClick(v.id, true)
		if points == chargen.extraSkillPoints then break end
	end
end
createCharScreen:OnCancelButtonClick()"""
    s += fecho(f"if {alto} then\n\tcreateCharScreen:OnHighLevelAbilitiesButtonClick()\nelseif {SOLTO} then\n\t{PRONTO}\nend", larga, f"({alto}) or {SOLTO}",
               f"lua \"getUiString(({alto}) and 'HIGH_LEVEL_ABILITIES_BUTTON' or 'DONE_BUTTON')\"")
    return monta("CHARGEN_PROFICIENCIES", s, "cannotFurtherSpecialize = false\ncurrentChargenProficiency = nil\ncurrentChargenThiefSkill = nil\nlevelUpInfoToggle = 0\n"
                 "ticksPassed = 0\nticksStarting = 0")


def grade(livro, var, quadro, clique, direito, conta="", h=340):
    """As magias em quadrados de 40, seis por linha, como no IWD2. Clique no quadrado: o numero dele fica em i."""
    cols = []
    for c in range(1, 7):
        i = f"ui2NaGrade(rowNumber, {c})"
        ha = f'enabled "chargen.choose_spell[{i}] ~= nil"'
        cols += [f"column {{ width {17 if c < 6 else 15}", f"\tlabel {{ area 0 0 51 50 bam UI2MAGQ frame lua \"{quadro.format(i=i)}\" }}",
                 f"\tlabel {{ area 0 0 51 50 {ha} bam lua \"{livro}[chargen.currentSpellLevelChoice][chargen.choose_spell[{i}].key].groundicon\" align center center }}"]
        if conta:
            cols.append(f"\tlabel {{ area 26 30 24 18 enabled \"chargen.choose_spell[{i}] ~= nil and chargen.choose_spell[{i}].count > 0\" "
                        f"text lua \"chargen.choose_spell[{i}].count\" text style 'normal' text align right bottom }}")
        cols.append("}")
    pega = f"local i = ui2NaGrade(ui2LinhaMagia, math.min(math.max(cellNumber or 1, 1), 6))\n{var} = chargen.choose_spell[i] and i or nil\nif {var} then\n"
    fim = "\nend\ncellNumber = nil"
    dentro = lambda t: "\n".join("\t" + x for x in t.split("\n"))
    return item("list", *cols, area(21, 98, 268, h, *EM), "rowheight 54", "hidehighlight", 'table "ui2Grade(chargen.choose_spell)"', "var ui2LinhaMagia",
                "scrollbar 'UI2ROLA'", "action", lua(pega + dentro(clique) + fim), "actionAlt", lua(pega + dentro(direito) + fim))


def magias(nome, titulo, abre, corpo, ajuda):
    s = janela("UI2CGLIS", titulo) + item("label", area(20, 50, 257, 39, *EM), "bam UI2CABEC")
    s += rotulo('"SPELLS_REMAINING_NORMAL"', 27, 57, 205, 28, "text point 10", em=EM) + rotulo('lua "chargen.extraSpells"', 243, 57, 30, 28, "text point 11", em=EM)
    s += corpo + explica(f'lua "{ajuda}"') + fecho(PRONTO, SAI + VOLTA, texto='lua "nextOrDone()"')
    return monta(nome, s, abre)


def aprender():
    var = "currentChargenChooseMageSpell"
    clique = (f"if not chargen.choose_spell[i].known then\n\tcreateCharScreen:OnLearnMageSpellButtonClick(i)\nend\nneedSpecialist = false\n"
              f"if chargen.extraSpells == 0 and not {SOLTO} then\n\tcreateCharScreen:OnLearnMageSpellButtonClick(i)\n\tneedSpecialist = true\nend")
    corpo = grade("spellBook", var, "ui2QuadroMagia({i})", clique, "needSpecialist = false", h=335)
    corpo += botao('lua "Infinity_FetchString(engine_mode == 0 and 24411 or 34210)"', 22, 437, "autopickSpells()", 'clickable lua "chargen.extraSpells > 0"', "text point 11",
                   em=EM, arte="UI2GRA")
    lu = """`
-- 0 solta, 2 escolhida, 3 ja conhecida, 4 da escola do especialista (P206: sem uma dessas o motor nao deixa seguir)
function ui2QuadroMagia(i)
	local m = chargen.choose_spell[i]
	return m and (m.known and 3 or m.enabled and 2 or ui2DaEscola(m) and 4) or 0
end
-- na de memorizar a borda verde fica mesmo com a magia ja memorizada, como no jogo original
function ui2QuadroMemoriza(i)
	local m = chargen.choose_spell[i]
	return m and (ui2DaEscola(m) and 4 or m.count > 0 and 2) or 0
end
function ui2DaEscola(m)
	local nivel = spellBook[chargen.currentSpellLevelChoice]
	return nivel and nivel[m.key] and nivel[m.key].specialist
end
`
"""
    return lu + magias("CHARGEN_CHOOSE_SPELLS", "lua \"getUiString(chargen.title) .. ': ' .. getUiString('LEVEL_LABEL') .. ' ' .. chargen.currentSpellLevelChoice\"",
                       f"table.sort(chargen.choose_spell, sortBySpellName)\n{var} = nil\nfor idx, spell in pairs(chargen.choose_spell) do\n\tif spell.enabled then\n"
                       "\t\tcreateCharScreen:OnLearnMageSpellButtonClick(idx)\n\tend\nend\nneedSpecialist = false", corpo, "chooseSpellOrGeneralHelp()")


def memorizar(quem, livro, ordena, ajuda, especial):
    """Clique poe mais uma, botao direito tira: o IWD2 nao tem + e - nesta janela."""
    var = f"currentChargenMemorize{quem}Spell"
    muda = f"if get{quem}Frame(i, {{}}) then\n\tcreateCharScreen:OnMemorize{quem}SpellButtonClick(i, {{}})\nend"
    quadro = "ui2QuadroMemoriza({i})" if quem == "Mage" else "chargen.choose_spell[{i}] and chargen.choose_spell[{i}].count > 0 and 2 or 0"
    corpo = grade(livro, var, quadro, muda.format("false", 1), muda.format("true", -1), "sim")
    corpo += rotulo("lua \"'Clique: memoriza mais uma. Botão direito: tira.'\"", 14, 440, 276, 24, "text point 9", em=EM, estilo="normal")
    return magias(f"CHARGEN_MEMORIZE_{quem.upper()}", 'lua "chargen.title"', f"table.sort(chargen.choose_spell, {ordena})\n{var} = nil{especial}", corpo, ajuda)


def vozes():
    s = janela("UI2CGLIS", '"SOUND_TITLE"')
    s += escolhe("chargen.customSound", "currentChargenCustomSound", "getSoundStringRef(rowNumber, chargen.customSound)",
                 "local v = chargen.customSound[currentChargenCustomSound]\nif v then\n\tcreateCharScreen:OnSoundItemSelect(v.index-1)\n\tcreateCharScreen:OnPlayButtonClick()\nend", ponto=10)
    s += explica('"SOUND_DESCRIPTION"') + fecho(PRONTO, SAI + VOLTA)
    return monta("CHARGEN_CUSTOMSOUNDS", s, "currentChargenCustomSound = 1\nprepareSounds(chargen.customSound)")


def inimigo():
    s = janela("UI2CGLIS", '"HATED_RACE_TITLE"')
    s += escolhe("chargen.hatedRace", "currentChargenHatedRace", nome_de("chargen.hatedRace"),
                 "if chargen.hatedRace[currentChargenHatedRace] then\n\tcreateCharScreen:OnRacialEnemySelectButtonClick(chargen.hatedRace[currentChargenHatedRace].id)\nend")
    s += explica('lua "hatedRaceOrGeneralHelp()"') + fecho(PRONTO, SAI + VOLTA)
    return monta("CHARGEN_HATEDRACE", s, "currentChargenHatedRace = nil")


def nome():
    em = (e(261), e(172))
    s = CANTOS + item("label", f"area {em[0]} {em[1]} 356 169", "mosaic UI2CGNOM") + rotulo('"ENTER_NAME_LABEL"', 22, 22, 233, 22, "text point 12", em=em)
    s += item("edit", 'name "charNameEditArea"', area(26, 56, 224, 20, *em), "var charNameEdit", 'text style "edit"', "maxlines 1", "maxchars 20",
              "action", lua("if key_pressed == 13 then\n\treturn 0\nend\nreturn 1"))
    s += botao('"BACK_BUTTON"', 19, 84, SAI + VOLTA, "on escape", em=em)
    s += botao('"DONE_BUTTON"', 141, 84, SAI + PRONTO, "on return", f'clickable lua "{SOLTO}"', em=em, ciclo=1)
    return monta("CHARGEN_NAME", s, "charNameEdit = chargen.name or ''\nInfinity_FocusTextEdit('charNameEditArea')")


def historia():
    s = janela("UI2CGTXT", '"BIOGRAPHY_TITLE"')
    s += item("edit", 'name "createBioEditArea"', area(26, 56, 248, 326, *EM), "var createBioEdit", "scrollbar 'UI2ROLA'", 'text style "edit"')
    s += botao('"CLEAR_BUTTON"', 22, 392, "createBioEdit = ''", em=EM, arte="UI2GRA") + botao('"REVERT_BUTTON"', 22, 429, "createBioEdit = createBioEditBackup", em=EM, arte="UI2GRA", ciclo=1)
    s += explica('lua "chargen.information"') + fecho(PRONTO, VOLTA, "", voltar='"CANCEL_BUTTON"')
    return monta("CHARGEN_BIO", s, "generateBioText()\ncreateBioEditBackup = createBioEdit", som=False)


def arquivos(tabela, acao, h=326):
    cores = "".join(f"\tlabel {{ enabled \"{c}\" area 0 0 -1 -1 text lua \"{tabela}[rowNumber]\" text style 'normal' text color {cor} }}\n" for c, cor in (
        (f"rowNumber ~= {tabela}_idx and rowNumber ~= {tabela}_hover", "D"), (f"rowNumber == {tabela}_idx and rowNumber ~= {tabela}_hover", "S"),
        (f"rowNumber == {tabela}_hover", "H")))
    return item("list", "column { width 100\n" + cores + "}", area(27, 57, 247, h, *EM), "rowheight dynamic", "hidehighlight", f'table "{tabela}"', f'var "{tabela}_idx"',
                "scrollbar 'UI2ROLA'", f'actionEnter "{tabela}_hover = mouseoverRow"', f'actionExit "{tabela}_hover = 0"', "action", lua(acao))


def importar():
    sai = "Infinity_PopMenu('CHARGEN_IMPORT')\n"
    s = janela("UI2CGTXT", '"IMPORT_TITLE"') + arquivos("list_GUICG_20_2", "Infinity_OnCharacterImportItemSelect(list_GUICG_20_2_idx - 1)")
    s += explica("10963") + fecho(sai + PRONTO, sai + VOLTA, "list_GUICG_20_2_idx > 0", 'lua "NextOrDone()"', '"CANCEL_BUTTON"')
    return monta("CHARGEN_IMPORT", s, "list_GUICG_20_2_idx = 0", som=False)


def exportar():
    sai = "Infinity_PopMenu('CHARGEN_EXPORT')\n"
    s = janela("UI2CGEXP", '"EXPORT_TITLE"') + arquivos("list_GUICG_21_2", "createCharScreen:OnCharacterExportItemSelect(list_GUICG_21_2_idx - 1)")
    s += item("edit", 'name "chargenExportCharacterEditArea"', area(30, 397, 236, 20, *EM), "var chargenExportCharacterEdit", 'text style "edit"', "maxlines 1", "action",
              lua("if(chargenExportCharacterEdit:len() > 7 and key_pressed ~= 8) then\n\treturn 0\nend\nreturn 1"))
    s += rotulo('"EXPORT_FILENAME_LABEL"', 22, 426, 253, 24, "text point 10", em=EM)
    s += explica("10962") + fecho(sai + PRONTO, sai + VOLTA, "", voltar='"CANCEL_BUTTON"')
    return monta("CHARGEN_EXPORT", s, "chargenExportCharacterEdit = chargen.name\nInfinity_FocusTextEdit('chargenExportCharacterEditArea')", som=False)


def alto_nivel():
    s = janela("UI2CGLIS", '"HIGH_LEVEL_ABILITIES_TITLE"') + item("label", area(20, 50, 257, 39, *EM), "bam UI2CABEC")
    s += rotulo('"HIGH_LEVEL_ABILITIES_TITLE"', 27, 57, 205, 28, "text point 10", em=EM) + rotulo('lua "chargen.numHLAs"', 243, 57, 30, 28, "text point 11", em=EM)
    s += item("list", "column { width 85", "\tlabel { area 0 0 274 46 bam UI2CGLIN }",
              "\tlabel { area 2 1 44 44 bam lua \"chargen.HLAs[rowNumber].icon\" align center center }",
              "\tlabel { area 50 2 190 42 text lua \"Infinity_FetchString(chargen.HLAs[rowNumber].name)\" text style 'normal' text align left center }",
              "\tlabel { area 240 2 30 42 enabled \"chargen.HLAs[rowNumber].count > 0\" text lua \"chargen.HLAs[rowNumber].count\" text style 'normal' text align center center }", "}",
              *mais_menos("chargenHLAPlusMinusFrame(false, 2, rowNumber)", "chargenHLAPlusMinusFrame(true, 3, rowNumber)"),
              area(24, 91, 268, 370, *EM), "rowheight 46", "hidehighlight", 'table "chargen.HLAs"', "var currentHLASelection", "scrollbar 'UI2ROLA'", "action",
              lua("if cellNumber == 2 and chargenHLAPlusMinusFrame(false, 2, currentHLASelection) ~= 3 then\n\tcreateCharScreen:OnHLAButtonClick(currentHLASelection, 1)\n"
                  "elseif cellNumber == 3 and chargenHLAPlusMinusFrame(true, 3, currentHLASelection) ~= 3 then\n\tcreateCharScreen:OnHLAButtonClick(currentHLASelection, -1)\nend\n"
                  "cellNumber = nil"))
    s += explica('lua "Infinity_FetchString(chargenHLADescription())"')
    s += botao('"DONE_BUTTON"', 226, 489, f"{PRONTO}\n{PRONTO}", "on return", f'clickable lua "{SOLTO}"', em=EM, ciclo=1)
    return menu("CHARGEN_HIGH_LEVEL_ABILITIES", s, "align center center", "ignoreesc", "onOpen", lua("currentHLASelection = nil"))


def passo(i, texto, numero):
    n = f"createCharScreen:GetCurrentStep() == {numero}"
    return item("button", area(274, 113 + 35 * i, 253, 32), "bam UI2GRA", f"sequence {i % 2}", f'clickable lua "{n}"', f'glow lua "{n}"', f'text "{texto}_BUTTON"',
                'text style "button"', "text point 11", 'action "createCharScreen:OnMenuButtonClick()"')


def criacao():
    """GUICG/0. A placa de baixo diz em que passo se esta, como no IWD2."""
    s = pagina('"CHARGEN_TITLE"')
    s += item("label", area(23, 151, 210, 330), 'bitmap lua "chargen.portrait"')
    s += item("text", area(569, 153, 207, 325), 'text lua "zzCreateCharInfo(chargen.information)"', 'text style "normal"', "text align left top", "pad 0 0 16 0", "scrollbar 'UI2ROLA'")
    for i, (t, n) in enumerate((("GENDER", 0), ("RACE", 3), ("CLASS", 4), ("ALIGNMENT", 7), ("ABILITIES", 8), ("SKILLS", 9), ("APPEARANCE", 15), ("NAME", 17))):
        s += passo(i, t, n)
    s += botao('"IMPORT_BUTTON"', 35, 550, "createCharScreen:OnImportCharacterButtonClick()")
    s += botao('"BIOGRAPHY_BUTTON"', 204, 550, "createCharScreen:OnBiographyButtonClick()", 'clickable lua "createCharScreen:GetCurrentStep() >= 17"', ciclo=1)
    volta = "createCharScreen:IsMainBackButtonClickable()"
    s += botao('"BACK_BUTTON"', 342, 550, "createCharScreen:OnMainBackButtonClick()", "on escape", f'enabled "{volta}"', ciclo=2)
    s += botao('"CANCEL_BUTTON"', 342, 550, "createCharScreen:OnMainCancelButtonClick()", "on escape", f'enabled "not {volta}"', ciclo=2)
    s += botao('"CREATE_PARTY_BUTTON"', 478, 550, "createCharScreen:OnAdvancedButtonClick()", 'clickable lua "createCharScreen:IsAdvancedButtonClickable() == true"', "text point 9")
    s += botao('lua "chargenAcceptOrExport()"', 647, 550, "uvAparAceita()\ncreateCharScreen:AcceptCharacter(-1)", 'clickable lua "createCharScreen:IsChargenComplete()"', ciclo=1)
    return CRIACAO_LUA + menu("CHARGEN", s, "align center center", "ignoreesc", "onOpen", lua("gender = 2\nrandomCharacter = 0\nuvAparZera()"))


def dupla():
    """Classe dupla na mesma pagina: retrato, os dois passos e o texto que diz o que se perde (uvDuplaTexto)."""
    s = pagina('"DUALCLASS_TITLE"', "lua \"characters[currentID].name .. ' - ' .. characters[currentID].class\"")
    s += item("label", area(23, 151, 210, 330), 'bitmap lua "characters[currentID].portrait"')
    s += item("text", area(569, 153, 207, 325), 'text lua "uvDuplaTexto()"', 'text style "normal"', "text align left top", "pad 0 0 16 0", "scrollbar 'UI2ROLA'")
    s += passo(0, "CLASS", "const.STEP_DUALCLASS_CLASS") + passo(1, "SKILLS", "const.STEP_DUALCLASS_PROFICIENCIES")
    s += botao('"CANCEL_BUTTON"', 342, 550, VOLTA, "on escape")
    s += botao('"DONE_BUTTON"', 478, 550, PRONTO, 'clickable lua "createCharScreen:GetCurrentStep() == const.STEP_DUALCLASS_DONE"', ciclo=1)
    return menu("CHARGEN_DUALCLASS", s, "align center center", "ignoreesc")


def dificuldade():
    s = pagina('"DIFFICULTY_LABEL"')
    s += item("label", area(98, 280, 60, 70), "bam GUIDIFFS", 'frame lua "math.max(currentDifficulty, 1) - 1"', "align center center")
    s += rotulo('lua "getUiString(difficulties[math.max(currentDifficulty, 1)].name)"', 23, 360, 210, 40, "text point 12")
    s += escolhe("difficulties", "currentDifficulty", "getUiString(difficulties[rowNumber].name)", "currentDifficulty = math.max(currentDifficulty, 1)", em=(0, 0), x=274, y=113, h=400)
    s += item("text", area(569, 153, 207, 325), 'text lua "getUiString(difficulties[math.max(currentDifficulty, 1)].description)"', 'text style "normal"', "text align left top",
              "pad 0 0 16 0", "scrollbar 'UI2ROLA'")
    volta = SAI + "if(createCharScreen:GetEngineState() == 7) then\n\te:SelectEngine(startEngine)\nend"
    s += botao("15416", 342, 550, volta, "on escape")
    s += botao("lua \"getUiString('VENTURE_FORTH')\"", 478, 550, SAI + "createCharScreen:AcceptCharacter(currentDifficulty)", 'enabled "not fromMultiPlayer"', "text point 9", ciclo=1)
    s += botao("11973", 478, 550, SAI * 4 + "if connectionLocalNetworkGame == 1 then\n\tconnectionIsHosting = true\n\tchooseNetworkProtocol(2)\nend\nfromMultiPlayer = false\n"
               "mulitplayerPreexistingDifficulty = currentDifficulty\nconnectionScreen:OnNewGameButtonClick()", 'enabled "fromMultiPlayer"', ciclo=1)
    return menu("CHARGEN_DIFFICULTY", s, "align center center", "ignoreesc", "onopen", lua("currentDifficulty = 3"))


def prontos():
    """Os personagens prontos, que no IWD2 vem pela mesma pagina: lista no meio, retrato e descricao dos lados."""
    c = "character_select[ui2Pronto]"
    s = pagina('"IMPORT_TITLE"', f'lua "{c} and {c}.name or \'\'"')
    s += item("label", area(23, 151, 210, 330), f'enabled "{c} ~= nil"', f'bitmap lua "{c}.portrait"')
    s += escolhe("character_select", "ui2Pronto", "character_select[rowNumber].name", "ui2Pronto = math.max(ui2Pronto, 1)", ponto=9, em=(0, 0), x=274, y=113, h=400)
    s += item("text", area(569, 153, 207, 325), f'text lua "{c} and {c}.desc or \'\'"', 'text style "normal"', "text align left top", "pad 0 0 16 0", "scrollbar 'UI2ROLA'")
    s += botao('"BACK_BUTTON"', 342, 550, VOLTA + "\nInfinity_PopMenu('CHARACTER_SELECT')", "on escape")
    s += botao('"IMPORT_BUTTON"', 478, 550, f"createCharScreen:OnPrerollCharacterPick({c}.id)\nInfinity_PopMenu('CHARACTER_SELECT')", "on return", f'clickable lua "{c} ~= nil"', ciclo=1)
    return menu("CHARACTER_SELECT", s, "align center center", "ignoreesc", "onOpen", lua("selectedCharacter = 0\ncurrentPage = 0\nui2Pronto = 1\nui2EquipePrimeiro()"))


def menus():
    return dict(CHARGEN=criacao(), CHARGEN_GENDER=genero(), CHARACTER_PORTRAIT=retrato(), CHARGEN_RACE=raca(), CHARGEN_CLASS=classe(), CHARGEN_KIT=kit(),
                CHARGEN_ALIGNMENT=tendencia(), CHARGEN_ABILITIES=atributos(), CHARGEN_PROFICIENCIES=pericias(), CHARGEN_CHOOSE_SPELLS=aprender(),
                CHARGEN_MEMORIZE_MAGE=memorizar("Mage", "mageSpells", "sortByMageSpellName", "mageMemorizeSpellOrGeneralHelp()", "\nneedSpecialist = false"),
                CHARGEN_MEMORIZE_PRIEST=memorizar("Priest", "priestSpells", "sortByPriestSpellName", "priestMemorizeSpellOrGeneralHelp()", ""),
                CHARGEN_CUSTOMSOUNDS=vozes(), CHARGEN_HATEDRACE=inimigo(), CHARGEN_NAME=nome(), CHARGEN_BIO=historia(), CHARGEN_IMPORT=importar(),
                CHARGEN_EXPORT=exportar(), CHARGEN_DUALCLASS=dupla(), CHARGEN_DIFFICULTY=dificuldade(), CHARGEN_HIGH_LEVEL_ABILITIES=alto_nivel(), CHARACTER_SELECT=prontos())
