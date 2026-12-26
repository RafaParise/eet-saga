-- Guia (P29 e P30): as missoes do lugar onde a equipe esta e o que falta neste jogo da saga. Le o diario do proprio jogo; nao muda nada nele.
uvGuiaPag, uvGuiaAberta, uvGuiaLinhas, uvGuiaSel = 1, {}, {}, 0

function uvGuiaLugar()
	local ok, n = pcall(Infinity_GetScriptVarInt, 'UVLUGAR')
	return ok and tonumber(n) or 0
end

function uvGuiaTexto(n)
	if not n or n <= 0 then return '' end
	local t = Infinity_FetchString(n) or ''
	return (t:match('^[^\r\n]+') or '')
end

-- 0 = ainda nao encontrada, 1 = em curso, 2 = feita
function uvGuiaEstado(missao)
	for _, q in pairs(quests) do
		if q.text == missao then
			local s = q.stateType
			if s == const.ENTRY_TYPE_COMPLETE then return 2 end
			if s ~= nil and s ~= const.ENTRY_TYPE_NONE then return 1 end
			return 0
		end
	end
	return 0
end

function uvGuiaMonta()
	uvGuiaLinhas = {}
	for n, d in ipairs(uvGuiaDados) do d.num = n end
	local aqui = uvGuiaDados[uvGuiaLugar()]
	local lugares = {}
	if uvGuiaPag == 1 then
		if aqui then lugares = {aqui} end
	else
		for _, d in ipairs(uvGuiaDados) do
			if aqui and d.jogo == aqui.jogo then table.insert(lugares, d) end
		end
		for _, d in ipairs(uvGuiaEquipe or {}) do -- as dos companheiros e as que acontecem em muitos lugares
			if aqui and d.jogo == aqui.jogo then table.insert(lugares, d) end
		end
	end
	local grupos, vista, fora = {{}, {}, {}}, {}, {}
	for _, d in ipairs(lugares) do
		for _, m in ipairs(uvGuiaFora and d.num and uvGuiaFora[d.num] or {}) do -- o jogo nao registra: sem estado
			table.insert(fora, {missao = m[1], quem = m[2], estado = 3, lugar = d.nome})
		end
		for _, m in ipairs(d) do
			if not vista[m[1]] then
				vista[m[1]] = true
				local e = uvGuiaEstado(m[1])
				table.insert(grupos[e == 1 and 1 or e == 0 and 2 or 3], {missao = m[1], quem = m[2], estado = e, lugar = d.nome, anda = d.andam})
			end
		end
	end
	for _, g in ipairs(grupos) do for _, x in ipairs(g) do table.insert(uvGuiaLinhas, x) end end
	for _, x in ipairs(fora) do table.insert(uvGuiaLinhas, x) end
	uvGuiaConta = {#grupos[1], #grupos[2], #grupos[3], #fora}
end

function uvGuiaTitulo()
	local aqui = uvGuiaDados[uvGuiaLugar()]
	local nome = aqui and uvGuiaTexto(aqui.nome) or ''
	if nome == '' then nome = 'Este lugar' end
	if uvGuiaPag == 2 then nome = 'O que falta nesta parte da saga' end
	return nome
end

function uvGuiaResumo()
	local c = uvGuiaConta or {0, 0, 0, 0}
	if c[1] + c[2] + c[3] + c[4] == 0 then return 'Nenhuma missão começa aqui.' end
	return c[1] .. ' em curso, ' .. c[2] .. ' por descobrir, ' .. c[3] .. ' feitas' .. (c[4] > 0 and ', ' .. c[4] .. ' fora do diário' or '')
end

function uvGuiaLinha(i)
	local x = uvGuiaLinhas[i]
	if not x then return '' end
	local lugar = uvGuiaPag == 2 and uvGuiaTexto(x.lugar) or ''
	if lugar ~= '' then lugar = ' (' .. lugar .. ')' end
	if x.estado == 3 then -- o jogo nao guarda se foi feita: o guia nao finge que sabe
		if not uvGuiaAberta[x.missao] then return 'Fora do diário' .. lugar .. '. Clique para ver a pista.' end
		local quem = uvGuiaTexto(x.quem)
		return x.missao .. (quem ~= '' and ': procure ' .. quem or ': procure pelo lugar') .. lugar .. ' (o jogo não marca quando é feita)'
	end
	if x.estado == 2 then return 'Feita: ' .. uvGuiaTexto(x.missao) .. lugar end
	if x.estado == 1 then return 'Em curso: ' .. uvGuiaTexto(x.missao) .. lugar end
	if uvGuiaAberta[x.missao] then
		local quem = uvGuiaTexto(x.quem)
		return uvGuiaTexto(x.missao) .. (quem ~= '' and ((x.anda and ': missão de ' or ': procure ') .. quem) or x.anda and ': pode começar em vários lugares' or ': procure pelo lugar') .. lugar
	end
	return 'Por descobrir' .. lugar .. '. Clique para ver a pista.'
end

function uvGuiaClique()
	local x = uvGuiaLinhas[uvGuiaSel]
	if x and (x.estado == 0 or x.estado == 3) then uvGuiaAberta[x.missao] = not uvGuiaAberta[x.missao] end
end

function uvGuiaAbre(pagina)
	uvGuiaPag = pagina or 1
	uvGuiaMonta()
	Infinity_PushMenu('UV_GUIA')
end
