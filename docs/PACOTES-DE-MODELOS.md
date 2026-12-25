# Pacotes de modelos de personagens (P104; 24/12/2026, sessão pc-linux)

**Resposta: dois pacotes SIM (Sentrizeal 1.6 e Moinesse), 16 corpos novos, como OPÇÃO a mais na janela de aparência. O resto é NÃO, e o famoso 1pp já está no jogo.**
Só leitura até aqui: nada foi instalado. Folha jogo x pacote, com as cores do motor: `~/Jogos/_fotos-provas/pacotes-p104/folha.png` (olhada).
Medido com `ferramentas/pacote_de_modelos.py PACOTE JOGO` contra `_leitura-24dez`.

| Pacote | Versão e data | Licença | Serve ao nosso motor (EET, 2.7.3, Linux, sem EEex)? | Decisão |
|---|---|---|---|---|
| Sentrizeal's Alternate Avatar Pack | 1.6; o site responde e cita trabalho até 2024 [Certo] | "uso pessoal", sem cópia nem redistribuição [Certo] | declara BG:EE, BG2:EE, BGT e IWD:EE, não cita EET [Certo]; 23 arquivos por corpo, com os nomes do nosso jogo [Certo, medido] | **SIM, como opção** |
| Moinesse, na versão que o Infinity Animations refez | arquivos de 05/06/2021 [Certo] | CC BY-NC 3.0 no manual do Infinity Animations [Certo] | corpos com as 7 cores e os 4 níveis de armadura [Certo, medido]; falta foto no motor | **SIM, como opção** |
| 1pp (Erephine) | 4.2.1, 15/12/2024 | redistribuir só com licença da autora | os 21 corpos e as 79 figuras são IGUAIS byte a byte aos de fábrica; anãs e ladrões também [Certo, medido] | **NÃO: já temos** |
| Infinity Animations, o pacote inteiro | 5.1.2 (12/07/2024) é a publicada; a 6, das EE, é rascunho e o autor pede para não instalar [Certo] | CC BY-NC 3.0 | a publicada é do motor antigo; na EE só a inacabada | **NÃO** (só os 8 corpos do Moinesse) |
| Derat's Animation Pack | v2, 21/12/2026 | nenhuma escrita; os desenhos são de Diablo II e Arcanum | declara EET e Linux [Certo] | **NÃO**: são monstros de outros jogos que nenhuma criatura nossa usa; 444 MB e 3 dias de vida |
| Morpheus562's Tweaks, "HD Sprites" | 4.5, 04/12/2026 | não conferida | exige EEex, Windows de 64 bits e ReShade [Certo] | **NÃO** no Linux |
| BG2 HD Visual Project | beta r15, 21/12/2026 | grátis, não comercial | Windows, BG2:EE da Steam, 19,3 GB [Certo] | **NÃO** no Linux |
| Nostalgia Pack, corpos do BG1 | 1.1, 05/04/2024 | não conferida | já entra: 30 a 80 instalados; os corpos do 20 já são opção pelo `univo_aparencia` | já temos |
| IE AutoSpriter | beta, 10/11/2026 | não conferida | não é pacote: é ferramenta do Blender para fazer modelo novo | guardar para desenho próprio |

## O que os dois SIM trazem
| Origem | Corpo | Nível que muda | Nome no pacote |
|---|---|---|---|
| Sentrizeal | elfa e elfo patrulheiros, de capa e capuz | couro (2) | CEFB2, CEMB2 |
| Sentrizeal | gladiadora e gladiador humanos | couro (2) | CHFB2, CHMB2 |
| Sentrizeal | mercenária e mercenário humanos | malha (3) | CHFB3, CHMB3 |
| Sentrizeal | arquimaga e arquimago elfos | manto (4) | CEFW4, CEMW4 |
| Moinesse | elfa maga, maga humana e guerreira de cabelo longo | os 4 | 0A0E, 0A0S, 0A0R |
| Moinesse | clériga ou druida de saia aberta, ladra de capuz | os 4 | 0A0Q, 0A0T |
| Moinesse | bárbaro, ninja, vampiro | os 4 | 0A0A, 0A0B, 0A0C |

## Defeitos medidos e o que fazer
1. **O instalador do Sentrizeal TROCA os corpos originais, sem perguntar qual fica.** Não rodar o `.tp2`: usar só os arquivos, com nome nosso, para o antigo continuar.
2. **4 arquivos do Sentrizeal citam quadro que não existe** (CEFW4G1, CEFW4G15, CEMW4G14, CEMB2G14), em movimentos que o G15 também traz ou acima do 98. Cópias consertadas em `consertados/`; usar essas.
3. Cada corpo do Sentrizeal cobre UM nível de armadura: os outros três vêm do corpo original.
4. O Moinesse junta todo o andar no G1 (sem G11 a G19): no INI, `split_bams=0` [Provável], ou dividir. As figuras do inventário vêm junto; a da `0A0Q3INV` tem fundo pintado, conferir.
5. O andar 45 a 53 do Sentrizeal só existe no G15; no original ele se repete no G14 e no G16. [Provável] o motor usa o G15: a foto diz.
6. Mão e arma (P117), com a régua do univo-windows: **nenhum corpo piorou**. Só aparecem os defeitos que o original já tem (CEFB2 e CEFW no G19; CHMM1 com arma de duas mãos).
   Exceção: 4 vagas foram medidas em nível trocado, porque CHMB1 e CHFB2 são a referência da régua.
7. `CHMW4A6` (o mago que some no golpe): o pacote também completa as 3 direções. O conserto do univo-windows, com o arquivo do BG:EE, é o original: preferir o dele.
8. O arco e a lança que o Sentrizeal apara (WQMBWG1, WQMSPG1) mudam a arma de TODOS os elfos: deixar de fora.

## Não achado
**Corpo próprio para o mago halfling: nenhum pacote traz.** O Infinity Animations só tem halfling clérigo, guerreiro e ladrão. Só com desenho nosso.

## Como o PC prova no jogo (falta tudo isto)
Um corpo de cada pacote na cópia, com número de modelo livre; foto parado, andando nas 9 direções, golpe, tiro, magia, queda e inventário nos 4 níveis; depois os outros 14.
Arquivos: `~/.cache/entregas-pc-linux/pacotes-p104` (`Sentrizeal_AA_Pack`, `moinesse`, `consertados`). **Não pôr os BAMs no git** (licenças acima).

Fontes, lidas em 24/12/2026: sentrizeal.com (`pst_1.htm` a `pst_13.htm`, `terms_page.html`); github.com/GwendolyneFreddy/Infinity-Animations; github.com/Spellhold-Studios/1pp, /Infinity-Animations e /Nostalgia-Pack;
github.com/Deratiseur/Animation; forums.beamdog.com/discussion/90815 e comment/1227110; bg2hd.gaurox.dev; github.com/Incrementis/IE-AutoSpriter-; gibberlings3.net/mods/other/moinesse.
