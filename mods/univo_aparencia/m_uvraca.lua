-- P111, P112, P318: as doze racas novas na criacao. A lista (uvRacasNovas) vem do M_UVRACD.lua, com os numeros do livro.
-- Para o motor elas sao humanas ate a pessoa chegar ao jogo; ai a fila do m_uvapar.lua entrega a raca, os atributos e os poderes.
local SIGLA = { 'FOR', 'DES', 'CON', 'INT', 'SAB', 'CAR' }
local LADRAO = { [4] = true, [9] = true, [10] = true, [13] = true, [15] = true }
local LEAL = { [0x11] = true, [0x12] = true, [0x13] = true }
local notas, ligada = {}, false
local cheias, filtro = setmetatable({}, { __mode = 'k' }), setmetatable({}, { __mode = 'k' }) -- fora das listas: a tela conta qualquer chave como linha

-- a raca nova escolhida na criacao, ou nil (quem foi importado traz a raca dele: a lista ainda guarda a de quem se criava antes); a classe dupla usa as mesmas telas no meio do jogo e nao conta
function uvRacaNova()
  if uvImportado or e:GetActiveEngine() ~= createCharScreen or createCharScreen:GetCurrentStep() == const.STEP_DUALCLASS_CLASS then return nil end
  local r = chargen.races and chargen.races[currentChargenRace]
  return r and r.uv
end
local function poeNaLista()
  local t = chargen.races
  if not t or #t == 0 or t[#t].uv then return end
  for _, n in ipairs(uvRacasNovas) do t[#t + 1] = { name = n.nome, desc = n.desc, id = 1, uv = n } end
end
-- tira da lista do motor o que a raca nao pode ser, e devolve tudo quando a raca muda
function uvRacaFiltra(t, pode)
  local r = uvRacaNova()
  if not t or filtro[t] == r then return false end
  local todas = cheias[t]
  if not todas then
    todas = {}
    for i, x in ipairs(t) do todas[i] = x end
  end
  for i = #t, 1, -1 do t[i] = nil end
  for _, x in ipairs(todas) do if not r or pode(r, x.id) then t[#t + 1] = x end end
  cheias[t], filtro[t] = todas, r
  return true
end
-- a nota final de cada atributo: a rolada mais o ajuste, cortada na faixa do livro
function uvRacaFinal(r, i, nota) return math.max(r.min[i], math.min(r.max[i], nota + r.ajuste[i])) end
local function leNotas()
  for i = 1, 6 do
    local a = chargen.ability and chargen.ability[i]
    notas[i] = a and tonumber(string.match(tostring(a.roll or ''), '%d+')) or notas[i]
  end
end
local function resumo(r)
  local l = {}
  for i = 1, 6 do
    if notas[i] and notas[i] > 0 then l[#l + 1] = string.format('%s %d -> %d (de %d a %d)', SIGLA[i], notas[i], uvRacaFinal(r, i, notas[i]), r.min[i], r.max[i]) end
  end
  return #l > 0 and 'Com a raça (' .. Infinity_FetchString(r.nome) .. '):\n' .. table.concat(l, '\n') or ''
end
-- o que a pessoa recebe ao chegar ao jogo
function uvRacaAcoes()
  local r = uvRacaNova()
  if not r then return nil end
  local a = { 'ApplySpellRES("' .. r.magia .. '",Myself)' }
  for i = 1, 6 do
    local v = notas[i] and uvRacaFinal(r, i, notas[i])
    if v and v ~= notas[i] then a[#a + 1] = string.format('ApplySpellRES("UVN%d%02d",Myself)', i, v) end
  end
  local c = chargen.class and chargen.class[currentChargenClass]
  if r.ladrao and c and LADRAO[c.id] then a[#a + 1] = 'ApplySpellRES("' .. r.ladrao .. '",Myself)' end
  return a
end

-- as funcoes das telas so existem depois de todos os arquivos lidos: a troca espera a tela principal da criacao
local function liga()
  if ligada then return end
  ligada = true
  local titulo, sub, classe, tendencia, nota = getRaceSubraceTitle, zzSubrClaickable, classOrGeneralHelp, alignmentOrGeneralHelp, abilityOrGeneralHelp
  function getRaceSubraceTitle(s) poeNaLista() return titulo(s) end
  function zzSubrClaickable() return not uvRacaNova() and sub() end
  function classOrGeneralHelp()
    if uvRacaFiltra(chargen.class, function(r, id) return r.classes[id] end) then currentChargenClass = nil end
    return classe()
  end
  function alignmentOrGeneralHelp()
    if uvRacaFiltra(chargen.alignment, function(r, id) return not r.leal or LEAL[id] end) then currentChargenAlignment = nil end
    return tendencia()
  end
  function abilityOrGeneralHelp()
    leNotas()
    local r = uvRacaNova()
    return r and resumo(r) .. '\n\n' .. nota() or nota()
  end
end
-- a tela principal da criacao: o resumo da pessoa, com a raca verdadeira no lugar de "Humano"
function uvRacaInfo(info)
  liga()
  local t, r = zzCreateCharInfo(info), uvRacaNova()
  if not r then return t end
  for _, n in ipairs({ 201096, 1096 }) do -- "Humano(a)" no BG1, "Humano" no BG2
    local x, y = string.find(t, Infinity_FetchString(n), 1, true)
    if x then t = string.sub(t, 1, x - 1) .. Infinity_FetchString(r.nome) .. string.sub(t, y + 1) break end
  end
  return t .. '\n\n' .. resumo(r)
end
