-- gerado por ferramentas/titulos_na_ficha.py (P385 a P388): o titulo de cada um na placa da ficha; a chave e o numero da biografia
uvTitulos = {
	[2837] = "Último Corthala",
	[2839] = "Inventor de Quinquilharias",
	[2840] = "Veterano da Ordem",
	[2864] = "Herdeira de'Arnise",
	[2896] = "Avariel de Baervan",
	[2897] = "Servo do Equilíbrio",
	[10185] = "Furioso de Rasheman",
	[10199] = "Harpista de Tethyr",
	[10203] = "Clériga da Guerra",
	[10206] = "Manto-Cinzento",
	[10216] = "Mago Vermelho de Thay",
	[10217] = "Serva de Shar",
	[10233] = "Filha da Fortaleza da Vela",
	[11569] = "Espada Fiel de Arvoreen",
	[11644] = "Guerreiro de Helm",
	[15155] = "Fúria da Batalha",
	[19053] = "Guarda da Perdição",
	[70788] = "Arauto da Morte",
	[86585] = "Agente de L",
	[210171] = "Assassino",
	[210172] = "Necromante",
	[210181] = "Vingador de Shilmista",
	[210183] = "Gatuna de Iriaebor",
	[210185] = "Furioso de Rasheman",
	[210192] = "Wychlaran de Rasheman",
	[210195] = "Ferreiro de Clangeddin",
	[210196] = "Gatuno de Tethir",
	[210197] = "Escudeiro da Ordem",
	[210198] = "Espada Harpista",
	[210199] = "Harpista de Tethyr",
	[210200] = "Trovador do Vale do Vento",
	[210201] = "Corsária do Exzesus",
	[210202] = "Druida das Sombras",
	[210203] = "Clériga da Guerra",
	[210204] = "Ilusionista de Baravar",
	[210206] = "Manto-Cinzento",
	[210207] = "Herdeira Escudo-Prateado",
	[210208] = "Bardo de Nova Olamn",
	[210213] = "Profeta de Cyric",
	[210214] = "Machado de Aluguel",
	[210215] = "Lâmina sem Senhor",
	[210216] = "Mago Vermelho de Thay",
	[210217] = "Serva de Shar",
	[210233] = "Filha da Fortaleza da Vela",
	[230819] = "Lâmina de Ur-Gothoz",
	[231433] = "Fugitiva de Thay",
	[231950] = "Anfitrião dos Fossos",
	[269597] = "Capitã do Punho Flamejante",
	[269601] = "Três Olhos",
	[269604] = "Xamã sem Tribo",
	[269610] = "Escaldo do Norte",
	[%uv_bio_1%] = "Cantor da Donzela Sombria",
	[%uv_bio_2%] = "Guia dos Espíritos",
	[%uv_bio_3%] = "Filha da Rocha",
	[%uv_bio_4%] = "Vigilante de Helm",
	[%uv_bio_5%] = "Voz sem Som",
	[%uv_bio_6%] = "Fúria Vermelha",
}
-- como comeca a biografia de cada um dos seis: nos saves de antes do 2690 o texto e do save (numero de 0xF00000 para cima), igual ou editado. O primeiro nome tambem tem de bater:
-- um defeito antigo do jogo (P384) deixou o Rafael com a biografia da Bodil em sete saves dele
uvComecos = {
	{"Desde os primeiros instantes de vida, Rafael Parise", "Cantor da Donzela Sombria", "Rafael"},
	{"Rafael Parise chegou ao mundo cantando. Drow", "Cantor da Donzela Sombria", "Rafael"},
	{"Elowen Aster é uma elfa selvagem", "Guia dos Espíritos", "Elowen"},
	{"Elowen Aster é uma elfa selvagem da", "Guia dos Espíritos", "Elowen"},
	{"Nascida em uma cidadela oculta por", "Filha da Rocha", "Valkyrja"},
	{"Valkyrja Seamfinder é uma svirfneblin, gnoma das", "Filha da Rocha", "Valkyrja"},
	{"Astrid Siefried tornou-se órfã", "Vigilante de Helm", "Astrid"},
	{"Astrid Ironthew ficou órfã no dia em", "Vigilante de Helm", "Astrid"},
	{"Kaira Solveig nasceu dotada", "Voz sem Som", "Kaira"},
	{"Kaira Underbough nasceu com o dom raro", "Voz sem Som", "Kaira"},
	{"Bodil Gunnhildr nasceu nos gelados", "Fúria Vermelha", "Bod"},
	{"Bodil Hornraven nasceu nos picos gelados da", "Fúria Vermelha", "Bod"},
}
function uvTitulo(c)
	if not c then return '' end
	local n = c.biography
	if uvTitulos[n] then return uvTitulos[n] end
	if c.PC == 1 and n >= 0xF00000 and n < 0xFFFFFFFF then
		local s = string.gsub(Infinity_FetchString(n) or '', '^%s+', '')
		for _, x in ipairs(uvComecos) do
			if string.sub(s, 1, #x[1]) == x[1] and string.sub(c.name, 1, #x[3]) == x[3] then return x[2] end
		end
	end
	return c.class
end
