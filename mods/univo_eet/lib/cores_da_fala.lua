-- m_uvcor.lua - P183: as respostas que pesam na conta de virtude vem com a cor no proprio texto (lib/cores_da_fala.tph): bom em verde, neutro em azul, mau em vermelho.
-- Aqui: apagar a cor quando a opcao esta desligada ou quando a resposta e a escolhida (que o jogo pinta de branco). Opcao: pagina Todas as Opcoes, 'Cores da Fala'.
uvCoresDaFala = {'ff60d860', 'ffffb878', 'ff5020ff'}
uvCorLigada, uvCorFala = true, nil
function uvCorDaFala(texto, escolhida)
	if uvCorFala ~= worldNPCDialogText then
		uvCorFala = worldNPCDialogText
		uvCorLigada = (tonumber(Infinity_GetINIValue('Univo Fala', 'Cores da Fala', 1)) or 1) ~= 0
	end
	if uvCorLigada and not escolhida then return texto end
	for _, c in ipairs(uvCoresDaFala) do texto = string.gsub(texto, '%^0x' .. c .. '(.-)%^%-', '%1') end
	return texto
end
