-- P128, P131, P132: Rupert com a janela de cores (m_uvapar.lua) no lugar das tintas de beber.
-- Dois modos: uvModo.rupert (na loja: pintar agora ou levar a tinta, 20 de ouro por parte) e uvModo.res (usar uma tinta da mochila).
-- Nada e cobrado, dado ou gasto dentro da janela: tudo vai junto para a fila e a propria pessoa paga e recebe quando a tela do jogo volta.
uvPreco = 20
uvRupertLoja = 'Rupert: pintar ou levar a tinta' -- o nome da loja UVRUPERT, que so existe para abrir a janela
local ANTIGA = { P = 'A', N = 'B', L = 'C', A = 'D', M = 'E', H = 'F' }
local NOVA = {}
for p, l in pairs(ANTIGA) do NOVA[l] = p end

-- o item de cada parte e cor: as 702 do Rupert e as novas (cores 117 a 255 e a pele)
function uvTintaItem(p, cor)
  return ANTIGA[p] and cor < 117 and string.format('JL#P%s%03d', ANTIGA[p], cor) or string.format('UVT%s%02X', p, cor)
end
function uvTintaQual(res)
  res = string.upper(res or '')
  local l, c = string.match(res, '^JL#P([A-F])(%d%d%d)$')
  if l then return NOVA[l], tonumber(c) end
  l, c = string.match(res, '^UVT([HSPNMLA])(%x%x)$')
  if l then return l, tonumber(c, 16) end
end

-- a tinta na descricao do item, so na mochila (modo 0)
function uvTinta()
  return itemDesc.mode == 0 and itemDesc.item ~= nil and itemDesc.item.identified ~= 0 and uvTintaQual(itemDesc.item.res) ~= nil
end
function uvTintaUsa()
  local p, cor = uvTintaQual(itemDesc.item.res)
  uvPedido = { res = string.upper(itemDesc.item.res), parte = p, cor = cor }
  Infinity_PopMenu('ITEM_DESCRIPTION')
  Infinity_PushMenu('CHARACTER_COLOR', 0, 0)
end
function uvTintaMostra()
  uvEsc[uvModo.parte], uvMexeu[uvModo.parte] = uvLugar[uvModo.cor], true
  for i, p in ipairs(uvPartes) do if p[1] == uvModo.parte then uvParte = i end end
end

-- o motor so conta ao Lua a ficha de quem esta selecionado: clica no retrato antes de abrir
local function mostra(vaga)
  Infinity_OnPortraitLClick(vaga)
  Infinity_UpdateLuaStats()
end
-- a loja do Rupert abre a janela por cima, no primeiro desenho (o onOpen da loja zera uvRupVista); fechar a janela fecha a loja
function uvRupLoja()
  if uvRupVista then return '' end
  uvRupVista = true
  if Infinity_FetchString(storeScreen:GetStoreName()) ~= uvRupertLoja then return '' end
  uvPedido = { rupert = true, vaga = 0 }
  mostra(0)
  Infinity_PushMenu('CHARACTER_COLOR', 0, 0)
  return ''
end
function uvRupOutra()
  uvPedido = { rupert = true, vaga = (uvModo.vaga + 1) % Infinity_GetNumCharacters(), levou = uvModo.levou }
  mostra(uvPedido.vaga)
  uvAparAbre()
end

local function marcadas()
  local n, ultima = 0
  for _, p in ipairs(uvPartes) do if uvMexeu[p[1]] then n, ultima = n + 1, p[2] end end
  return n, ultima
end
-- o ouro da equipe menos o que ja esta na fila para ser pago
local function ouro()
  local o = game:GetPartyGold()
  for _, d in ipairs(uvFila) do o = o - (d.ouro or 0) end
  return o
end
function uvModoPode()
  local n = marcadas()
  return n > 0 and (uvModo.res ~= nil or n * uvPreco <= ouro())
end
function uvModoTitulo() return uvModo.res and 'Usar a tinta' or 'As tintas de Rupert' end
function uvModoCancela() return uvModo.levou and 'Sair' or getUiString('CANCEL_BUTTON') end
function uvModoParte(p)
  p = uvPartes[p]
  return uvModo.rupert and uvMexeu[p[1]] and p[2] .. ': ' .. uvPreco or p[2]
end
function uvModoTexto()
  local n, ultima = marcadas()
  if uvModo.res then return 'Esta tinta muda: ' .. (ultima or '') .. '. Cancelar guarda a tinta.' end
  local nome, o, custo = uvAparNaVaga(uvModo.vaga), ouro(), n * uvPreco
  if n == 0 then return (uvModo.levou and 'Tinta na mochila de ' or '') .. nome .. (uvModo.levou and '. ' or ': ') .. uvPreco .. ' de ouro por parte. A equipe tem ' .. o .. '.' end
  local t = nome .. ': ' .. n .. (n == 1 and ' parte, ' or ' partes, ') .. custo .. ' de ouro. '
  return t .. (custo <= o and 'A equipe tem ' .. o .. '.' or 'Faltam ' .. custo - o .. '.')
end

function uvModoSai()
  local loja = uvModo.rupert
  uvAparZera()
  uvModo = nil
  if loja then return function() storeScreen:OnMainDoneButtonClick() end end
end
function uvModoPronto(nome)
  local acoes, vaga, custo = uvAparAcoes(false), uvModo.vaga
  if uvModo.res then
    table.insert(acoes, 1, 'DestroyItem("' .. uvModo.res .. '")')
  else
    custo = marcadas() * uvPreco
    table.insert(acoes, 1, 'TakePartyGold(' .. custo .. ')')
  end
  uvMexeu.modelo = nil -- aqui o modelo e so para ver
  uvAparGuarda(nome)
  uvAparEntrega(nome, acoes, vaga, custo)
  local sai = uvModoSai()
  return sai or function() e:SelectEngine(worldScreen) end
end
function uvRupLeva()
  if not uvModoPode() then return end
  local custo = marcadas() * uvPreco
  local acoes = { 'TakePartyGold(' .. custo .. ')' }
  for _, p in ipairs(uvPartes) do
    if uvMexeu[p[1]] then
      acoes[#acoes + 1] = 'GiveItemCreate("' .. uvTintaItem(p[1], uvPaleta[uvEsc[p[1]]]) .. '",Myself,1,0,0)'
      uvEsc[p[1]], uvMexeu[p[1]] = uvAntes[p[1]], nil
    end
  end
  uvAparEntrega(uvAparNaVaga(uvModo.vaga), acoes, uvModo.vaga, custo)
  uvModo.levou = true
end
