-- P36: a escolha da sub-raca na criacao. O mod Subrace poe o botao com tamanho zero na LeUI e so grava a escolha pela tecla Enter.
function uvSubNome()
  local x = sbSubraceDataEx and currSubrace and currSubrace ~= 10 and sbSubraceDataEx[currSubrace]
  if x and x[1] ~= 0 then return Infinity_FetchString(x[1]) end
  return 'Sub-raça'
end
function uvSubPronto()
  if getSubrace == 1 then
    local x = currChargenSubrace and sbSubraceData[currChargenSubrace]
    if x then currSubrace = x[3] end
    getSubrace = 0
    return
  end
  if not (currentChargenRace and createCharScreen:IsDoneButtonClickable()) then return end
  local c = C or CLUAConsole:new()  -- sem o modo de depuracao o C nao existe
  c:SetGlobal('Pl_SUBRACE', 'GLOBAL', currSubrace or 10)
  Infinity_PopMenu()
  createCharScreen:OnDoneButtonClick()
end
function uvSubVolta()
  if getSubrace == 1 then
    currChargenSubrace = nil
    getSubrace = 0
    return
  end
  Infinity_PopMenu()
  createCharScreen:OnCancelButtonClick()
end
