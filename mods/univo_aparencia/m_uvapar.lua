-- P98, P101 a P103, P110, P113, P114: o modelo do boneco e as sete cores, na criacao e pelo inventario. As listas (uvModelos, uvPaleta) vem do M_UVAPAD.lua.
-- O que se ve na janela vira acao no jogo: Polymorph (o numero do modelo) e as magias UVK<parte><cor>, que ninguem aprende nem gasta.
uvPartes = { {'H', 'Cabelo'}, {'S', 'Pele'}, {'P', 'Principal'}, {'N', 'Secundária'}, {'M', 'Metal'}, {'L', 'Couro'}, {'A', 'Armadura'} }
-- quadro de cada parte dentro do boneco (UVFcc): metal, secundaria, principal, pele, couro, armadura, cabelo
uvMascara = { M = 0, N = 1, P = 2, S = 3, L = 4, A = 5, H = 6 }
uvLegenda = { [0] = { 'Roupa comum', 'Couro', 'Corrente', 'Placas' }, { 'Roupa comum', 'Manto simples', 'Manto com capa', 'Manto com touca' }, { 'Roupa comum', 'Qualquer manto', '', '' } }
uvEsc = {}          -- a escolha aberta: modelo (posicao em uvModelos) e, por letra, a cor (posicao em uvPaleta)
uvMexeu = {}        -- o que a pessoa mudou: no meio do jogo so isso e entregue
uvFila = uvFila or {}         -- { nome, acoes } a entregar quando a pessoa estiver no jogo
uvTodas = false
uvVistos = {}
uvParte = 1
uvLinha = nil
uvImportado = false -- na criacao: a pessoa veio pronta (arquivo ou jogo gravado); so o que ela mudar aqui e entregue
uvModo = nil        -- nil = criacao e inventario; { rupert = true, vaga = N } ou { res = ITEM, parte, cor }: ver m_uvrupe.lua
uvLugar = {}        -- cor da paleta -> posicao na grade
for i, c in ipairs(uvPaleta) do uvLugar[c] = i end
local RACA = { 0, 1, 1, 2, 3, 4, 5 } -- raca da criacao -> corpo; o meio-elfo usa o de elfo e tambem o de humano
-- classe da criacao -> corpo: 0 clerigo, 1 guerreiro, 2 mago, 3 ladrao, 4 monge
local CLASSE = { 2, 1, 0, 3, 3, 1, 1, 1, 1, 1, 0, 1, 3, 0, 0, 1, 1, 1, 2, 4, 0 }
local PADRAO = { H = 2, S = 12, P = 57, N = 47, M = 30, L = 23, A = 28 }
local function naCriacao() return e:GetActiveEngine() == createCharScreen end
local function novaPessoa() return naCriacao() and not uvImportado end
-- a ultima escolha de cada pessoa fica no Baldur.lua: o motor nao conta ao Lua o modelo nem as cores de efeito
local function chave(nome, k) return string.gsub(nome, '[^%w]', '_') .. '_' .. k end
local LETRAS = { 'modelo', 'H', 'S', 'P', 'N', 'M', 'L', 'A' }
function uvAparGuarda(nome, todas)
  for _, k in ipairs(LETRAS) do
    local v = uvEsc[k]
    if v and (todas or uvMexeu[k]) then Infinity_SetINIValue('Univo Aparencia', chave(nome, k), k == 'modelo' and uvModelos[v].id or uvPaleta[v]) end
  end
end
local function lembra(nome)
  local r = {}
  for _, k in ipairs(LETRAS) do
    local v = tonumber(Infinity_GetINIValue('Univo Aparencia', chave(nome, k), -1)) or -1
    if k ~= 'modelo' then r[k] = uvLugar[v] end
    if k == 'modelo' then for i, m in ipairs(uvModelos) do if m.id == v then r.modelo = i end end end
  end
  return r
end
local function quem()
  if uvModo and uvModo.vaga then return uvAparNaVaga(uvModo.vaga) end
  return naCriacao() and '' or characters[id] and characters[id].name or ''
end
-- o nome de quem esta no retrato (0 a 5): a 1a linha do balao
function uvAparNaVaga(i) return string.match(Infinity_GetPortraitTooltip(i) or '', '^[^\n]*') end

