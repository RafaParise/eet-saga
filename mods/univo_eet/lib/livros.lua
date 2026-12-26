-- Diarios da saga (P233): cada livro mostra o que se anotou num jogo so. Le o diario do proprio jogo (quests, looseEntries e userNotes, do ui.menu); nao muda nada nele.
uvLivroNomes = {'The Black Pits', "Baldur's Gate", 'Cerco de Dragonspear', 'Shadows of Amn', 'Throne of Bhaal', 'Icewind Dale', 'Icewind Dale II'}
uvLivroSiglas = {BP = 1, BG1 = 2, SoD = 3, BG2 = 4, ToB = 5, IWD1 = 6, IWD2 = 7}
uvLivroAtual, uvLivroLinhas, uvLivroSel, uvLivroConta = 0, {}, 0, 0

-- o numero do livro cuja descricao esta aberta, ou nil
function uvLivroNaMao()
	local r = itemDesc and itemDesc.item and itemDesc.item.res
	return r and tonumber(tostring(r):lower():match('^uvlivr([1-7])$')) or nil
end

-- de que jogo e a anotacao: a ultima faixa que comeca antes dela. O texto que o jogador escreveu nao tem jogo no numero
function uvLivroDe(ref)
	local j = nil
	if ref and ref < 3000000 then
		for _, f in ipairs(uvLivroFaixas or {}) do
			if f[1] > ref then break end
			j = f[2]
		end
	end
	return j
end

function uvLivroTexto(ref)
	local t = Infinity_FetchString(ref)
	return t and t ~= '' and t or tostring(ref)
end

-- todas as anotacoes, da mais antiga para a mais nova, cada uma com o jogo dela
function uvLivroTodas()
	local todas = {}
	local function poe(e, ref, missao)
		if tonumber(ref) then table.insert(todas, {quando = tonumber(e.recvTime) or 0, data = e.timeStamp or '', ref = tonumber(ref), missao = missao}) end
	end
	for _, q in pairs(quests or {}) do
		for _, o in pairs(q.objectives) do
			for _, e in pairs(o.entries) do
				if e.stateType ~= nil and e.stateType ~= const.ENTRY_TYPE_NONE then poe(e, e.id, q.text) end
			end
		end
	end
	for _, e in pairs(looseEntries or {}) do poe(e, e.text) end
	for _, e in pairs(userNotes or {}) do poe(e, e.text) end
	table.sort(todas, function(a, b)
		if a.quando ~= b.quando then return a.quando < b.quando end
		return a.ref < b.ref
	end)
	-- a nota do jogador e do jogo em que ele estava: o da anotacao anterior a ela; antes de todas, o da seguinte; sem nenhuma, o do lugar da equipe
	local jogo = nil
	for _, x in ipairs(todas) do
		jogo = uvLivroDe(x.ref) or jogo
		x.jogo = jogo
	end
	if not jogo then
		local ok, n = pcall(Infinity_GetScriptVarInt, 'UVLUGAR')
		local aqui = ok and uvGuiaDados and uvGuiaDados[tonumber(n) or 0]
		jogo = aqui and uvLivroSiglas[aqui.jogo] or 2
	end
	for i = #todas, 1, -1 do
		if todas[i].jogo then jogo = todas[i].jogo else todas[i].jogo = jogo end
	end
	return todas
end

function uvLivroMonta(n)
	uvLivroLinhas, uvLivroConta, uvLivroSel = {}, 0, 0
	for _, x in ipairs(uvLivroTodas()) do
		if x.jogo == n then
			uvLivroConta = uvLivroConta + 1
			local titulo = x.data
			local nome = x.missao and uvLivroTexto(x.missao):match('^[^\r\n]+') or x.ref >= 3000000 and 'Nota sua' or nil
			if nome then titulo = (titulo ~= '' and titulo .. ' - ' or '') .. nome end
			if titulo ~= '' then table.insert(uvLivroLinhas, {titulo = true, texto = titulo}) end
			table.insert(uvLivroLinhas, {texto = uvLivroTexto(x.ref)})
		end
	end
end

function uvLivroLinha(i, titulo)
	local x = uvLivroLinhas[i]
	return x and (x.titulo or false) == titulo and x.texto or ''
end

function uvLivroResumo()
	if uvLivroConta == 0 then return 'As páginas ainda estão em branco.' end
	return uvLivroConta == 1 and '1 anotação' or uvLivroConta .. ' anotações'
end

function uvLivroAbre(n)
	uvLivroAtual = n
	uvLivroMonta(n)
	Infinity_PushMenu('UV_LIVRO')
end
