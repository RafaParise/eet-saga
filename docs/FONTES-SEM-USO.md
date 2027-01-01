# As 12 fontes do Duet que ninguém citava (triagem de 01/01/2027)

Das 67 `entrada-duet/FONTES-*.md`, 12 não apareciam em documento nenhum da EET nem do univo-core. Lidas: as duas primeiras por inteiro nas tabelas; das outras dez, só as seções de achados, divergências e faltas. Nada foi instalado.

| Fonte | Pedido | O que muda | Próximo passo |
|---|---|---|---|
| EFEITOS-DO-MOTOR | P391, P168 | Lista valores de efeito que fecham o jogo. Virou `ferramentas/efeitos_que_fecham.py`: leva 21 em 0 (317.732 efeitos; 41 mil dos tipos perigosos). A fonte erra no 140: a IESDP diz que fecham os tipos 1 a 8, não só o 8 | pôr na auditoria única e rodar na versão final |
| EFEITOS-DO-MOTOR | P391, P138 | O efeito 239 (Visão de Longa Distância) é dado como sem função no motor 2.5. Usam: `sppr415`, `spwi424`, `uvba05fd`, `uvclari`. SUSPEITA: a página não fala do nosso motor, 2.7 | uma partida: lançar e ver se o mapa abre |
| COMBINACOES-MODS 3 | P176 | EET 14 com EE Fixpack: o Raio Gélido do Guardião Insone (BD0130, começo do SoD) fechava o jogo; "consertou" ao pôr o Fixpack nos dois jogos e subir para a 14.1, dito só por quem relatou | uma partida: `BDUNSLGU` acertando alguém da equipe |
| COMBINACOES-MODS 4 | P82, P176 | A emboscada do Gorion ia para a AR2700, visto também no Linux. Na leva 21, por leitura, nenhum roteiro `cut*`, `bg*`, `ar26*` e `ar27*` junta a AR2700 com Gorion ou com áreas do BG1 | nada; a rodada 34 pede a causa |
| COMBINACOES-MODS 2, 7, 20 | P176 | Música do menu do BG1 errada com o Fixpack; missão da Korlasz dada como terminada; experiência alta demais no prólogo do IWD2 | conferir por leitura e anotar no `BUGS-CONHECIDOS.md` |
| PUNHO-DO-MONGE | P324, P139 | Dano do punho por nível em cada jogo e edição; o IWD2 conta os ataques por rodada de outro jeito | usar como fonte na ficha do monge |
| BARDOS, BARDOS-2 | P322, P139 | Blade e Skald perdem, no livro, o uso de itens mágicos escritos do 10º nível. True Bard é o único kit sem perda | conferir se os nossos dois kits seguem isso |
| PATRULHEIROS, PATRULHEIROS-2 | P334, P322 | O livro do patrulheiro não tem arqueiro: o `FERALAN` do livro é outra coisa. O Archer élfico é kit de guerreiro | citar a fonte certa na ficha do Arqueiro |
| XAMA-2, XAMA-FEITICEIRO | P322 | Três livros, três preços para o xamã. A 2ª edição lida não tem conjurador espontâneo | escolher um livro e escrever qual |
| MAGIA-SELVAGEM | P322, P148 | As duas tabelas do Tome of Magic; a de variação de nível para no 9 | comparar com a tabela de surtos do jogo |
| CRIATURAS-DA-EQUIPE | P374, P318 | Ajuste, armadura, movimento e vida de 11 raças. Cuidado: limites com `*` vêm da Dragon 205, não do livro | fonte das raças novas |
| GHOSTWISE | P84, P191 | Fala telepática: 20 pés na 3ª, 30 na 5ª, com língua em comum, uma pessoa por vez | só texto da raça |