-- O motor nao diz se a pessoa foi importada, e chargen.races e chargen.class guardam a raca e a classe de quem se comecou a criar ANTES de importar.
-- Medido em jogo (25/12/2026): o arquivo passa por OnPrerollCharacterPick; o jogo gravado, por OnDoneButtonClick na etapa 19 (vai a 15); criar do zero, por OnDoneButtonClick nas etapas 0 a 7.
local ouvindo
local function ouve()
  local m = not ouvindo and createCharScreen and getmetatable(createCharScreen)
  if not m or not m.OnPrerollCharacterPick then return end
  ouvindo = true
  local pega, pronto = m.OnPrerollCharacterPick, m.OnDoneButtonClick
  local function importado(sim)
    if sim or uvImportado then uvAparZera() end -- a escolha feita para a outra pessoa nao vale para esta
    uvImportado = sim
  end
  m.OnPrerollCharacterPick = function(...) importado(true) return pega(...) end
  m.OnDoneButtonClick = function(tela, ...)
    local passo = tela:GetCurrentStep()
    if passo == 19 then importado(true) elseif passo < 15 then importado(false) end
    return pronto(tela, ...)
  end
end
function uvAparZera()
  uvEsc, uvMexeu, uvAberta, uvImportado = {}, {}, nil, false
  ouve()
end

local function corpoDaCriacao()
  local r, c = chargen.races[currentChargenRace], chargen.class[currentChargenClass]
  return r and (r.uv and r.uv.corpo or RACA[r.id]), gender, r and r.id == 3, c and CLASSE[c.id]
end

-- quem ja esta no jogo: raca, sexo e classe pelos textos da ficha (uvRacas e uvClasses, do M_UVQUEM.lua) e as quatro cores de base
local textos
-- a mesma raca ou classe aparece como Humano, Humana e Humano(a), conforme a campanha e o sexo
local function semSexo(t) return (string.gsub(string.gsub(string.lower(t or ''), '%([ao]%)', ''), '[ao]$', '')) end
local function ficha(nome)
  if naCriacao() then return characters and characters[id] end
  local c
  for _, x in pairs(characters or {}) do if type(x) == 'table' and x.name == nome then c = x end end
  return c
end
local function corpoDaPessoa(nome)
  local c = ficha(nome)
  if not c or not uvRacas then return end
  if not textos then
    textos = { r = {}, c = {} }
    for t, r in pairs(uvRacas) do textos.r[semSexo(Infinity_FetchString(t))] = r end
    for _, n in ipairs(uvRacasNovas or {}) do -- as racas novas (m_uvraca.lua)
      textos.r[semSexo(Infinity_FetchString(n.nome))], RACA[n.raca] = n.raca, n.corpo
    end
    for t, k in pairs(uvClasses) do textos.c[semSexo(Infinity_FetchString(t))] = k end
  end
  local r = textos.r[semSexo(Infinity_FetchString(c.race))]
  local sexo = string.sub(Infinity_FetchString(c.gender) or '', 1, 1) == 'F' and 2 or 1
  return RACA[r], sexo, r == 3, CLASSE[textos.c[semSexo(c.class)]], c.colors
end
local function modeloDe(corpo, sexo, classe)
  corpo, sexo = corpo or 0, (sexo or 1) - 1
  local n = (classe == 4 and 0x6500 or 0x6000 + 0x100 * (classe or 1)) + (corpo < 6 and 0x10 * sexo + corpo or 0xC0 + 2 * (corpo - 6) + sexo) -- a mesma conta de numero() em gerar_aparencias.py
  for i, m in ipairs(uvModelos) do if m.id == n then return i end end
end

-- o corpo de quem foi importado nao esta na lista (ou o motor nao o conta): o boneco e so um exemplo para ver as cores
function uvExemplo() return naCriacao() and uvImportado and not uvMexeu.modelo and not uvCorpoCerto end

