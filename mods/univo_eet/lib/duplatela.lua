-- univo_eet 640: o manual e o resumo da classe dupla (lib/duplatela.tpa explica). uvDD = os dados desta instalacao, em m_uvdupd.lua
uvDupla = nil
local MAGO, GUERREIRO, CLERIGO, LADRAO, DRUIDA, PATRULHEIRO = 1, 2, 3, 4, 11, 12
local PRO = { [MAGO] = 'mago', [GUERREIRO] = 'lutador', [CLERIGO] = 'clérigo', [LADRAO] = 'ladrão', [DRUIDA] = 'druida', [PATRULHEIRO] = 'patrulheiro' }
local DORME = {
  [MAGO] = 'as magias arcanas (o livro fica guardado)', [GUERREIRO] = 'os ataques e o acerto de lutador',
  [CLERIGO] = 'as magias divinas e expulsar mortos-vivos', [LADRAO] = 'as habilidades de ladrão, o ataque pelas costas e as armadilhas',
  [DRUIDA] = 'as magias da natureza e as formas animais', [PATRULHEIRO] = 'a furtividade e as magias da natureza',
}
local GANHA = {
  [MAGO] = '- Livro de magias arcanas: começa com magias de 1º nível e aprende de pergaminhos.\n- Usa varinhas, cajados e pergaminhos de mago.\n- Não lança magia arcana vestindo armadura.',
  [GUERREIRO] = '- Melhor acerto (THAC0) a cada nível e ataques extras nos níveis 7 e 13.\n- Até 5 estrelas em cada arma.',
  [CLERIGO] = '- Magias divinas, sem precisar de livro.\n- Expulsa mortos-vivos.\n- Só golpeia com arma sem lâmina.',
  [LADRAO] = '- Abrir fechaduras, achar armadilhas, furtar, esconder-se e mover-se em silêncio, com pontos a cada nível.\n- Ataque pelas costas.\n- Habilidades de ladrão não funcionam com armadura mais pesada que couro.',
  [DRUIDA] = '- Magias da natureza, sem precisar de livro.\n- Formas animais, nos níveis abaixo.',
  [PATRULHEIRO] = '- Furtividade.\n- Magias da natureza em níveis altos.',
}
local MANUAL = [[
CLASSE DUPLA: LEIA ANTES

Você para de evoluir na classe de hoje e recomeça do nível 1 em outra. Não há volta. Nada muda até você apertar PRONTO no fim: antes disso, VOLTAR ou CANCELAR fecha a tela e deixa tudo como está.

1. O QUE ADORMECE
As habilidades da classe antiga dormem. O acerto (THAC0) e as proteções passam a ser os da classe nova, no nível 1.

2. QUANDO VOLTA
Quando a classe nova chegar a UM NÍVEL A MAIS que a antiga. Aí valem as duas, com o melhor de cada uma. A partir daí as duas podem subir juntas: salve o jogo e, em Carregar, abra o save novo chamado "Classes unidas", que aparece sozinho em alguns segundos (no computador, abrindo o jogo pelo atalho). Sem abrir esse save, só a classe nova continua subindo.%s

3. A VIDA
Você não perde nenhum ponto de vida, mas só volta a ganhar depois que a classe nova passar a antiga.

4. AS PERÍCIAS
Nenhuma estrela se perde: as da classe antiga continuam valendo, mesmo acima do limite da nova. O limite só vale para pontos novos.

5. AS ARMAS
A escolha é sua. Uma estrela em arma que a classe nova não usa continua com você, mas a arma não pode ser usada. Quando a antiga voltar, valem as regras da combinação das duas. O que você estiver vestindo ou empunhando e a classe nova não usar vai para a mochila; com a mochila cheia, CAI NO CHÃO aos seus pés: abra espaço antes, ou recolha depois.

6. QUEM PODE
Só humanos, a partir do nível 2, com 15 ou mais nos atributos principais da classe de hoje e 17 ou mais nos da nova. O alinhamento também conta: a lista só mostra as classes permitidas.

DICA: trocar cedo demais deixa a classe antiga fraca para sempre; trocar tarde demais alonga muito o tempo adormecido. Entre os níveis 7 e 9 a espera ainda é curta.

Aperte CLASSE para escolher. Antes de confirmar, você verá um resumo com tudo o que muda.]]
local ARMADURA = { { 'a2', 'armadura de couro' }, { 'a3', 'cota de malha' }, { 'a4', 'armadura de placas' }, { 'e1', 'broquel' }, { 'e2', 'escudo pequeno' }, { 'e3', 'escudo médio' },
  { 'e4', 'escudo grande' }, { 'k', 'capacete' } }

