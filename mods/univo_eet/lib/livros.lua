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

-- paginas do mago das viagens (P290, P291): {'abre'} vai para o livro do Vale que vem depois dela; {'fecha', livro} e a ultima daquele livro; {'meio', livro} e daquele livro, na ordem dela. Quem escreve a pagina a registra em m_uvlivp.lua
function uvLivroPapel(ref)
	local p = (uvLivroPaginas or {})[ref]
	return p and p[1] or nil, p and p[2] or nil
end

-- todas as anotacoes, da mais antiga para a mais nova, cada uma com o jogo dela
function uvLivroTodas()
	local todas = {}
	local peso = {abre = -1, fecha = 1}
	local function poe(e, ref, missao)
		ref = tonumber(ref)
		if ref then table.insert(todas, {quando = tonumber(e.recvTime) or 0, data = e.timeStamp or '', ref = ref, missao = missao, papel = uvLivroPapel(ref)}) end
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
		local x, y = peso[a.papel] or 0, peso[b.papel] or 0
		if x ~= y then return x < y end
		return a.ref < b.ref
	end)
	local function vale(j) return j == uvLivroSiglas.IWD1 or j == uvLivroSiglas.IWD2 end
	-- a nota do jogador e do jogo em que ele estava: o da anotacao anterior a ela; antes de todas, o da seguinte; sem nenhuma, o do lugar da equipe
	-- depois do fecho a equipe ja esta em casa: a nota seguinte e do jogo de onde ela tinha partido
	local jogo, casa, ultimo = nil, nil, nil
	for _, x in ipairs(todas) do
		if x.papel == 'abre' then
			x.antes = ultimo or jogo -- se nao houver Vale depois: o ultimo visitado; sem nenhum, o jogo em que se estava
		elseif x.papel == 'fecha' then
			local _, livro = uvLivroPapel(x.ref)
			x.jogo, ultimo, jogo = livro, livro, casa
		else
			local _, livro = uvLivroPapel(x.ref) -- {'meio', livro}: escrita dentro do Vale por mod posto depois da tabela das faixas
			jogo = livro or uvLivroDe(x.ref) or jogo
			x.jogo = jogo
			if vale(jogo) then ultimo = jogo else casa = jogo end
		end
	end
	if not jogo then
		local ok, n = pcall(Infinity_GetScriptVarInt, 'UVLUGAR')
		local aqui = ok and uvGuiaDados and uvGuiaDados[tonumber(n) or 0]
		jogo = aqui and uvLivroSiglas[aqui.jogo] or 2
	end
	local proximo = nil
	for i = #todas, 1, -1 do
		local x = todas[i]
		if x.papel == 'abre' then
			x.jogo = proximo or x.antes or jogo
		else
			if x.jogo then jogo = x.jogo else x.jogo = jogo end
			if vale(x.jogo) then proximo = x.jogo end
		end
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
	Infinity_PushMenu(ui2Ficha and 'UV_LIVRO' or 'UV_LIVRO_ESCURO') -- ui2Ficha so existe com a interface do Icewind Dale 2; sem ela as artes da outra janela nao existem
end
