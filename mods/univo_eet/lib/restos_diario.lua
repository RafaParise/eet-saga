-- Diario (1630): o estado da missao e o da anotacao mais recente. Antes, a primeira que concluia fechava para sempre
function uvEstadoDaMissao(quest, estado)
	local quando, fica = -1, estado
	for _, objetivo in pairs(quest.objectives) do
		for _, nota in pairs(objetivo.entries) do
			local s = nota.stateType
			if s == const.ENTRY_TYPE_INPROGRESS or s == const.ENTRY_TYPE_COMPLETE then
				local t = tonumber(nota.recvTime) or 0
				if t > quando or (t == quando and s == const.ENTRY_TYPE_COMPLETE) then quando, fica = t, s end
			end
		end
	end
	return fica
end