local function milhar(n)
  local s = tostring(math.floor(n)):reverse():gsub('(%d%d%d)', '%1.'):reverse()
  return (s:gsub('^%.', ''))
end
local function nome(ref) return type(ref) == 'number' and Infinity_FetchString(ref) or tostring(ref) end

-- 0 = nao usa, 1 = so algumas, 2 = usa. quando: 1 = agora, 2 = quando a classe antiga voltar
function uvUsa(par, tipo, quando)
  local t = uvDD.usa[par] and uvDD.usa[par][tipo]
  if not t or uvDD.total[tipo] == 0 then return 0 end
  local parte = t[quando] / uvDD.total[tipo]
  return parte >= 0.5 and 2 or parte >= 0.15 and 1 or 0
end

local function estrelas(f)
  local t = {}
  for l in (f.proficiencies.weapons.current .. '\n' .. f.proficiencies.fightingstyles.current .. '\n'):gmatch('(.-)\n') do
    local n, e = l:match('^(.-)%s*(%++)%s*$')
    if n then t[#t + 1] = { n, #e } end
  end
  return t
end

-- "Clérigo(a)" na ficha, "Clérigo" na tabela
local function liso(x) return (x:gsub('%b()', ''):gsub('%b[]', ''):lower()) end

-- a ficha de hoje, guardada antes de abrir a tela
function uvDuplaGuarda()
  local f = characters[currentID]
  local d = { nome = f.name, classe = f.class, nivel = tonumber(f.level.current), vida = f.HP.max, quem = currentID }
  for i, x in ipairs(uvDD.classes) do
    if liso(Infinity_FetchString(x[1])) == liso(f.class) then d.id, d.kit = x[2], x[3] break end
  end
  d.estrelas = estrelas(f)
  uvDupla = d
end

-- chamada a cada quadro pela ficha. Escolher a classe e cancelar apaga todas as estrelas e deixa as magias escolhidas (defeito do jogo original): aqui tudo volta
function uvDuplaVolta()
  local d = uvDupla
  if not d or not d.passo then return true end
  local agora = Infinity_GetClockTicks()
  if e:GetActiveEngine() == createCharScreen then d.fim = nil return true end
  if not d.fim then d.fim = agora + 400 return true end -- a ficha leva um instante para se refazer
  if agora < d.fim then return true end
  if not d.faz then
    local f = characters[d.quem]
    if not f or f.class ~= d.classe then uvDupla = nil return true end -- confirmou
    d.faz = {}
    local tem, id = {}, {}
    for _, x in ipairs(estrelas(f)) do tem[x[1]] = x[2] end
    for _, p in ipairs(uvDD.pericias) do id[Infinity_FetchString(p[2])] = p[1] end
    for _, x in ipairs(d.estrelas) do
      if (tem[x[1]] or 0) < x[2] and id[x[1]] then d.faz[#d.faz + 1] = 'ApplySpellRES("uvdc' .. id[x[1]] .. x[2] .. '",Myself)' end
    end
    if d.magias then d.faz[#d.faz + 1] = 'ApplySpellRES("uvdm",Myself)' end
    if #d.faz == 0 then uvDupla = nil return true end
    d.lugar = -1
  end
  if #d.faz == 0 then
    uvDupla = nil
    Infinity_OnPortraitLClick(d.lugar) -- refaz a ficha na tela, ja com as estrelas
    return true
  end
  -- o alvo do Eval e o lugar do retrato (0 a 5), que a ficha nao diz: clica um por um ate a pessoa aparecer
  if d.lugar >= 0 and currentID == d.quem then
    local c = C or (CLUAConsole and CLUAConsole:new())
    if not c then Infinity_Log('UVDUPLA sem console para devolver as estrelas') uvDupla = nil return true end
    for _, x in ipairs(d.faz) do c:Eval(x, d.lugar) end
    d.faz, d.fim = {}, agora + 600
    return true
  end
  d.lugar = d.lugar + 1
  if d.lugar > 5 then Infinity_Log('UVDUPLA sem retrato para devolver as estrelas') uvDupla = nil return true end
  Infinity_OnPortraitLClick(d.lugar)
  d.fim = agora + 60
  return true
end

-- Voltar um passo depois de escolher a classe apaga as estrelas tambem, e confirmar depois disso as perderia de vez: por isso voltar cancela tudo,
-- e a ficha fica como estava (uvDuplaVolta). Um passo por quadro
local function vigia(d, passo)
  if passo == 26 then d.magias = true end -- escolhendo as magias do mago novo
  -- quem vira patrulheiro escolhe o inimigo racial (passo 10) DEPOIS das pericias: conta como adiante, senao a tela se fechava sozinha
  if passo < const.STEP_DUALCLASS_CLASS then passo = 26 end
  local pericias = Infinity_IsMenuOnStack('CHARGEN_PROFICIENCIES')
  if (d.mais and passo < d.mais) or (d.pericias and not pericias and passo == const.STEP_DUALCLASS_PROFICIENCIES) then d.desiste = true end
  d.mais, d.pericias = math.max(d.mais or 0, passo), pericias
  if d.desiste then createCharScreen:OnCancelButtonClick() end
  return d.desiste
end

local function lista(par, quando, qual, tipos)
  local t = {}
  for _, x in ipairs(tipos) do
    if uvUsa(par, x[1], quando) == qual then t[#t + 1] = x[2] end
  end
  return table.concat(t, ', ')
end
local function blocos(par, quando, tipos)
  local s = ''
  for _, x in ipairs({ { 2, 'Pode usar: ' }, { 1, 'Só algumas: ' }, { 0, 'Não pode: ' } }) do
    local l = lista(par, quando, x[1], tipos)
    if l ~= '' then s = s .. x[2] .. l .. '.\n' end
  end
  return s
end

local function resumo()
  local d = uvDupla
  local c = chargen.class[currentChargenClass]
  if not d or not d.id or not c then Infinity_Log('UVDUPLA sem ficha: ' .. tostring(d and d.classe)) return Infinity_FetchString(10811) end
  local n, par = c.id, d.id * 100 + c.id
  local armas, tipo = {}, {}
  for _, p in ipairs(uvDD.pericias) do
    local x = Infinity_FetchString(p[2])
    tipo[x] = p[1]
    if p[1] < 111 or p[1] == 115 then armas[#armas + 1] = { p[1], x } end
  end
  local antiga, nova = PRO[d.id], PRO[n]
  local s = 'RESUMO: CONFIRA ANTES DE PRONTO\n\n' .. d.nome .. ': ' .. d.classe .. ' nível ' .. d.nivel .. ' vira ' .. nova .. ' nível 1.\nNada mudou ainda. PRONTO confirma e não tem volta; CANCELAR desfaz.\n'
  local volta = uvDD.xp[n][d.nivel + 1]
  s = s .. '\nQUANDO A CLASSE ANTIGA VOLTA\nNo nível ' .. (d.nivel + 1) .. ' de ' .. nova .. (volta and (', com ' .. milhar(volta) .. ' pontos de experiência') or '') .. '. Até lá dormem ' .. DORME[d.id] .. '. Depois, salve e abra o save "Classes unidas" para as duas subirem juntas.\n'

  s = s .. '\nSUAS PERÍCIAS\n'
  local tem, linhas = {}, {}
  for _, x in ipairs(d.estrelas) do tem[x[1]] = x[2] linhas[#linhas + 1] = x[1] end
  local novas = {}
  for _, p in ipairs(chargen.proficiency or {}) do
    local x, v = nome(p.name), tonumber(p.value) or 0
    if v > 0 then -- na mudanca de classe a contagem da tela comeca em 0
      if not tem[x] then linhas[#linhas + 1] = x end
      novas[x] = true
      tem[x] = math.max(tem[x] or 0, v)
    end
  end
  for _, x in ipairs(linhas) do
    local t = tipo[x]
    s = s .. x .. ' ' .. string.rep('+', tem[x]) .. (novas[x] and ' (ponto novo)' or '')
    if t and (t < 111 or t == 115) and uvUsa(par, t, 1) == 0 then
      s = s .. (uvUsa(par, t, 2) > 0 and ': guardada; a arma só volta quando a classe antiga voltar' or ': guardada, mas esta combinação nunca usa a arma')
    end
    s = s .. '\n'
  end
  if #linhas == 0 then s = s .. 'Nenhuma.\n' end

  s = s .. '\nARMAS, A PARTIR DE AGORA\n' .. blocos(par, 1, armas) .. 'O limite de pontos novos é o de ' .. nova .. '.\n'
    .. 'O que estiver em uso e não puder mais ser usado vai para a mochila; se ela estiver cheia, cai no chão.\n'
  s = s .. '\nARMAS, QUANDO A ANTIGA VOLTAR\n' .. blocos(par, 2, armas)
  s = s .. '\nARMADURAS, ESCUDOS E CAPACETES, AGORA\n' .. blocos(par, 1, ARMADURA) .. '\nQUANDO A ANTIGA VOLTAR\n' .. blocos(par, 2, ARMADURA)
  if d.kit then s = s .. '\nAs proibições de equipamento do seu kit continuam valendo sempre.\n' end

  s = s .. '\nHABILIDADES ACRESCENTADAS\n' .. GANHA[n] .. '\n'
  local ordem, niveis = {}, {}
  for _, x in ipairs(uvDD.poderes[n] or {}) do
    local k = (type(x[2]) == 'number' and Infinity_FetchString(x[2]) or x[2]):gsub('^.*Habilidade Passiva:%s*', '')
    if k ~= '' then
      if not niveis[k] then niveis[k] = {} ordem[#ordem + 1] = k end
      local v = niveis[k]
      if v[#v] ~= x[1] then v[#v + 1] = x[1] end
    end
  end
  for _, k in ipairs(ordem) do
    local v = niveis[k]
    local mais = #v > 5
    s = s .. '- ' .. k .. ': nível ' .. table.concat(v, ', ', 1, math.min(#v, 5)) .. (mais and ' e adiante' or '') .. '\n'
  end

  local p = uvDD.protecoes[n]
  s = s .. '\nO RESTO QUE MUDA\nVida: continua ' .. d.vida .. '. Só volta a crescer no nível ' .. (d.nivel + 1) .. ' de ' .. nova .. '.\n'
    .. 'THAC0 base: ' .. uvDD.thac0[d.id][d.nivel] .. ' vira ' .. uvDD.thac0[n][1] .. ' (quanto menor, melhor). Volta ao melhor dos dois quando a antiga voltar.\n'
    .. 'Proteções base: morte ' .. p[1] .. ', varinhas ' .. p[2] .. ', petrificação ' .. p[3] .. ', sopro ' .. p[4] .. ', magias ' .. p[5] .. '.\n'
    .. 'Experiência: a de ' .. nova .. ' começa em 0.'
  return s
end

-- chamada a cada quadro pela tela: so refaz o texto quando o passo muda
function uvDuplaTexto()
  local passo = createCharScreen:GetCurrentStep()
  local d = uvDupla or {}
  if uvDupla and vigia(d, passo) then return d.texto or '' end
  if d.passo ~= passo or not d.texto then
    d.passo = passo
    if passo == const.STEP_DUALCLASS_DONE then
      local ok, t = pcall(resumo)
      if not ok then Infinity_Log('UVDUPLA ERRO ' .. tostring(t)) end
      d.texto = ok and t or Infinity_FetchString(10811) -- um erro nosso nunca pode deixar o jogador sem o aviso do jogo
    else
      d.texto = MANUAL:format(d.nivel and (' No seu caso, no nível ' .. (d.nivel + 1) .. ' da classe nova.') or '')
    end
  end
  return d.texto
end
