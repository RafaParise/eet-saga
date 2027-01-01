# Livro de regras da saga (P276)

Gerado por `python3 ferramentas/regras_mesa.py --md`; não editar à mão. Dados: `docs/regras-mesa.json`.

Base: AD&D 2ª edição, Player's Handbook, escolha do Rafael (26/12/2026). O que nela não existe segue o livro mais novo que o traga (P200). Classes, kits e habilidades (decisão do Rafael, 28/12/2026): onde a 2ª edição deixa uma escolha dominada por outra, vale também o que a edição mais nova dá, convertido para os números da 2ª, com livro e página. O enredo original não muda.
As tabelas do livro, casa por casa, estão em `docs/REGRAS-TABELAS.md`. O endereço de cada página é o da transcrição pública; o número da página impressa está por conferir.

115 páginas de regra no índice do livro, 150 regras: 22 igual ao livro, 29 comparada casa por casa, 10 o motor não permite, 21 fica como no jogo original, 33 não se aplica ao jogo, 34 coberta por outro pedido, 1 fica para a versão 2 (P409).

## 1. Atributos

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [seis atributos](https://adnd2e.fandom.com/wiki/Player_Character_Ability_Scores_%28PHB%29) | Força, Destreza, Constituição, Inteligência, Sabedoria e Carisma | os mesmos seis | igual ao livro | ficha do personagem; colunas de ABCLASRQ |
| [sorteio dos atributos](https://adnd2e.fandom.com/wiki/Rolling_Ability_Scores_%28PHB%29) | 3d6 por atributo; outros métodos opcionais, como 4d6 ficando com os 3 melhores | 3d6 por atributo, mais o ajuste da raça, dentro do mínimo e do máximo da classe; depois se redistribui | igual ao livro | lido no executável (28/12/2026): CScreenCreateChar::ResetAbility |
| [o que cada atributo faz](https://adnd2e.fandom.com/wiki/The_Ability_Scores_%28PHB%29) | um capítulo por atributo | ver as linhas de cada um | comparada casa por casa | regras_livro.py |
| [acerto, dano, carga e arrombar](https://adnd2e.fandom.com/wiki/Strength_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [acerto à distância e classe de armadura](https://adnd2e.fandom.com/wiki/Dexterity_%28PHB%29) | tabela da página | igual com o componente 1730 | comparada casa por casa | regras_livro.py |
| [reação somada à surpresa e à iniciativa](https://adnd2e.fandom.com/wiki/Dexterity_%28PHB%29) | tabela 2 | o jogo não rola surpresa | o motor não permite | coluna REACTION existe em DEXMOD; efeito a olhar com a surpresa |
| [pontos de vida por nível](https://adnd2e.fandom.com/wiki/Constitution_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [choque sistêmico e sobrevivência à ressurreição](https://adnd2e.fandom.com/wiki/Constitution_%28PHB%29) | rolagem em porcentagem; falhou, morreu de vez | ressuscitar não falha | fica como no jogo original | o jogo não traz tabela para isso; morte definitiva mudaria a história de quem é recrutável (P87) |
| [salvamento contra veneno pela Constituição, 19 ou mais](https://adnd2e.fandom.com/wiki/Constitution_%28PHB%29) | +1 a +4 | não há salvamento contra veneno separado (é o de morte), e veneno não tem escola; o único caminho seria editar cada veneno do jogo, e decidimos não fazer | fica como no jogo original | lido nos arquivos, 28/12: só 19 ou mais muda no livro; fica como no original |
| [regeneração com 20 ou mais](https://adnd2e.fandom.com/wiki/Constitution_%28PHB%29) | 1 ponto a cada 6 turnos, até 1 por turno com 25 | com o componente 1890, igual; o jogo original curava seis vezes mais rápido (15 pontos em vez de 2, com 25) | igual ao livro | medir_regras_vida.py, em partida: 152 s com 25, 20 e 18: 2, 0 e 0 pontos |
| [círculo máximo, chance de aprender e magias por círculo](https://adnd2e.fandom.com/wiki/Intelligence_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [imunidade a ilusões, 19 ou mais](https://adnd2e.fandom.com/wiki/Intelligence_%28PHB%29) | imune às ilusões do 1º ao 7º círculo | não existe: a Cegueira (ilusão do 1º círculo) pegou em quem tem 19 | fica como no jogo original | medido em partida, 28/12: SPWI106 com salvamento impossível num guerreiro de Inteligência 19; fica como no original |
| [magias a mais do sacerdote](https://adnd2e.fandom.com/wiki/Wisdom_%28PHB%29) | tabela da página | igual com o componente 1730 | comparada casa por casa | regras_livro.py |
| [salvamento contra magia mental pela Sabedoria](https://adnd2e.fandom.com/wiki/Wisdom_%28PHB%29) | -6 a +4 | sem coluna na tabela do jogo | fica para a versão 2 (P409) | o jogo não tem coluna para isso; falta ver se cabe como efeito permanente só contra magia mental |
| [chance de falha do sacerdote com Sabedoria de 9 a 12](https://adnd2e.fandom.com/wiki/Wisdom_%28PHB%29) | 20% a 5% | não há: a chance de falha de magia só vem de efeito (armadura, maldição, item) | fica como no jogo original | lido no executável (28/12/2026): CGameSprite::Spell |
| [reação](https://adnd2e.fandom.com/wiki/Charisma_%28PHB%29) | tabela da página | diferente, mantida por causa da história (P87) | comparada casa por casa | regras_livro.py |
| [número de seguidores e lealdade](https://adnd2e.fandom.com/wiki/Charisma_%28PHB%29) | regra de mesa | a equipe do jogo é de seis e quem sai ou fica é a história de cada um | não se aplica ao jogo | não há o que medir |
| [como interpretar os números](https://adnd2e.fandom.com/wiki/What_the_Numbers_Mean_%28PHB%29) | regra de mesa | conselho, não regra | não se aplica ao jogo | não há o que medir |

## 2. Raças

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [mínimos, máximos e ajustes por raça](https://adnd2e.fandom.com/wiki/Player_Character_Races_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [limite de nível e classe por raça](https://adnd2e.fandom.com/wiki/Player_Character_Races_%28PHB%29) | não humano para num nível máximo | sem limite | fica como no jogo original | o cdtweaks 2360, da lista do Rafael, abre as classes; o limite de nível não existe no jogo original |
| [características da raça](https://adnd2e.fandom.com/wiki/Dwarf_%28PHB%29) | descrição da raça | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P191: docs/RACAS-E-SUBRACAS.md e auditar_subracas.py |
| [características da raça](https://adnd2e.fandom.com/wiki/Elf_%28PHB%29) | descrição da raça | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P191: docs/RACAS-E-SUBRACAS.md e auditar_subracas.py |
| [características da raça](https://adnd2e.fandom.com/wiki/Gnome_%28PHB%29) | descrição da raça | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P191: docs/RACAS-E-SUBRACAS.md e auditar_subracas.py |
| [características da raça](https://adnd2e.fandom.com/wiki/Half-Elf_%28PHB%29) | descrição da raça | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P191: docs/RACAS-E-SUBRACAS.md e auditar_subracas.py |
| [características da raça](https://adnd2e.fandom.com/wiki/Halfling_%28PHB%29) | descrição da raça | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P191: docs/RACAS-E-SUBRACAS.md e auditar_subracas.py |
| [características da raça](https://adnd2e.fandom.com/wiki/Human_%28PHB%29) | descrição da raça | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P191: docs/RACAS-E-SUBRACAS.md e auditar_subracas.py |
| [altura, peso e idade](https://adnd2e.fandom.com/wiki/Other_Characteristics_%28PHB%29) | regra de mesa | idade só pesaria em anos de campanha; a saga dura meses | não se aplica ao jogo | não há o que medir |
| [tabelas 7, 8, 9 e 13](https://adnd2e.fandom.com/wiki/Character_Race_Tables_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |

## 3. Classes
Decisão do Rafael confirmada em 28/12/2026 (P322 a P325): todas as classes e kits refeitos, com BG3 também como fonte; o número original pode mudar quando a regra de livro escolhida der outro. Fontes lidas até agora: `KITS-PESQUISA.md`.

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [atributo mínimo por classe](https://adnd2e.fandom.com/wiki/Player_Character_Classes_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Warrior_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Fighter_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Paladin_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Ranger_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [experiência, vida, magias por dia e perícias](https://adnd2e.fandom.com/wiki/Warrior_Tables_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Wizard_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Mage_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Specialist_Wizard_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [oito escolas, com a oposta de cada uma](https://adnd2e.fandom.com/wiki/The_Schools_of_Magic_%28PHB%29) | o especialista não aprende a escola oposta | oito escolas; cada especialista perde uma só, sempre uma das que o livro lista | fica como no jogo original | marcas de exclusão das 206 magias de mago (26/12), iguais no original; pôr as duas ou três do livro tiraria magias de personagens da história (P96) |
| [experiência, vida, magias por dia e perícias](https://adnd2e.fandom.com/wiki/Wizard_Tables_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Priest_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Cleric_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Druid_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [sacerdote de um deus com poderes próprios](https://adnd2e.fandom.com/wiki/Priests_of_Specific_Mythoi_%28PHB%29) | poderes, armas e esferas por divindade | kits de sacerdote e ordens do Icewind Dale 2 | coberta por outro pedido | P199 e P86: docs/MANUAL-DOS-KITS.md |
| [experiência, vida, magias por dia e perícias](https://adnd2e.fandom.com/wiki/Priest_Tables_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Rogue_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Thief_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [características da classe](https://adnd2e.fandom.com/wiki/Bard_%28PHB%29) | descrição da classe | cada característica com fonte, no jogo e em documento | coberta por outro pedido | P199: docs/CLASSES-LIVROS.md e livros_classes.py |
| [perícias de ladrão](https://adnd2e.fandom.com/wiki/Thief_Skill_Explanations_%28PHB%29) | teste em porcentagem contra 1d100 | arrombar e desarmar: perícia mais um dado contra a dificuldade | o motor não permite | baldursgateee.th.gl, regra Opening Locks; o motor não rola 1d100 aqui |
| [multiplicador do ataque pelas costas](https://adnd2e.fandom.com/wiki/Thief_Skill_Explanations_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [ladrão lê pergaminho de mago a partir do 10º nível](https://adnd2e.fandom.com/wiki/Thief_Skill_Explanations_%28PHB%29) | 25% de falha | 202 de 203 pergaminhos de mago proíbem ladrão; ele só lê com o poder Usar Qualquer Item | fica como no jogo original | trava lida no item, 28/12; pelo roteiro, que passa por cima da trava, não apareceu falha em 23 usos dos ladrões de 10 e 24 |
| [experiência, vida, magias por dia e perícias](https://adnd2e.fandom.com/wiki/Rogue_Tables_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [multiclasse divide a experiência e tira a média da vida](https://adnd2e.fandom.com/wiki/Multi-Class_and_Dual-Class_Characters_%28PHB%29) | experiência em partes iguais, vida dividida pelo número de classes | igual: com 40000 o guerreiro/mago foi a 5/5 (20000 em cada; sem dividir seriam 6/6) e ganhou 28 de vida, a média das duas classes (a soma seria 56) | igual ao livro | partida na _prova-cand-u, 28/12: medir_regras_classe.py (univo-core) |
| [troca de classe do humano](https://adnd2e.fandom.com/wiki/Multi-Class_and_Dual-Class_Characters_%28PHB%29) | 15 ou mais no atributo da classe velha e 17 ou mais no da nova; poderes velhos dormem até o nível passar | provado em jogo para todas as duplas | coberta por outro pedido | os 15 e 17 no regras_livro.py; o resto no provar_duplas_todas.py (P199) |

## 4. Tendência

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [nove tendências; classe limita a tendência](https://adnd2e.fandom.com/wiki/Alignment_%28PHB%29) | paladino leal e bom, patrulheiro bom, druida neutro, bardo ao menos em parte neutro | ALIGNMNT | coberta por outro pedido | docs/ALINHAMENTO-POR-ESCOLHA.md |
| [mudar de tendência custa um nível de experiência](https://adnd2e.fandom.com/wiki/Alignment_%28PHB%29) | paga em dobro a experiência do nível seguinte | não há essa cobrança no jogo original | fica como no jogo original | a tendência só muda em cena da história |

## 5. Perícias

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [quantas perícias com arma](https://adnd2e.fandom.com/wiki/Proficiencies_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [penalidade de quem não sabe usar a arma](https://adnd2e.fandom.com/wiki/Weapon_Proficiencies_%28PHB%29) | guerreiro -2, ladrão e sacerdote -3, mago -5 | guerreiro -2, ladrão, clérigo e druida -3, mago -5 | igual ao livro | medir_regras_combate.py, em partida, uma por classe |
| [ataques do especialista](https://adnd2e.fandom.com/wiki/Weapon_Specialization_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [+1 no acerto e +2 no dano, só do guerreiro de classe única](https://adnd2e.fandom.com/wiki/Weapon_Specialization_%28PHB%29) | dois pontos na arma | WSPECIAL linha 2 dá +1 e +2 | igual ao livro | tabela WSPECIAL do jogo; quem alcança cada ponto é da WEAPPROF |
| [perícias que não são de arma](https://adnd2e.fandom.com/wiki/Nonweapon_Proficiencies_I_%28PHB%29) | cavalgar, nadar, cozinhar e outras | as que cabem entram como as perícias do Icewind Dale 2 | coberta por outro pedido | P90: docs/PERICIAS-IWD2.md |
| [perícias que não são de arma](https://adnd2e.fandom.com/wiki/Nonweapon_Proficiencies_II_%28PHB%29) | cavalgar, nadar, cozinhar e outras | as que cabem entram como as perícias do Icewind Dale 2 | coberta por outro pedido | P90: docs/PERICIAS-IWD2.md |
| [perícias que não são de arma](https://adnd2e.fandom.com/wiki/Nonweapon_Proficiencies_Tables_%28PHB%29) | cavalgar, nadar, cozinhar e outras | as que cabem entram como as perícias do Icewind Dale 2 | coberta por outro pedido | P90: docs/PERICIAS-IWD2.md |

## 6. Dinheiro e equipamento

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [câmbio de moedas](https://adnd2e.fandom.com/wiki/Money_and_Equipment_%28PHB%29) | regra de mesa | o jogo só tem ouro | não se aplica ao jogo | não há o que medir |
| [ouro inicial por classe](https://adnd2e.fandom.com/wiki/Starting_Money_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [preço de bens e serviços](https://adnd2e.fandom.com/wiki/Equipment_Lists_%28PHB%29) | regra de mesa | o jogo só vende o que se usa; preço de loja é da loja | não se aplica ao jogo | não há o que medir |
| [preço de bens e serviços](https://adnd2e.fandom.com/wiki/Clothing_%28PHB%29) | regra de mesa | o jogo só vende o que se usa; preço de loja é da loja | não se aplica ao jogo | não há o que medir |
| [preço de bens e serviços](https://adnd2e.fandom.com/wiki/Daily_Food_and_Lodging_%28PHB%29) | regra de mesa | o jogo só vende o que se usa; preço de loja é da loja | não se aplica ao jogo | não há o que medir |
| [preço de bens e serviços](https://adnd2e.fandom.com/wiki/Household_Provisioning_%28PHB%29) | regra de mesa | o jogo só vende o que se usa; preço de loja é da loja | não se aplica ao jogo | não há o que medir |
| [preço de bens e serviços](https://adnd2e.fandom.com/wiki/Transport_%28PHB%29) | regra de mesa | o jogo só vende o que se usa; preço de loja é da loja | não se aplica ao jogo | não há o que medir |
| [preço de bens e serviços](https://adnd2e.fandom.com/wiki/Animals_%28PHB%29) | regra de mesa | o jogo só vende o que se usa; preço de loja é da loja | não se aplica ao jogo | não há o que medir |
| [preço de bens e serviços](https://adnd2e.fandom.com/wiki/Services_%28PHB%29) | regra de mesa | o jogo só vende o que se usa; preço de loja é da loja | não se aplica ao jogo | não há o que medir |
| [preço de bens e serviços](https://adnd2e.fandom.com/wiki/Tack_and_Harness_%28PHB%29) | regra de mesa | o jogo só vende o que se usa; preço de loja é da loja | não se aplica ao jogo | não há o que medir |
| [preço de bens e serviços](https://adnd2e.fandom.com/wiki/Miscellaneous_Equipment_%28PHB%29) | regra de mesa | o jogo só vende o que se usa; preço de loja é da loja | não se aplica ao jogo | não há o que medir |
| [dano, velocidade e peso das armas comuns](https://adnd2e.fandom.com/wiki/Weapons_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [dano, velocidade e peso das armas comuns](https://adnd2e.fandom.com/wiki/Weapon_List_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [dano contra criatura grande](https://adnd2e.fandom.com/wiki/Weapon_List_%28PHB%29) | dado próprio contra alvo grande | com o componente 2110, a diferença entre as médias dos dois dados entra como bônus contra raça grande; a arma que no livro perde contra grandes fica como está | coberta por outro pedido | provar_contra_raca.py, em partida (28/12, saída 0); falta a partida do componente |
| [classe de armadura e peso das armaduras comuns](https://adnd2e.fandom.com/wiki/Armor_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [tempo de vestir e tirar a armadura](https://adnd2e.fandom.com/wiki/Armor_%28PHB%29) | regra de mesa | trocar de armadura em combate já é proibido pelo motor | não se aplica ao jogo | não há o que medir |
| [classe de armadura e peso das armaduras comuns](https://adnd2e.fandom.com/wiki/Armor_List_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [quanto se carrega](https://adnd2e.fandom.com/wiki/Encumbrance_%28PHB%29) | tabela da página | escala própria do jogo, casada com o peso dos itens | comparada casa por casa | regras_livro.py |
| [carregado anda mais devagar](https://adnd2e.fandom.com/wiki/Encumbrance_%28PHB%29) | um terço do deslocamento por faixa | até o limite anda normal; 1 ponto acima cai para a metade do passo; bem acima, para | fica como no jogo original | partida na _prova-cand-u, 28/12: 0,46 contra 0,91 de quem está no limite; a faixa parada não foi medida; fica como no original |
| [carga por Força](https://adnd2e.fandom.com/wiki/Encumbrance_Tables_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |

## 7. Magia

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [apresentação do capítulo](https://adnd2e.fandom.com/wiki/Magic_%28PHB%29) | regra de mesa | sem regra própria | não se aplica ao jogo | não há o que medir |
| [mago aprende copiando, com chance de falha](https://adnd2e.fandom.com/wiki/Wizard_Spells_%28PHB%29) | tabela 4 | falha tirada pelo cdtweaks 3030 | fica como no jogo original | decidido pelo Rafael: NÃO, fica como no jogo (26/12/2026, 23h55; REGRAS-A-REVER.md) |
| [sacerdote recebe todas as magias das esferas dele](https://adnd2e.fandom.com/wiki/Priest_Spells_%28PHB%29) | maiores e menores | listas de clérigo e druida | coberta por outro pedido | docs/MAGIAS-POR-CLASSE.md |
| [ferido enquanto lança, perde a magia](https://adnd2e.fandom.com/wiki/Casting_Spells_%28PHB%29) | perde a magia, sem teste | perde sempre: a CONCENTR do jogo está no modo 0, que não faz teste | igual ao livro | lido no executável (28/12/2026): CGameSprite::ConcentrationFailed |
| [silenciado não lança](https://adnd2e.fandom.com/wiki/Casting_Spells_%28PHB%29) | precisa falar e ter os braços livres | com componente verbal não lança; a marcada como sem voz sai | igual ao livro | medido em partida, 28/12: a magia com voz não saiu e a sem voz saiu; um lançamento de cada |
| [uma magia por rodada](https://adnd2e.fandom.com/wiki/Casting_Spells_%28PHB%29) | uma ação por rodada | a aura limita a uma por rodada | coberta por outro pedido | provar_aura.py |
| [componentes materiais](https://adnd2e.fandom.com/wiki/Casting_Spells_%28PHB%29) | regra de mesa | regra opcional do próprio livro; o jogo só cobra as gemas que os textos dizem | não se aplica ao jogo | não há o que medir |
| [criar magia nova](https://adnd2e.fandom.com/wiki/Magical_Research_%28PHB%29) | pesquisa com tempo e ouro | não existe | não se aplica ao jogo | não há o que medir |
| [número, duração e efeito de cada magia](https://adnd2e.fandom.com/wiki/Spell_Descriptions_%28PHB%29) | uma página por magia | as próprias de classe conferidas; as comuns em andamento | coberta por outro pedido | P205, P179 e P93: docs/FEITICOS-IGUAIS.md, docs/MAGIAS-IGUAIS.md |
| [número, duração e efeito de cada magia](https://adnd2e.fandom.com/wiki/Wizard_Spell_List_%28PHB%29) | uma página por magia | as próprias de classe conferidas; as comuns em andamento | coberta por outro pedido | P205, P179 e P93: docs/FEITICOS-IGUAIS.md, docs/MAGIAS-IGUAIS.md |
| [número, duração e efeito de cada magia](https://adnd2e.fandom.com/wiki/Priest_Spell_List_%28PHB%29) | uma página por magia | as próprias de classe conferidas; as comuns em andamento | coberta por outro pedido | P205, P179 e P93: docs/FEITICOS-IGUAIS.md, docs/MAGIAS-IGUAIS.md |

## 8. Experiência

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [experiência da equipe dividida entre os vivos](https://adnd2e.fandom.com/wiki/Experience_%28PHB%29) | valor da criatura dividido em partes iguais | criatura de 270: 45 para cada um de seis; com um morto, 54 para cada um dos cinco e 0 para o morto | igual ao livro | medir_regras_vida.py, em partida |
| [no máximo um nível por vez](https://adnd2e.fandom.com/wiki/Experience_%28PHB%29) | sobra para um ponto antes do nível seguinte | a experiência fica inteira: 2.000.000 de uma vez levaram 223.843 a 2.223.843, e sobe-se um nível após o outro | fica como no jogo original | medir_regras_sorte.py, em partida |
| [10% a mais com atributo principal de 16 ou mais](https://adnd2e.fandom.com/wiki/Experience_%28PHB%29) | guerreiro, mago, sacerdote e ladrão | o jogo original não dá: 45 para cada um dos seis, com Força 18 ou não | fica como no jogo original | medir_regras_vida.py, em partida; decidido pelo Rafael: NÃO, fica como no jogo (27/12/2026, fala ee80b498; REGRAS-A-REVER.md) |

## 9. Combate

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [modificadores: invisível, atordoado, dormindo](https://adnd2e.fandom.com/wiki/Combat_%28PHB%29) | tabela 51: invisível -4, atordoado +4, dormindo acerta sempre | invisível: 4 a favor de quem ataca sem ser visto, -4 contra quem ataca o que não vê; dormindo é acertado sempre (13 de 13); atordoado também, sem jogada (48 de 48) | fica como no jogo original | medir_regras_combate.py e medir_regras_golpe.py, em partida; só o atordoado difere, e a favor de quem ataca |
| [modificadores: por trás +2, terreno alto +1](https://adnd2e.fandom.com/wiki/Combat_%28PHB%29) | tabela 51 | por trás: 0 de diferença com três atacantes; terreno alto: a função de acerto não chama nada que leia a altura do chão (provável; não medido em partida) | fica como no jogo original | medir_regras_golpe.py, em partida (28/12/2026); a função de acerto do executável não olha a direção |
| [THAC0](https://adnd2e.fandom.com/wiki/Definitions_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [20 acerta sempre e 1 erra sempre](https://adnd2e.fandom.com/wiki/The_Attack_Roll_%28PHB%29) | 1d20 contra THAC0 menos a armadura | o mesmo | igual ao livro | medir_regras_combate.py, quatro partidas: nenhum 1 acertou, todo 20 acertou |
| [acerto crítico](https://adnd2e.fandom.com/wiki/The_Attack_Roll_%28PHB%29) | o livro do jogador não tem dano dobrado no 20 | 20 dobra o dano; elmo impede | fica como no jogo original | regra opcional do Guia do Mestre que o jogo original adota, e todo elmo do jogo depende dela |
| [armadura vale diferente contra corte, perfuração e impacto](https://adnd2e.fandom.com/wiki/Weapon_Types_vs._Armor_Modifiers_%28PHB%29) | tabela 52, regra opcional | igual em todas as armaduras comuns | comparada casa por casa | regras_livro.py |
| [THAC0 por nível](https://adnd2e.fandom.com/wiki/Calculating_THAC0_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [apresentação](https://adnd2e.fandom.com/wiki/Combat_and_Encounters_%28PHB%29) | regra de mesa | sem regra própria | não se aplica ao jogo | não há o que medir |
| [rodada de um minuto, turno de dez rodadas](https://adnd2e.fandom.com/wiki/The_Combat_Round_%28PHB%29) | 60 segundos | 6 segundos; turno de 60 | fica como no jogo original | todas as durações de magia do jogo já estão nessa escala, dez rodadas por turno como no livro |
| [todos declaram e depois agem](https://adnd2e.fandom.com/wiki/The_Combat_Sequence_%28PHB%29) | ordem por lado | tempo real com pausa | o motor não permite | o motor não tem turnos por lado |
| [1d10 mais velocidade da arma ou tempo da magia](https://adnd2e.fandom.com/wiki/Initiative_%28PHB%29) | o menor age antes | a velocidade e o tempo da magia atrasam o golpe dentro da rodada | igual ao livro | em partida (28/12, medir_regras_golpe.py): adaga de velocidade 2, golpe 6,0 s depois da ordem; arma de velocidade 7, 11,6 s |
| [penalidade de duas armas](https://adnd2e.fandom.com/wiki/Attacking_with_Two_Weapons_%28PHB%29) | -2 e -4, só guerreiros e ladrões; patrulheiro sem penalidade | com o componente 1880, -2 na principal e -4 na segunda sem ponto no estilo; o jogo original dá -4 e -8 | igual ao livro | medir_regras_combate.py, em partida (27/12, saída 0), três classes |
| [um ataque a mais, e só um](https://adnd2e.fandom.com/wiki/Attacking_with_Two_Weapons_%28PHB%29) | mesmo com vários ataques | a segunda arma soma um ataque por rodada | igual ao livro | medir_regras_combate.py, em partida (27/12/2026) |
| [investida, retirada e golpe de oportunidade](https://adnd2e.fandom.com/wiki/Movement_in_Combat_%28PHB%29) | +2 no acerto e dano dobrado de lança na investida | não existem no motor | o motor não permite | não há ação nem estado para isso; velocidade fora de combate igual à de dentro |
| [socos que desacordam](https://adnd2e.fandom.com/wiki/Attacking_Without_Killing_%28PHB%29) | tabela 58 | o soco que zeraria a vida deixa 1 ponto e desacorda; nunca mata. A duração é do executável (15 s por ponto que passou), não a da tabela | o motor não permite | em partida (28/12): 21 de dano só de punho num ogro com 6 de vida, desacordado duas vezes e vivo; quem matou foi a adaga. Lido em CGameEffectDamage::ApplyEffect |
| [magia de toque pede acerto](https://adnd2e.fandom.com/wiki/Touch_Spells_and_Combat_%28PHB%29) | jogada de ataque contra a armadura | Aperto Chocante joga o dado: 3 de 5 no alvo aberto, 0 de 4 no blindado | igual ao livro | medir_regras_golpe.py, em partida (28/12/2026) |
| [distância média -2, longa -5](https://adnd2e.fandom.com/wiki/Missile_Weapons_in_Combat_%28PHB%29) | tabela 45 | um alcance só, sem faixa | o motor não permite | o item tem um campo de alcance e nenhum de faixa |
| [força não ajuda besta; ajuda arma de arremesso](https://adnd2e.fandom.com/wiki/Missile_Weapons_in_Combat_%28PHB%29) | arco só com arco próprio | com o componente 1880, a Força entra no acerto e no dano da arma arremessada; besta e arco sem Força | igual ao livro | medir_regras_combate.py, em partida (27/12, saída 0): adaga, seis personagens; o dardo só foi lido no arquivo |
| [ataques por rodada de cada arma de tiro](https://adnd2e.fandom.com/wiki/Missile_Weapons_in_Combat_%28PHB%29) | tabela 45: arco 2, dardo 3, besta pesada 1 a cada 2 | igual, menos a besta pesada | comparada casa por casa | regras_livro.py |
| [aparar](https://adnd2e.fandom.com/wiki/Special_Defenses_%28PHB%29) | regra de mesa | regra opcional; abrir mão da ação para defender não existe no motor | não se aplica ao jogo | não há o que medir |
| [salvamentos por nível](https://adnd2e.fandom.com/wiki/The_Saving_Throw_%28PHB%29) | tabela da página | igual, casa por casa, ou com motivo em REGRAS-TABELAS.md | comparada casa por casa | regras_livro.py |
| [20 passa sempre](https://adnd2e.fandom.com/wiki/The_Saving_Throw_%28PHB%29) | 1d20 igual ou maior | 1d20 mais os bônus, igual ou maior que a resistência; não há 1 que falhe sempre nem 20 que passe sempre. Resistência 20 nunca passa sem bônus, e 1 ou menos passa sempre | o motor não permite | lido no executável, 27/12 (CGameEffect::CheckSave e o sorteio em ProcessEffectList); não há tabela que mude isso |
| [porcentagem contra a magia que atinge a criatura](https://adnd2e.fandom.com/wiki/Magic_Resistance_%28PHB%29) | 1d100, antes do salvamento | a mesma ordem: sorteio de 0 a 99 contra a porcentagem e, se a magia passa, o salvamento; vale por efeito, com um sorteio só para a magia | igual ao livro | lido no executável, 27/12 (CGameEffect::CheckSave) |
| [expulsar mortos-vivos](https://adnd2e.fandom.com/wiki/Turning_Undead_%28PHB%29) | tabela 61, 2d6 criaturas; paladino conta 2 níveis a menos | nível do alvo mais 0 a 3, sorteado: até o nível de quem expulsa, foge; com mais de 4 de folga além disso, é destruído, ou controlado se quem expulsa for mau. Paladino conta 2 níveis a menos, como no livro. Não há tabela nem limite de 2d6 criaturas | o motor não permite | lido no executável, 27/12 (CGameSprite::TryToTurn e GetTurnUndeadLevel); a conta é fixa |
| [acerto causa ao menos 1 de dano](https://adnd2e.fandom.com/wiki/Injury_and_Death_%28PHB%29) | mesmo com bônus negativo | dado 1 com Força 3 (-1 no dano): 1 de dano | igual ao livro | medir_regras_sorte.py, em partida |
| [o multiplicador das costas vale só para a arma](https://adnd2e.fandom.com/wiki/Injury_and_Death_%28PHB%29) | dado e bônus mágico da arma; a Força entra depois, sem multiplicar | a Força entra depois, sem multiplicar: dado 2, vezes 3, mais 2 da Força 18 = 8 de dano (seriam 12 se ela multiplicasse) | igual ao livro | medir_regras_golpe.py, em partida (28/12/2026): um golpe furtivo, com a conta que o motor escreve |
| [dreno de nível tira vida, acerto e magias](https://adnd2e.fandom.com/wiki/Special_Damage_%28PHB%29) | volta com Restauração | níveis negativos até restaurar | coberta por outro pedido | docs/BUGS-CONHECIDOS.md; medir junto com o P179 |
| [queda](https://adnd2e.fandom.com/wiki/Special_Damage_%28PHB%29) | 1d6 a cada 3 metros | ninguém cai no jogo | não se aplica ao jogo | não há o que medir |
| [veneno](https://adnd2e.fandom.com/wiki/Special_Damage_%28PHB%29) | dano ou morte conforme o tipo, com salvamento | dano por tempo, por criatura | fica como no jogo original | cada veneno está na ficha da criatura original |
| [descanso devolve 1 ponto por dia](https://adnd2e.fandom.com/wiki/Healing_%28PHB%29) | 3 com repouso completo | 1 ponto em 8 horas | igual ao livro | medir_regras_vida.py, em partida, em duas vagas da equipe |
| [cura não passa do máximo](https://adnd2e.fandom.com/wiki/Healing_%28PHB%29) | nunca | o mesmo | igual ao livro | medir_regras_vida.py, em partida: 0 acima do máximo |
| [morre com 0 pontos de vida](https://adnd2e.fandom.com/wiki/Character_Death_%28PHB%29) | 0 ou menos | com 0 morre, com 1 vive | igual ao livro | medir_regras_vida.py, em partida |
| [50 de dano num golpe pede salvamento contra morte](https://adnd2e.fandom.com/wiki/Character_Death_%28PHB%29) | 1 golpe só | não existe no jogo original | o motor não permite | o motor não avisa o tamanho do golpe; posto à mão mataria personagem da história |
| [ressuscitar tira 1 de Constituição](https://adnd2e.fandom.com/wiki/Character_Death_%28PHB%29) | para sempre | não tira | fica como no jogo original | decidido pelo Rafael: NÃO, fica como no jogo (26/12/2026, 23h55; REGRAS-A-REVER.md) |

## 10. Tesouro

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [tesouro e divisão](https://adnd2e.fandom.com/wiki/Treasure_%28PHB%29) | regra de mesa | tesouro é o que a história pôs em cada lugar; a equipe divide como quiser | não se aplica ao jogo | não há o que medir |
| [tesouro e divisão](https://adnd2e.fandom.com/wiki/Treasure_Types_%28PHB%29) | regra de mesa | tesouro é o que a história pôs em cada lugar; a equipe divide como quiser | não se aplica ao jogo | não há o que medir |
| [item mágico precisa ser identificado](https://adnd2e.fandom.com/wiki/Magical_Items_%28PHB%29) | por uso, sábio ou magia | saber por nível e classe, magia Identificar ou loja | fica como no jogo original | tabela LORE: bardo 10 por nível, mago e ladrão 3, os outros 1 |
| [tesouro e divisão](https://adnd2e.fandom.com/wiki/Dividing_and_Storing_Treasure_%28PHB%29) | regra de mesa | tesouro é o que a história pôs em cada lugar; a equipe divide como quiser | não se aplica ao jogo | não há o que medir |

## 11. Encontros

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [encontro ao acaso à altura do lugar](https://adnd2e.fandom.com/wiki/Encounters_%28PHB%29) | tabela do mestre | bandos sorteados e em número à altura da equipe | coberta por outro pedido | P239 e P240: componentes 1660 e 1720 |
| [surpresa](https://adnd2e.fandom.com/wiki/The_Surprise_Roll_%28PHB%29) | 1 a 3 em 1d10; perde uma rodada | não existe no motor | o motor não permite | sem estado de surpresa; o mais perto é o ataque escondido |
| [a que distância se percebe o inimigo](https://adnd2e.fandom.com/wiki/Encounter_Distance_%28PHB%29) | regra de mesa | o mapa mostra | não se aplica ao jogo | não há o que medir |
| [fugir, conversar ou lutar](https://adnd2e.fandom.com/wiki/Encounter_Options_%28PHB%29) | regra de mesa | é a própria jogada | não se aplica ao jogo | não há o que medir |

## 12. Personagens do mestre

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [seguidores, mercenários e deveres](https://adnd2e.fandom.com/wiki/NPCs_%28PHB%29) | regra de mesa | os companheiros da saga têm história própria; castelo de classe é do BG2 | não se aplica ao jogo | não há o que medir |
| [seguidores, mercenários e deveres](https://adnd2e.fandom.com/wiki/Hirelings_%28PHB%29) | regra de mesa | os companheiros da saga têm história própria; castelo de classe é do BG2 | não se aplica ao jogo | não há o que medir |
| [seguidores, mercenários e deveres](https://adnd2e.fandom.com/wiki/Followers_%28PHB%29) | regra de mesa | os companheiros da saga têm história própria; castelo de classe é do BG2 | não se aplica ao jogo | não há o que medir |
| [seguidores, mercenários e deveres](https://adnd2e.fandom.com/wiki/Henchmen_%28PHB%29) | regra de mesa | os companheiros da saga têm história própria; castelo de classe é do BG2 | não se aplica ao jogo | não há o que medir |
| [seguidores, mercenários e deveres](https://adnd2e.fandom.com/wiki/Player_Character_Obligations_%28PHB%29) | regra de mesa | os companheiros da saga têm história própria; castelo de classe é do BG2 | não se aplica ao jogo | não há o que medir |

## 13. Visão e luz

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [visão no escuro](https://adnd2e.fandom.com/wiki/Vision_and_Light_%28PHB%29) | até 18 metros | visão infravermelha da raça | coberta por outro pedido | P191 |
| [não vê o alvo, erra mais](https://adnd2e.fandom.com/wiki/Vision_and_Light_%28PHB%29) | -4 | cego perde 4 no acerto e 4 na armadura | igual ao livro | lido no executável (28/12/2026): CGameEffectBlindness::ApplyEffect |

## 14. Tempo e movimento

| Regra | O que o livro diz | Como é no jogo | Decisão | Como se mede |
|---|---|---|---|---|
| [unidades de tempo](https://adnd2e.fandom.com/wiki/Time_and_Movement_%28PHB%29) | rodada, turno, hora | rodada de 6 segundos | fica como no jogo original | mesma linha da rodada de combate |
| [deslocamento base por raça](https://adnd2e.fandom.com/wiki/Movement_%28PHB%29) | humano, elfo e meio-elfo 12; anão, gnomo e halfling 6 | todas as raças andam igual | fica como no jogo original | lido na versão nova, 28/12: move_scale 9 nos 285 corpos de personagem; fica como no original |
| [nadar e prender a respiração](https://adnd2e.fandom.com/wiki/Swimming_%28PHB%29) | regra de mesa | não há água funda por onde andar | não se aplica ao jogo | não há o que medir |
| [escalar](https://adnd2e.fandom.com/wiki/Climbing_%28PHB%29) | regra de mesa | o mapa só tem caminho a pé | não se aplica ao jogo | não há o que medir |
| [escalar](https://adnd2e.fandom.com/wiki/Climbing_Tables_%28PHB%29) | regra de mesa | o mapa só tem caminho a pé | não se aplica ao jogo | não há o que medir |
