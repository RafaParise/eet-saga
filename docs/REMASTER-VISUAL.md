# "Remaster" visual do EET sem mudar história, regras, itens nem magias (pesquisa de 22/12/2026, Claude)

Pedido do Rafael (22/12 ~00h40): atualizações e outros mods que não mudem história, regras, itens e magias; interface, HUD, bonecos do
inventário e modelos como na primeira versão; gráficos melhorados e mais otimizado. Só pesquisa: NADA foi instalado nem baixado para o jogo.

## Limite do motor
O jogo é 2D pré-renderizado. CORREÇÃO (22/12): o mais perto de um remaster é o Baldur's Gate Graphical Overhaul v3.6 (21/03/2026), 636 mapas, declara EET; ver o ESTADO. Gráfico maior pesa MAIS, não menos.
O PC tem vídeo integrado (Radeon Vega, Cezanne).

## Versões (GitHub, 22/12/2026): o que temos é a última publicada
EET v15.0, WeiDU 251, DLC Merger 2.1, EE Fixpack Beta 2, BG1UB 17.1, Classic Movies 2.4.1, CDTweaks 18, SCS 35.21, IWDification 11,
Hidden Gameplay Options 5.3, Lighting Pack 3.2, LeUI 4.9.1, Classic BG UI 1.61, Nostalgia Pack 1.1. (PPE e Subrace não reconferidos.)

## Candidatos que cabem no pedido
| Mod | Componentes | Situação no EET |
|---|---|---|
| Nostalgia Pack 1.1 (já em `downloads/`) | 30 bonecos do BG1; 20 modelos (sprites) do BG1, sem mexer em saves; 50 ícones e cores dos itens; 40 retratos do BG1; 60 e 80 guardas; 70 efeito da Porta Dimensional | o `.tp2` aceita EET. NÃO usar o 90: mexe em lojas e itens |
| Infinity Sounds 2.2 (09/07/2025) | sons do BG1: vozes e sons de magia, armas, armadura, botões, ambiente | declara EET; antes dos 105 sons do Rafael, que vão por último |
| AI Denoised Areas v220506 (BG1 619 MB, BG2 438 MB no repositório) | mapas limpos por IA, MESMA resolução | precisa de adaptação nossa (abaixo) |
| Lighting Pack 3.2 | 2, 102 | já está na lista |

Limites do 20: sem a arma da mão esquerda visível; dupla classe troca o modelo; personagem novo exige o EE Keeper [Certo: readme].
Conflitos: o 50 do Nostalgia x CDTweaks 110 e 171 (ícones novos) e 190 (cores de escudo e elmo) [Provável]; o 20 x CDTweaks 60 [Conferir].

## Interface
- Classic BG UI 1.61 (pedra verde, 1998): no fórum, quebrou na 2.7; há correção do Bubb e um fork (RansomR) para BG:EE 2.7.3.0. No EET um
  usuário só alcançou Black Pits e Siege, não o BG1. Nenhum relato de EET funcionando: só em teste, numa cópia.
- LeUI-BG1EE 4.9.1: visual do primeiro BG:EE, declara EET, mas a 2.7 renomeou a função `t()` para `getUiString()`; o conserto está proposto
  na issue "2.7.3 compatibility" (22/08/2026), sem versão publicada. É pequeno e dá para aplicar na nossa cópia [Provável].

## Mapas: o que foi medido
- Upscale 4x (BGEE Graphics Enhanced 0.2.0, 1,8 GB): NÃO serve hoje. Exige DLL de Windows + EEex (no Linux só por Proton) e o Enhancer só
  aceita o executável do BG:EE; o EET usa o do BG2:EE. Pedido de suporte aberto na issue 24 (01/10/2026). Vigiar.
- AI Denoised: o do BG1 usa nomes `AR####`, e o EET guarda o BG1 como `BG####`: instalado cru, embaralha mapas do BG2 (há relato no
  fórum). Teria de ser renomeado, com as páginas PVRZ. Portas, água e fogo têm defeito conhecido.
- Blocos por mapa, mod x jogo 2.7.3: BG1 187 iguais, 140 diferentes, 2 em outro formato; BG2 176 iguais, 176 diferentes, 1 no override.
  Igual não prova a ordem dos blocos. Proposta: script que instala SÓ os iguais, renomeia os do BG1, tem desfazer, e provar 3 mapas antes.

## A lista atual já muda regras (decisão do Rafael)
- CDTweaks, regras: 2090, 2140, 2211, 2357, 2360, 2371, 2380, 2391, 2401, 2410, 2581, 2620, 3010, 3030; descanso: 3190, 3191, 3197.
- CDTweaks, NPCs (atributos, alinhamento, reações): 3121, 4000, 4020, 4031, 4041, 4050, 4061, 4071, 4170.
- Subrace 200 (sub-raças). SCS 4115 e 7000 a 7900 (encontros mais difíceis); SCS 6000 a 6320 mudam a IA.
Eram do BG:EE dele e foram aprovados em 19/12. "Sem mudar regras" ao pé da letra tira todos.

## Ordem proposta, depois da prova em pt-BR aprovada
Cópia da pasta pronta; Nostalgia 30, 40, 60, 70, 80 e, se ele aceitar os limites, 20 e 50; Infinity Sounds; interface; mapas; os 105 sons.
A interface pede entrar ANTES de mods que mexem no UI.MENU: se for LeUI, o certo é refazer a instalação com ela no lugar [Provável].

Fontes: github.com/Spellhold-Studios/{Nostalgia-Pack,Infinity-Sounds}, WillScarlettOhara/{BGEE,BG2EE}_AI_Denoised_Areas,
TheForgotten69/{BGEE-Graphics-Enhanced,InfinityEngine-Enhancer}, r-e-d/LeUI, Bubb13/EEex; forums.beamdog.com/discussion/83508, 83893, 89746.

## Medido e fotografado em 24/12/2026 (P20)
Mesmos lugares na versão de 23/12 (sem Nostalgia Pack nem Lighting Pack) e na final. Quadros: `ferramentas/medir_quadros.py` (limite do jogo: 30).
| Lugar | Antes | Depois |
|---|---|---|
| Portão de Baldur, Athkatla (Calçadão), Trademeet, Mão Decepada (IWD1), de dia | 30,2 a 30,3 | 30,2 |
| Nashkel, Fortaleza da Vela e Trademeet, à noite | 30,2 | 30,2 |

- À noite, Nashkel usa hoje um mapa noturno próprio (o original não tem): contraste maior e água escura. O rio parece seco, mas a água noturna é a oficial (`YSRIV`),
  só que quase preta; os 488 blocos de água estão no lugar.
- Todo mapa em uso tem o arquivo de imagem dele (varredura de todos os WED).
- Fotos lado a lado, fora do git: `~/Jogos/_fotos-provas/remaster/`.
- "Mais leve" não se mede em quadros: as duas versões já batem no limite do jogo.
