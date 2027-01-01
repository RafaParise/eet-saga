-- P89: a janela dos talentos do Icewind Dale 2. Os talentos, os requisitos e os textos vem do M_UVTALD.lua (gerar_talentos.py).
-- A escolha mora na PESSOA: a magia UVQ<talento><grau> a grava. O roteiro da campanha leva cada uma para a global UVQE<vaga><talento>, uma vaga por segundo; aqui so se le.
uvTalMarcado = {}   -- a escolha aberta: talento -> graus pedidos agora
uvTalPedido = {}    -- ja entregue e ainda nao lido no espelho: "vaga nome" -> { talento = grau }
uvTalLinha = nil
uvTalSoPode = false -- mostrar so os que a pessoa pode pegar
uvTalVistos = {}

local function semSexo(t) return (string.gsub(string.gsub(string.lower(t or ''), '%([ao]%)', ''), '[ao]$', '')) end
local nomes
local function idPorNome(tabela, texto)
  if not nomes then
    nomes = { r = {}, c = {} }
    for t, r in pairs(uvRacas or {}) do nomes.r[semSexo(Infinity_FetchString(t))] = r end
    for t, k in pairs(uvClasses or {}) do nomes.c[semSexo(Infinity_FetchString(t))] = k end
  end
  return nomes[tabela][semSexo(texto)]
end

local function pessoa() return characters and characters[currentID] end
-- a vaga do retrato (1 a 6). Dois de mesmo nome: vale o que tem no balao a vida que a ficha mostra
function uvTalAchaVaga(nome)
  local achada, c = nil, pessoa()
  local vida = c and c.HP and tostring(c.HP.current) .. '/' .. tostring(c.HP.max)
  for i = 0, Infinity_GetNumCharacters() - 1 do
    local balao = Infinity_GetPortraitTooltip(i) or ''
    if string.match(balao, '^[^\n]*') == nome then
      if vida and string.find(string.gsub(balao, '%s', ''), vida, 1, true) then return i + 1 end
      achada = achada or i + 1
    end
  end
  return achada
end