function uvAparFiltra()
  uvVistos = {}
  local corpo, sexo, meio
  if novaPessoa() then corpo, sexo, meio = corpoDaCriacao() else corpo, sexo, meio = corpoDaPessoa(quem()) end
  for i, m in ipairs(uvModelos) do
    if uvTodas or not corpo or (m.sexo == sexo and (m.raca == corpo or (meio and m.raca == 0))) then uvVistos[#uvVistos + 1] = i end
  end
  uvLinha = nil
  for l, i in ipairs(uvVistos) do if i == uvEsc.modelo and not uvExemplo() then uvLinha = l end end
end

function uvAparAbre()
  uvModo, uvPedido = uvPedido, nil -- quem abre por outro caminho (m_uvrupe.lua) deixa o pedido antes
  local nome, mexeu = quem(), {}
  if novaPessoa() then
    local corpo, sexo, _, classe = corpoDaCriacao()
    nome = tostring(corpo) .. '/' .. tostring(sexo) .. '/' .. tostring(classe)
    if uvAberta ~= nome then -- outra raca, sexo ou classe: o modelo volta a ser o dela, as cores ficam
      uvEsc.modelo = modeloDe(corpo, sexo, classe)
    end
  else
    if not naCriacao() then uvEsc = lembra(nome)
    elseif uvAberta then mexeu = uvMexeu end -- reaberta antes do Aceitar: a escolha continua
    nome = naCriacao() and 'importado' or nome
    local corpo, sexo, _, classe, cores = corpoDaPessoa(nome)
    local f = ficha(nome)
    local pronto = uvProntos and f and uvProntos[f.name] or {} -- M_UVPRON.lua: o corpo e as cores que o motor nao conta
    if not uvEsc.modelo then
      for i, m in ipairs(uvModelos) do if m.id == pronto.modelo then uvEsc.modelo = i end end
      uvCorpoCerto = uvEsc.modelo ~= nil
    end
    if corpo then uvEsc.modelo = uvEsc.modelo or modeloDe(corpo, sexo, classe) end
    for p, c in pairs({ H = { 'hair', uvHair }, S = { 'skin', uvSkin }, P = { 'major', uvCloth }, N = { 'minor', uvCloth } }) do
      uvEsc[p] = uvEsc[p] or cores and c[2] and uvLugar[c[2][cores[c[1]]]] -- a ficha da a posicao na lista do motor, nao a cor; -1 = cor fora da lista
    end
    for _, p in ipairs(uvPartes) do uvEsc[p[1]] = uvEsc[p[1]] or uvLugar[pronto[p[1]]] end
  end
  uvAberta, uvMexeu, uvParte = nome, mexeu, 1
  for _, p in ipairs(uvPartes) do
    local nova = p[1] == 'S' and novaPessoa() and uvRacaNova and uvRacaNova() -- verde do orc, azul do ogro mago...
    uvEsc[p[1]] = uvEsc[p[1]] or uvLugar[nova and nova.pele or PADRAO[p[1]]]
  end
  if not naCriacao() then uvTodas = false end
  uvAparFiltra()
  if not uvLinha and not naCriacao() then -- o modelo escolhido antes e de outra raca: mostra todos, com ele marcado
    uvTodas = true
    uvAparFiltra()
  end
  uvAntes, uvMexeuAntes = {}, {}
  for k, v in pairs(uvEsc) do uvAntes[k] = v end
  for k, v in pairs(uvMexeu) do uvMexeuAntes[k] = v end
  if uvModo and uvModo.res then uvTintaMostra() end
end
-- Pronto e Cancelar podem devolver o que fazer depois de a janela fechar
function uvAparVolta()
  uvEsc, uvMexeu = uvAntes or uvEsc, uvMexeuAntes or uvMexeu
  if uvModo then return uvModoSai() end
end

function uvAparModelo(linha)
  if uvVistos[linha] then uvEsc.modelo, uvMexeu.modelo = uvVistos[linha], true end
end
function uvAparPinta(i)
  local p = uvPartes[uvParte][1]
  if not uvPaleta[i] or uvModo and uvModo.res then return end
  if uvModo and uvMexeu[p] and uvEsc[p] == i then uvEsc[p], uvMexeu[p] = uvAntes[p], nil return end -- no Rupert, clicar de novo desmarca e deixa de cobrar
  uvEsc[p], uvMexeu[p] = i, true
end
function uvAparParte(p) if not (uvModo and uvModo.res) then uvParte = p end end
function uvAparNome()
  if uvModo then return uvModoTexto() end
  if uvExemplo() then return 'O corpo fica como está; o boneco é só exemplo' end
  local m = uvModelos[uvEsc.modelo]
  return m and m.nome or 'Escolha um modelo para ver o boneco'
end
-- o boneco: a parte p da figura a (1 a 4) na cor escolhida
function uvAparTem(a)
  local m = uvModelos[uvEsc.modelo]
  return m ~= nil and m.figs[a] > 0
end
function uvAparBam(p) return string.format('UVF%02X', uvPaleta[uvEsc[uvPartes[p][1]] or 1]) end
function uvAparQuadro(a, p) return uvAparTem(a) and 7 * (uvModelos[uvEsc.modelo].figs[a] - 1) + uvMascara[uvPartes[p][1]] or 0 end
function uvAparLegenda(a)
  local m = uvModelos[uvEsc.modelo]
  return m and m.figs[a] > 0 and uvLegenda[m.tipo][a] or ''
end

function uvAparAcoes(todas)
  local a, m = {}, uvModelos[uvEsc.modelo]
  if m and not uvModo and (todas or uvMexeu.modelo) then a[1] = 'Polymorph(' .. m.id .. ')' end
  if a[1] and uvMarca and uvMarca[m.id] then a[2] = string.format('ApplySpellRES("UVB%03d",Myself)', uvMarca[m.id]) end -- a marca que devolve o corpo depois de ressuscitar
  for _, p in ipairs(uvPartes) do
    if uvEsc[p[1]] and (todas or uvMexeu[p[1]]) then a[#a + 1] = string.format('ApplySpellRES("UVK%s%02X",Myself)', p[1], uvPaleta[uvEsc[p[1]]]) end
  end
  return a
end
function uvAparEntrega(nome, acoes, vaga, ouro)
  for i = #uvFila, 1, -1 do if uvFila[i].nome == nome and uvFila[i].novo then table.remove(uvFila, i) end end
  if #acoes > 0 then uvFila[#uvFila + 1] = { nome = nome, acoes = acoes, vaga = vaga, ouro = ouro, novo = naCriacao() } end
end
-- botao Carregar: o que ficou por entregar era do jogo de antes, e o save novo pode ter gente com o mesmo nome. Importar personagem (1) nao troca de jogo
function uvAparCarregou(importando) if importando ~= 1 then uvFila = {} end end
-- Pronto da janela dentro do jogo; na criacao a pessoa ainda nao existe e a entrega espera o Aceitar
function uvAparPronto()
  if naCriacao() then return end
  if uvModo then return uvModoPronto(quem()) end
  uvAparEntrega(quem(), uvAparAcoes(false))
  uvAparGuarda(quem())
  uvAparZera()
end
function uvAparAceita()
  local nome = charNameEdit or '' -- o chargen.name do motor vem vazio
  if uvImportado then -- a ficha manda: so vai o que mudou nesta janela
    if nome ~= '' then
      uvAparEntrega(nome, uvAparAcoes(false))
      uvAparGuarda(nome)
    end
    return uvAparZera()
  end
  local a = uvRacaAcoes and uvRacaAcoes()
  if a and not uvAberta then uvAparAbre() end -- raca nova sem passar pela janela: leva o corpo padrao dela
  if uvAberta and nome ~= '' then
    a = a or {}
    for _, x in ipairs(uvAparAcoes(true)) do a[#a + 1] = x end
    uvAparEntrega(nome, a)
    uvAparGuarda(nome, true)
  end
  uvAparZera()
end
-- a cada quadro, na tela do jogo: o balao do retrato diz o nome; quem o jogo nao tem (criacao abandonada) sai da fila depois de um minuto
function uvAparTick()
  local d = uvFila[1]
  if not d or e:GetActiveEngine() ~= worldScreen then return '' end
  local t = Infinity_GetClockTicks()
  if t < (uvAparQuando or 0) then return '' end
  uvAparQuando = t + 500
  for i = 0, Infinity_GetNumCharacters() - 1 do
    if uvAparNaVaga(i) == d.nome and (not d.vaga or d.vaga == i or uvAparNaVaga(d.vaga) ~= d.nome) then
      local c = C or CLUAConsole:new()
      -- PartySlot e a vaga do retrato; Player e a ordem de ENTRADA na equipe e pintava outra pessoa depois de reordenar
      for _, a in ipairs(d.acoes) do c:Eval('ActionOverride(PartySlot' .. (i + 1) .. ',' .. a .. ')') end
      Infinity_Log('UVAPAR entregue a ' .. d.nome .. ': ' .. table.concat(d.acoes, ' '))
      table.remove(uvFila, 1)
      return ''
    end
  end
  d.voltas = (d.voltas or 0) + 1
  table.remove(uvFila, 1)
  if d.voltas < 120 then uvFila[#uvFila + 1] = d end
  return ''
end
