-- m_uvtroc.lua - P182 e P333: leva duas opcoes da pagina Todas as Opcoes ao roteiro do jogo (lib/virtude.tph). Pega carona no relogio da m_uvapar.lua, como a m_uvtale.lua.
-- 'Alinhamento Pelos Atos' desligada: UVVIRTD em 1. 'Queda do Titulo' ligada, como nasce: UVVIRTF em 1.
if uvAparTick and not uvTrocaAntes then
	uvTrocaAntes, uvTrocaQuando = uvAparTick, 0
	uvAparTick = function()
		local t = Infinity_GetClockTicks()
		if t >= uvTrocaQuando and e:GetActiveEngine() == worldScreen then
			uvTrocaQuando = t + 2000
			-- { opcao, de fabrica, variavel, valor da opcao que poe a variavel em 1 }
			for _, o in ipairs({ { 'Alinhamento Pelos Atos', 1, 'UVVIRTD', 0 }, { 'Queda do Titulo', 1, 'UVVIRTF', 1 } }) do
				local quer = (tonumber(Infinity_GetINIValue('Univo Fala', o[1], o[2])) or o[2]) == o[4] and 1 or 0
				if (tonumber(Infinity_GetScriptVarInt(o[3])) or 0) ~= quer then
					local c = C or CLUAConsole:new()  -- sem o modo de depuracao o C nao existe
					c:SetGlobal(o[3], 'GLOBAL', quer)
				end
			end
		end
		return uvTrocaAntes()
	end
end