-- { {id = numero da classe, nivel, nome} }: uma linha por classe da pessoa
function uvTalClasses(c)
  local out = {}
  for _, k in ipairs({ 'first', 'second', 'third' }) do
    local l = c.classlevel and c.classlevel[k]
    local texto = type(l) == 'table' and l.details
    if texto and texto ~= '' then
      local nome, nivel = string.match(texto, '^%s*([^:\n]-)%s*:[^%d\n]*(%d+)')
      if nivel then out[#out + 1] = { id = idPorNome('c', nome), nivel = tonumber(nivel), nome = nome } end
    end
  end
  return out
end
local function barbaro(x) return string.find(string.lower(x.nome or ''), 'b.-rbar') ~= nil end
local function nivelDe(classes, quais)
  local n = 0
  for _, x in ipairs(classes) do
    for _, q in ipairs(quais) do
      if (q == 'BARBARIAN' and barbaro(x) or x.id and uvTalClasse[q] == x.id) and x.nivel > n then n = x.nivel end
    end
  end
  return n
end
local function lista(v) return type(v) == 'table' and v or { v } end

-- quantos talentos a pessoa ja mereceu: 1, 3, 6, 9... ate 30 pelo nivel da MAIOR classe, mais os que cada classe da
function uvTalDevidos(c)
  local classes, maior, n = uvTalClasses(c), 0, 0
  for _, x in ipairs(classes) do
    if x.nivel > maior then maior = x.nivel end
    if not barbaro(x) then
      for _, l in ipairs(uvTalExtra[x.id] or {}) do if x.nivel >= l then n = n + 1 end end
    end
  end
  return maior > 0 and n + 1 + math.floor(math.min(maior, 30) / 3) or 0
end

-- quem estava em cada vaga quando o espelho a leu: depois de trocar a ordem dos retratos, so vale na volta seguinte
uvTalLidoDe = {}
local function naVaga(v) return v <= Infinity_GetNumCharacters() and string.match(Infinity_GetPortraitTooltip(v - 1) or '', '^[^\n]*') or nil end
function uvTalTick()
  if e:GetActiveEngine() ~= worldScreen then return end
  local v = tonumber(Infinity_GetScriptVarInt('UVQVEZ')) or 0
  if v == uvTalVez or v < 1 or v > 6 then return end
  -- a vez passou adiante: a vaga anterior foi lida inteira, se a pessoa nela foi a mesma do comeco ao fim
  if uvTalVez then uvTalLidoDe[uvTalVez] = naVaga(uvTalVez) == uvTalQuem and uvTalQuem or nil end
  uvTalVez, uvTalQuem = v, naVaga(v)
end
if uvAparTick and not uvTalAntes then
  uvTalAntes = uvAparTick
  uvAparTick = function() uvTalTick() return uvTalAntes() end
end
function uvTalCerto() local c = pessoa() local v = c and uvTalAchaVaga(c.name) return v ~= nil and uvTalLidoDe[v] == c.name end
-- um pedido vale enquanto estiver na fila ou enquanto o roteiro nao der a volta depois dele (UVQP<vaga>). Num jogo carregado a global e zero: o pedido velho cai sozinho
local function aCaminho(vaga, nome)
  for _, d in ipairs(uvFila or {}) do if d.nome == nome then return true end end
  return (tonumber(Infinity_GetScriptVarInt('UVQP' .. vaga)) or 0) > 0
end

local function chave() local c = pessoa() return c and tostring(uvTalAchaVaga(c.name)) .. ' ' .. c.name end
local function lidoOuPedido(global, k)
  local c = pessoa()
  local vaga = c and uvTalAchaVaga(c.name)
  if not vaga then return 0 end
  local lido = tonumber(Infinity_GetScriptVarInt(string.format(global, vaga))) or 0
  local p = uvTalPedido[chave()]
  if p and p[k] then
    if lido < p[k] and aCaminho(vaga, c.name) then return p[k] end
    p[k] = nil
  end
  return lido
end
function uvTalTem(n) return lidoOuPedido(string.format('UVQE%%d%02d', n), n) end -- o grau que a pessoa ja tem, contando o que esta a caminho
function uvPerTem(n) return lidoOuPedido(string.format('UVPE%%d%02d', n), 'p' .. n) end
function uvTalUsados()
  local n = 0
  for _, t in ipairs(uvTal) do n = n + uvTalTem(t.n) + (uvTalMarcado[t.n] or 0) end
  return n
end
function uvTalRestam() local c = pessoa() return c and uvTalCerto() and math.max(0, uvTalDevidos(c) - uvTalUsados()) or 0 end

local ATRIBUTO = { STR = { 'str', 'Força' }, DEX = { 'dex', 'Destreza' }, INT = { 'int', 'Inteligência' }, WIS = { 'wis', 'Sabedoria' } }
local CLASSE = { FIGHTER = 'guerreiro', MAGE = 'mago', CLERIC = 'clérigo', THIEF = 'ladrão', BARD = 'bardo', PALADIN = 'paladino', DRUID = 'druida', BARBARIAN = 'bárbaro' }
local RACA = { HUMAN = 'humano', DWARF = 'anão', HALFORC = 'meio-orc' }
local function numero(v) return tonumber(string.match(tostring(type(v) == 'table' and v.current or v or ''), '%-?%d+')) end
local function nomeia(quais, dic)
  local r = {}
  for _, q in ipairs(quais) do r[#r + 1] = dic[q] or q end
  return table.concat(r, ' ou ')
end
local function armas(c) -- { ['adaga'] = 2 }: estrelas por arma
  local r, t = {}, c.proficiencies and c.proficiencies.weapons
  for linha in string.gmatch(tostring(type(t) == 'table' and t.current or ''), '[^\n]+') do
    local nome, e = string.match(linha, '^%s*(.-)%s*(%++)')
    if nome then r[string.lower(nome)] = #e end
  end
  return r
end

-- o que falta para pegar o talento, em texto; {} = pode
function uvTalFalta(t, c)
  local r, f, classes = t.req, {}, uvTalClasses(c)
  local maior = 0
  for _, x in ipairs(classes) do maior = math.max(maior, x.nivel) end
  for k, v in pairs(r.atributo or {}) do
    local a = c.attr and c.attr[ATRIBUTO[k][1]]
    if (a and tonumber(a.base) or 0) < v then f[#f + 1] = ATRIBUTO[k][2] .. ' ' .. v end
  end
  if r.raca then
    local ok, tem = false, idPorNome('r', Infinity_FetchString(c.race))
    for _, q in ipairs(r.raca) do ok = ok or uvTalRaca[q] == tem end
    if not ok then f[#f + 1] = nomeia(r.raca, RACA) end
  end
  if r.classe then
    local ok, quais = false, lista(r.classe)
    for _, q in ipairs(quais) do
      local pede = type(r.nivel) == 'table' and (r.nivel[q] or 1) or r.nivel or 1
      ok = ok or nivelDe(classes, { q }) >= pede
    end
    if not ok then f[#f + 1] = nomeia(quais, CLASSE) .. (type(r.nivel) == 'number' and ' de nível ' .. r.nivel or '') end
  end
  if r.tac0 and (numero(c.proficiencies and c.proficiencies.baseTHAC0) or 20) > r.tac0 then f[#f + 1] = 'TAC0 ' .. r.tac0 .. ' ou melhor' end
  if r.magia or r.magia_divina then
    local ok, pede = false, r.magia or 1
    for _, x in ipairs(classes) do
      local n = uvTalCirculo[x.id] and uvTalCirculo[x.id][pede]
      ok = ok or n and x.nivel >= n and (r.magia or uvTalDivina[x.id]) and true or ok
    end
    if not ok then f[#f + 1] = r.magia and (pede == 1 and 'lançar magias' or 'lançar magias de ' .. pede .. 'º círculo') or 'lançar magias divinas' end
  end
  if r.so_nivel_1 and maior > 1 then f[#f + 1] = 'só no primeiro nível' end
  if r.especialista then
    local n = 0
    for _, e in pairs(armas(c)) do if e >= 2 then n = n + 1 end end
    if n < r.especialista then f[#f + 1] = 'duas estrelas em ' .. r.especialista .. ' armas' end
  end
  if r.proficiencia then
    local a = armas(c)
    if not (a['adaga'] or a['espada curta']) then f[#f + 1] = 'uma estrela em adaga ou espada curta' end
  end
  return f
end

-- 'tem' (no maximo), 'pode', 'falta' (requisito) ou 'sem' (acabaram os pontos)
function uvTalEstado(t)
  local c = pessoa()
  if not c then return 'falta' end
  if uvTalTem(t.n) + (uvTalMarcado[t.n] or 0) >= t.graus then return 'tem' end
  if #uvTalFalta(t, c) > 0 then return 'falta' end
  return uvTalRestam() > 0 and 'pode' or 'sem'
end

function uvTalFiltra()
  local era = uvTalLinha and uvTalVistos[uvTalLinha] -- a linha e posicao na lista mostrada: refeita a lista, a escolha volta pelo talento
  uvTalVistos, uvTalLinha = {}, nil
  for i, t in ipairs(uvTal) do
    local e = uvTalEstado(t)
    if not uvTalSoPode or e == 'pode' or uvTalMarcado[t.n] or uvTalTem(t.n) > 0 then uvTalVistos[#uvTalVistos + 1] = i end
    if i == era and uvTalVistos[#uvTalVistos] == i then uvTalLinha = #uvTalVistos end
  end
end
function uvTalAbre()
  uvTalMarcado, uvTalLinha = {}, nil
  if uvPerAbre then uvPerAbre() end
  if uvTalRestam() == 0 then uvTalSoPode = false end -- sem ponto a lista filtrada abria vazia
  uvTalFiltra()
end
local function daLinha(l) return uvTal[uvTalVistos[l or uvTalLinha or 0] or 0] end
function uvTalNome(l) local t = daLinha(l) return t and t.nome or '' end
function uvTalApagado(l) return uvTalGrau(l) == 0 and not uvTalPodeMais(l) end
-- os que a pessoa ja tem, para a aba de pericias da ficha
function uvTalDela()
  local out = {}
  if uvTalCerto() then
    for _, t in ipairs(uvTal) do
      local g = uvTalTem(t.n)
      if g > 0 then out[#out + 1] = t.nome .. (t.graus > 1 and ' ' .. string.rep('+', g) or '') end
    end
  end
  return out
end
function uvTalTexto()
  local t, c = daLinha(), pessoa()
  if not t or not c then return 'Escolha um talento da lista para ver o que ele faz.' end
  if not uvTalCerto() then return t.nome .. '\n\n' .. t.texto .. '\n\nAinda lendo os talentos da equipe: volte ao jogo por alguns segundos.' end
  local e, f = uvTalEstado(t), uvTalFalta(t, c)
  local fim = ''
  if #f > 0 then fim = '\n\nFalta: ' .. table.concat(f, '; ') .. '.'
  elseif e == 'tem' then fim = '\n\n' .. (uvTalMarcado[t.n] and 'Marcado agora.' or 'A pessoa já tem.')
  elseif e == 'sem' then fim = '\n\nNão há talento a escolher agora: o próximo vem com o nível.' end
  return t.nome .. '\n\n' .. t.texto .. fim
end
function uvTalTitulo()
  if not uvTalCerto() then return 'Lendo os talentos da equipe...' end
  local n = uvTalRestam()
  return n == 0 and 'Nenhum talento a escolher' or n == 1 and '1 talento a escolher' or n .. ' talentos a escolher'
end
-- os botoes + e - da linha, como no Icewind Dale 2. O quadro 3 e o botao apagado
function uvTalPodeMais(l) local t = daLinha(l) return t ~= nil and uvTalEstado(t) == 'pode' end
function uvTalPodeMenos(l) local t = daLinha(l) return t ~= nil and uvTalMarcado[t.n] ~= nil end
function uvTalMais(l) if uvTalPodeMais(l) then local n = daLinha(l).n uvTalMarcado[n] = (uvTalMarcado[n] or 0) + 1 end end
function uvTalMenos(l)
  if not uvTalPodeMenos(l) then return end
  local n = daLinha(l).n
  uvTalMarcado[n] = uvTalMarcado[n] > 1 and uvTalMarcado[n] - 1 or nil
end
function uvTalClica(l, coluna)
  uvTalLinha = l
  if coluna == 2 then uvTalMais(l) elseif coluna == 3 then uvTalMenos(l) end
end
function uvTalGrau(l) local t = daLinha(l) return t and uvTalTem(t.n) + (uvTalMarcado[t.n] or 0) or 0 end
function uvTalGraus(l) local t = daLinha(l) return t and t.graus or 0 end
function uvTalMudou() return next(uvTalMarcado) ~= nil or next(uvPerMarcado) ~= nil end

function uvTalAcoes()
  local a = {}
  for _, t in ipairs(uvTal) do
    local g = uvTalTem(t.n)
    for k = g + 1, g + (uvTalMarcado[t.n] or 0) do a[#a + 1] = string.format('ApplySpellRES("UVQ%02d%d",Myself)', t.n, k) end
  end
  return a
end
-- Pronto: entrega pela mesma fila da janela de aparencia, que espera a pessoa estar no jogo
function uvTalPronto()
  local c = pessoa()
  local vaga = c and uvTalAchaVaga(c.name)
  if not vaga or not uvTalMudou() then return end
  local a, k = uvTalAcoes(), chave()
  uvTalPedido[k] = uvTalPedido[k] or {}
  for _, x in ipairs(uvPerAcoes()) do a[#a + 1] = x end
  for n, m in pairs(uvPerMarcado) do uvTalPedido[k]['p' .. n] = uvPerTem(n) + m end
  for n, m in pairs(uvTalMarcado) do uvTalPedido[k][n] = uvTalTem(n) + m end
  a[#a + 1] = 'SetGlobal("UVQP' .. vaga .. '","GLOBAL",1)'
  uvAparEntrega(c.name, a, vaga - 1)
  uvTalMarcado, uvPerMarcado = {}, {}
end

-- P90, as pericias (a segunda aba da janela). Regras do Icewind Dale 2; as tabelas vem do gerar_pericias.py
uvPerMarcado, uvPerLinha, uvPerAba = {}, nil, false
local function coluna(x) return barbaro(x) and 'BBN' or uvPerColuna[x.id] end
-- { {coluna, nivel} } da pessoa, o maior nivel (ate 30) e a Inteligencia
local function deQuem(c)
  local r, maior = {}, 0
  for _, x in ipairs(uvTalClasses(c)) do
    local col = coluna(x)
    if col then r[#r + 1] = { col, math.min(x.nivel, 30) } maior = math.max(maior, math.min(x.nivel, 30)) end
  end
  return r, maior, c.attr and tonumber(c.attr.int and c.attr.int.base) or 10
end
-- pontos: os da classe (a que da mais) mais o ajuste de Inteligencia, ao menos 1 por nivel; quatro vezes no primeiro; humano, 2 no primeiro e 1 em cada um dos outros
function uvPerDevidos(c)
  local quem, maior, int = deQuem(c)
  if maior == 0 then return 0 end
  local por = 0
  for _, x in ipairs(quem) do por = math.max(por, uvPerPontos[x[1]]) end
  por = math.max(1, por + math.floor((int - 10) / 2))
  local humano = idPorNome('r', Infinity_FetchString(c.race)) == uvTalRaca.HUMAN
  return por * (3 + maior) + (humano and 1 + maior or 0)
end
-- quanto custa cada ponto (1 na pericia da classe, 2 na de fora; nil = a classe nao usa) e ate onde vai: nivel + 3, a metade na de fora
function uvPerRegra(p, c)
  local quem, maior = deQuem(c)
  local custo, nivel
  for _, x in ipairs(quem) do
    if not p.so or p.so[x[1]] then
      custo = math.min(custo or 2, p.custo[x[1]] or 2)
      nivel = math.max(nivel or 0, x[2])
    end
  end
  if not custo then return nil, 0 end
  if not p.so then nivel = maior end
  return custo, custo == 1 and nivel + 3 or math.floor((nivel + 3) / 2)
end
function uvPerRestam()
  local c = pessoa()
  if not c or not uvPer or not uvTalCerto() then return 0 end
  local n = uvPerDevidos(c)
  for _, p in ipairs(uvPer) do n = n - (uvPerTem(p.n) + (uvPerMarcado[p.n] or 0)) * (uvPerRegra(p, c) or 1) end
  return math.max(0, n)
end
function uvPerAbre()
  uvPerMarcado, uvPerLinha = {}, nil
  uvPerAba = uvPer ~= nil and uvTalRestam() == 0 and uvPerRestam() > 0
end
function uvPerNome(l) return uvPer[l] and uvPer[l].nome or '' end
function uvPerValor(l) local p = uvPer[l] return p and uvPerTem(p.n) + (uvPerMarcado[p.n] or 0) or 0 end
function uvPerPodeMais(l)
  local p, c = uvPer[l], pessoa()
  if not p or not c then return false end
  local custo, teto = uvPerRegra(p, c)
  return custo ~= nil and uvPerValor(l) < teto and uvPerRestam() >= custo
end
function uvPerPodeMenos(l) local p = uvPer[l] return p ~= nil and uvPerMarcado[p.n] ~= nil end
function uvPerApagado(l) local c = pessoa() return uvPerValor(l) == 0 and (not c or not uvPer[l] or not uvPerPodeMais(l)) end
function uvPerClica(l, coluna_)
  uvPerLinha = l
  local p = uvPer[l]
  if not p then return end
  if coluna_ == 2 and uvPerPodeMais(l) then uvPerMarcado[p.n] = (uvPerMarcado[p.n] or 0) + 1
  elseif coluna_ == 3 and uvPerPodeMenos(l) then uvPerMarcado[p.n] = uvPerMarcado[p.n] > 1 and uvPerMarcado[p.n] - 1 or nil end
end
function uvPerTexto()
  local p, c = uvPer[uvPerLinha or 0], pessoa()
  if not p or not c then return 'Escolha uma perícia da lista para ver o que ela faz. Segure o botão para somar mais depressa.' end
  local custo, teto = uvPerRegra(p, c)
  return p.nome .. '\n\n' .. p.texto .. '\n\n' .. (custo and 'Cada ponto custa ' .. custo .. '. Neste nível vai até ' .. teto .. '.' or 'A classe desta pessoa não usa esta perícia.')
end
function uvPerDela() -- as que a pessoa ja tem, para a aba de pericias da ficha
  local out = {}
  if uvPer and uvTalCerto() then
    for _, p in ipairs(uvPer) do
      local g_ = uvPerTem(p.n)
      if g_ > 0 then out[#out + 1] = p.nome .. ': ' .. g_ end
    end
  end
  return out
end
function uvPerAcoes()
  local a = {}
  for _, p in ipairs(uvPer or {}) do
    local m = uvPerMarcado[p.n]
    if m then
      local g_ = uvPerTem(p.n)
      -- cada magia traz o valor inteiro; so a que da usos por dia precisa passar por todos os pontos
      for k = p.passo and g_ + 1 or g_ + m, g_ + m do a[#a + 1] = string.format('ApplySpellRES("UVP%02d%02d",Myself)', p.n, k) end
    end
  end
  return a
end

-- o botao da ficha acende quando ha o que escolher
function uvTalBotao()
  local n, m = uvTalRestam(), uvPerRestam()
  return n > 0 and 'Talentos (' .. n .. ')' or m > 0 and 'Perícias (' .. m .. ')' or uvPer and 'Talentos e perícias' or 'Talentos'
end
function uvTalAcende() return uvTalRestam() > 0 or uvPerRestam() > 0 end
