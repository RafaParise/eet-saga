# Que corpo cada raça usa (P119, P134, P143, P144; 24/12/2026, noite)
Medido por `ferramentas/corpos_racas.py JOGO` (compara o CONTEÚDO dos arquivos, não o nome; saída 1 enquanto houver raça dividindo corpo). Tabela da CÓPIA `_prova-iwd2ui`; a final ainda não tem os corpos novos.
Fotos: `~/Jogos/_fotos-provas/corpos` (gnomo a ogro) e `corpos2` (lobisomens, hobgoblin a ogro mago), folha.png e inventario.png.

| Modelo | Classe | Sexo | humano | elfo | anão | halfling | gnomo | meio-orc | orc | goblin | ogro | hobgoblin | kobold | gnoll | bugbear | meio-ogro | ogro mago |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| novo | Clérigo | H | CHMB | CEMB | CDMB | CIMB | ZGMB | ZHMB | ZOMB | ZBMB | ZRMB | ZSMB | ZKMB | ZNMB | ZUMB | ZEMB | ZMMB |
| novo | Clérigo | M | CHFB | CEFB | CDFB | CIFB | ZGFB | ZHFB | ZOFB | ZBFB | ZRFB | ZSFB | ZKFB | ZNFB | ZUFB | ZEFB | ZMFB |
| novo | Guerreiro | H | CHMB | CEMB | CDMB | CIMB | ZGMB | ZHMB | ZOMB | ZBMB | ZRMB | ZSMB | ZKMB | ZNMB | ZUMB | ZEMB | ZMMB |
| novo | Guerreiro | M | CHFB | CEFB | CDFB | CIFB | ZGFB | ZHFB | ZOFB | ZBFB | ZRFB | ZSFB | ZKFB | ZNFB | ZUFB | ZEFB | ZMFB |
| novo | Mago | H | CHMW | CEMW | CDMW | CIMB | ZGMW | ZHMW | - | - | - | - | - | - | - | - | ZMMW |
| novo | Mago | M | CHFW | CEFW | CDFW | CIFB | ZGFW | ZHFW | - | - | - | - | - | - | - | - | ZMFW |
| novo | Ladrão | H | CHMT | CEMT | CDMT | CIMT | ZGMT | ZHMT | ZOMT | ZBMT | - | ZSMT | ZKMT | ZNMT | ZUMT | - | ZMMT |
| novo | Ladrão | M | CHFT | CEFT | CDFT | CIFT | ZGFT | ZHFT | ZOFT | ZBFT | - | ZSFT | ZKFT | ZNFT | ZUFT | - | ZMFT |
| novo | Monge | H | CHMM | CEMB | CDMB | CIMB | ZGMB | ZHMB | - | - | - | - | - | - | - | - | - |
| novo | Monge | M | CHFM | CEFB | CDFB | CIFB | ZGFB | ZHFB | - | - | - | - | - | - | - | - | - |
| BG1 | Clérigo | H | CHMC | CEMC | CDMC | CIMC | CGMC | COMC | - | - | - | - | - | - | - | - | - |
| BG1 | Clérigo | M | CHFC | CEFC | CDFC | CIFC | CGFC | COFC | - | - | - | - | - | - | - | - | - |
| BG1 | Guerreiro | H | CHMF | CEMF | CDMF | CIMF | CGMF | COMF | - | - | - | - | - | - | - | - | - |
| BG1 | Guerreiro | M | CHFF | CEFF | CDFF | CIFF | CGFF | COFF | - | - | - | - | - | - | - | - | - |
| BG1 | Mago | H | CHMS | CEMS | CDMS | - | CGMS | COMS | - | - | - | - | - | - | - | - | - |
| BG1 | Mago | M | CHFS | CEFS | CDFS | - | CGFS | COFS | - | - | - | - | - | - | - | - | - |
| BG1 | Ladrão | H | CHMR | CEMR | CDMR | CIMR | CGMR | COMR | - | - | - | - | - | - | - | - | - |
| BG1 | Ladrão | M | CHFR | CEFR | CDFR | CIFR | CGFR | COFR | - | - | - | - | - | - | - | - | - |

## Situação
- Modelos novos: 0 par repetido entre as 15 raças, nos dois sexos, em corpo e em figura do inventário.
- Traço na tabela = classe que o Complete Book of Humanoids não dá à raça (docs/RACAS-JOGAVEIS.md). O mago halfling usa o corpo comum, como no original.
- Clássicos do BG1: gnomo = anão e meio-orc = humano, 34 casos cada. É assim no arquivo do próprio BG1 e do NostalgiaPack; ficam como opção retrô e o programa sai 1 por causa deles.
- Meio-elfo usa corpo de elfo ou de humano, à escolha na janela de aparência.
- De onde vem o rosto da figura do inventário: ogro e goblin do jogo; kobold, gnoll e bugbear usam o focinho do lobo do jogo (o único de frente), com chifre, juba ou pelo.
- Lobisomem fêmea: corpo próprio no mapa (0x7E10 e 0x7E20). A FIGURA do inventário continua a do macho: em toda a faixa 0x7E o motor usa MGWEINV e ignora `resref_paperdoll`; 0x7F70 não desenha nada, 0xE4F0 e 0xEF40 desenham outro monstro. Só pela interface (não feito).

## Histórico: como dar corpo próprio (medido antes do gerador)
- O INI do modelo diz o corpo (`resref`) e o conjunto de armas (`height_code`, WQS nos baixos). Corpo em escala nova pede armas na MESMA escala, em volta do ponto do pé: cerca de 12 MB por conjunto de armas e 3 a 5 MB por corpo.
- A escala trabalha nos números da paleta (Scale2x duas vezes e vizinho mais próximo): nenhuma cor nova, as sete tintas continuam.
- Meio-orc: humano a 116% de largura e 106% de altura já se lê como outra raça.
- Gnomo: o anão a 80x90 continua parecendo anão. Melhor base: elfo a 76x70 ou humano a 74x66, com cabeça própria (maior, nariz e barba). A cabeça é desenho e entra no remaster (P116).
- PROVADO em jogo (`ferramentas/provar_letras.py`, `~/Jogos/_fotos-provas/letras2/folha.png`): humano a 74x66 com `resref` e `height_code` nossos (ZGMB, WZS), parado, com espada, escudo e elmo encaixados.
- O NÚMERO do modelo importa: 0x56F0 fez o motor desenhar um cavaleiro de placas; 0x62A0 funcionou. Número novo só depois de foto.
- NÃO PROVADO: ataque, andar, caído e morte na escala. A figura do corpo no inventário não apareceu com `ZGMB1INV`; hipótese a testar: a 4ª letra vem de `resref_armor_specific` (seria `ZGMF1INV`).
