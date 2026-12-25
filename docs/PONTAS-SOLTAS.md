# Pontas soltas, itens sem uso e missões cortadas: triagem dos mods (22/12/2026, Claude)

Base: a versão modificada do Rafael. Componentes lidos com `weidu --list-components` dos zips em `downloads/`. NADA instalado.
"Lista" = lista de compatibilidade do EET (K4thos). A sugestão abaixo vem dos nomes e readmes; falta ler o código de cada um.

| Mod | pt-BR | Lista | Sugestão |
|---|---|---|---|
| Endless BG1 20.2 | sim (#7) | sim | os 15 dele: 0 a 7, 9 a 12, 14 a 16 (o 6 e o 15 mudaram o texto de "não está" para "está no palácio": conferir) |
| Unfinished Business v29 | NÃO | sim (v27+) | restaurar: 0, 1, 2, 3, 4, 5, 6, 7, 9, 12, 16, 17, 18, 20, 21, 25; fora: 11 (obsoleto), 19 (poderes), 22 e 23 (kits); em dúvida: 8, 10, 13, 14, 15, 24 |
| Almateria's Restoration 10.1 | sim (#9) | sim (8.2.7+) | 0, 1, 2, 3, 6, 7, 8, 11, 13; em dúvida: 4, 5, 9, 10, 12 (regra, XP ou sem nome). Procurar repetição com o UB |
| Restored Rhynn Lanthorn Beta 4 | sim (#4) | não consta; o .tp2 aceita eet | 10 (clássica, fiel ao corte); é beta |
| Graphical Overhaul 3.6 | não se aplica | não consta; o readme e o .tp2 aceitam eet | 0 e 1 (Windows/desktop; ver no .tp2 se serve ao Linux); 4 opcional |

Os da versão dele que faltam: Rupert e More Styles for Mages constam na lista; Thrown Hammers não consta (ler o .tp2).
O UB sem pt-BR teria de passar pelo `traduzir_mods.py` antes, senão entra em inglês.

## Triagem FECHADA lendo o código (22/12/2026 01h, vale sobre a tabela acima)
| Mod | Instalar | Fora, e por quê |
|---|---|---|
| Endless BG1 | 0 a 7, 9 a 12, 14 a 16 | nada mudou no 6 e no 15: em inglês sempre foi "Is in the Palace"; a tradução antiga dizia "não está" |
| Unfinished Business | 0 a 10, 12, 15, 17, 18, 20, 21, 24, 25 | 11 e 16 obsoletos (DEPRECATED); 19 poderes, 22 e 23 kits; 13 e 14 trocam retrato (gosto) |
| Almateria's | 0 a 8, 11, 13 | 9 obsoleto; 10 PROIBIDO no EET (REQUIRE_PREDICATE); 12 muda a transformação em Assassino (o autor avisa) |
| Rhynn Lanthorn | 10 | 20 é a versão expandida |
| Graphical Overhaul | 0 (4 opcional) | 1 e 2 exigem a pasta BGGO-Android; o 0 já usa os arquivos de desktop. Traz o `tileconv` de Linux x86_64 |

- UB 10 deixa a luta final um pouco mais difícil (roteiros dos demônios que a BioWare deixou prontos). Almateria's 4 e 5 são opções de Desejo e XP
  que já estavam no jogo e foram desligadas; o 8 também dá +100 PV à forma do Assassino, como diz a descrição do jogo.
- UB x Almateria's: tocam os mesmos ar0042/43/44, ar1600, ar2400, haerdali, viconia e 5 diálogos, sempre por acréscimo ou remendo em pontos diferentes.
  Nenhum componente repetido. Ordem: UB, depois Almateria's [Provável: ler os WARNING na instalação].
- Graphical Overhaul x Lighting Pack: sem conflito (o Lighting Pack só ajusta contraste, brilho e cor da tela).
- CDTweaks: acrescentar o 1075 (dispensados esperam na estalagem; `docs/PERSONAGENS-NA-ESTALAGEM.md`).
- Ordem: EET, conteúdo (Endless, UB, Almateria's, Rhynn), Graphical Overhaul, itens (Rupert, MSFM, Hammers), CDTweaks, SCS, EET_end.
- ACENTOS: UB e Rupert convertem os textos de cp1252 na instalação; tradução em UTF-8 entraria quebrada (provado num jogo de mentira). O
  `traduzir_mods.py` já grava na codificação certa e o `conferir` agora reprova acento quebrado.

## Itens sem uso, um a um (24/12/2026, `ferramentas/itens_orfaos.py`)
Medido depois do 870, contando também o que magia cria: 163 ocultos, 9 citados por roteiro sem fonte, 37 armas naturais ou de magia. Antes: 202, 33 e 14 (a ferramenta não contava efeito de magia).

| Item ou grupo | Situação | Por quê |
|---|---|---|
| Drusus, Orgulho de Durlag | à venda (870) | Beregost e Barba de Ulgoth; o Orgulho de Durlag ganhou história e +3 contra metamorfos (P62) |
| Adaga Contra Troll, Vestimenta do Metamorfo | à venda (870) | Waizahb, em Dragonspear |
| Elmo Espelhado, Drowbasla, Anel de Proteção contra o Mal, Bênção de Corvyr, Redshield, Escudo da Devoção | à venda (870) | Mercado do Aventureiro; o elmo só tinha texto provisório e ganhou descrição |
| Lança +4 Perdição do Abismo, Raio Solar da Alma, Corte da Víbora, Legado de Narbucchad +4 | à venda (870) | balcão especial do mesmo mercado |
| Espada de Ouropel, Vingança de Sartessa | à venda (870) | Saradush |
| Nove itens do Icewind Dale 2 | à venda (800) | Nym e Riki |
| Carta de Garradun | abre ao usar (800) | a cópia aberta existia e ninguém a criava |
| Outros Legados de Narbucchad | fora | são os estados do mesmo cajado, não itens novos |
| Lâmina de Jóias +2 | fora | o texto a descreve como a evolução da +1, que já se consegue |
| Capacete de Qualidade | fora | é um capacete comum |
| Medalhão Fantasma | terminado (900) | o efeito existia (+5 no surto de magia), a descrição era "(provisório)"; ganhou texto, preço e venda no Waizahb |
| Anel das Tempestades | terminado (900) | só tinha nome e desenho; ganhou história, +30% contra eletricidade e +15% contra frio; Mercado do Aventureiro |
| Anel Rubi de Sashenstar, Símbolo de Bhaal, Aparelho de Amplificação Mental, Veneno da Víbora | fora | joia comum, enfeite de cena, peça de cena cortada e veneno que só faria mal a quem bebe |
| Espada de Selûne, Espada Sagrada, Porrete de Metal Estelar, Espada Certeira, ataques de animais, fichas de forma | fora | armas criadas por magia ou presas à criatura; o jogador não deve tê-las |
| `sw2hd2`, `mdk2gun`, `mdk2ring`, `poo`, `maharper`, `blun40`, `rabring` | fora | testes e piadas dos programadores |
| Capuz do Korkorran | devolvido (870) | o roteiro da Hexxat já testa se ela o veste ao sol; o lich que o fez passa a carregá-lo |
| Escamas de Dragão Azul, Cabeça de Mangual (Elétrica) | sem defeito | caem do Abazigal em forma de dragão, criado pela magia JWSP02 |
| Corpo de Nathan | sem defeito | é uma das respostas possíveis ao Malkalen (UB); os outros corpos servem |
| Poção de Transformação em Esquilo | fora | nenhuma área tem a toca que pergunta por ela: sobra de código, sem missão para consertar |
| Chave de Crânio (Dragonspear) | sem defeito | só muda a dica do tutorial da BD0120; nenhuma porta do jogo pede essa chave |
| Justiça Sombria, Invulnerável (`bdtroll2`) | sem defeito | o roteiro cita a CRIATURA de mesmo nome, não o item |
| Punho +3, Machadinha de 40ptable, fichas de forma do SCS | sem defeito | arma que o roteiro tenta equipar ou item que a mesa aceita entre outros; nada depende deles |
| Seis livros de Dragonspear (Plano de Fuga, três dos Nove Infernos, diário de Kelef Rhon, Fonte de Nepenthe), Apito de Ankheg | à venda (870) | texto completo e ninguém os entregava; Waizahb |
| Vara do Labirinto, Águas Turbulentas | à venda (870) | balcão especial do Mercado do Aventureiro |
| Magias `cdid...`, `spcl23...`, ataques, "Invocar Vaca", "Laser", "Nota de Carston" e parecidos | fora | ícone de magia, arma criada por poder, teste ou papel sem texto |
| Lentes, chaves e notas do BG2 cortadas (`c6lens`, `key01`, `senkey03`, `sarkey01`, `misc7*`) | fora | pertencem a cenas que não existem no jogo; entregar o objeto sem a cena criaria uma ponta solta nova |

