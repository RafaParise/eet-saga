# Classe dupla que volta a evoluir (P65) e classes fracas (P66)

## P65: o que o motor permite (23/12/2026, lido no executável 2.7.3 do EET no Linux)
- O executável nativo tem os símbolos: `nm -C` e `objdump -d -C` mostram as funções pelo nome (varrer o programa inteiro leva ~2 s). Vale mais que fórum antigo.
- [Certo] Dupla ou múltipla = as marcas de "classe original" (0x10 da ficha, bits 0x8 a 0x100; em memória, sprite+0x568). `CAIObjectType::IsDualClass` lê essas marcas.
- [Certo] Quem ESCREVE as marcas: `MakeDualClass` (liga), `MakeSingleClass` (apaga, chamada só por `ImportCharacter`) e a leitura do save. Nenhuma ação de script apaga: as que tocam nesse campo só mexem em
  paladino ou patrulheiro caído, "já esteve na equipe" e o bit mais alto. Bate com os modders: https://forums.beamdog.com/discussion/87293/dual-class-through-scripts-how-to
- Logo, o [Palpite] do ESTADO ("tirar a marca no empate") não dá por script dentro do jogo. Caminhos que sobram:
  - A. Dentro do jogo, sem tirar a marca: script nosso que, depois do empate, sobe a classe antiga com `ChangeStat` (nível, vida, THAC0) e aplica a tabela dela. Funciona no celular; a imitar: perícias, magias por nível e HLA.
    Relato de que `ChangeStat` no nível funciona: https://www.gibberlings3.net/forums/topic/31060-scripting-a-change-from-single-class-to-multiclass/
  - B. No save, fora do jogo: apagar a marca e DOBRAR o XP (a múltipla divide por 2; a dupla conta só o da classe nova). Cabe no molde do `consertar_personagem.py`; no celular exige outro caminho.
    Contra: em 2015 um modder fez o INVERSO (ligar a marca numa múltipla) e nada mudou: https://www.gibberlings3.net/forums/topic/27284-is-there-a-cre-flag-that-determines-dual-classing-vs-multiclassing/
- PROVADO EM JOGO (23/12/2026, numa cópia, `ferramentas/provar_dupla.py`, saída 0): mesmo humano guerreiro 7 / mago 7, mesmo XP por classe. Com a marca, só o mago subiu (7/8, vida 49 > 53).
  Sem a marca e com o XP em dobro, subiram os DOIS (8/8, vida 49 > 56). O relato de 2015 no sentido inverso não vale para este caso no 2.7.3. O caminho B funciona.
- CONVERSOR (23/12/2026): `ferramentas/classe_dupla.py SAVE [--aplicar DESTINO]`, com teste. Só em cópia; só quando a classe nova PASSOU a antiga (no empate o próprio jogo ainda deixa a antiga desligada).
  Provado em jogo com `provar_dupla.py --conversor` (saída 0), cinco fichas de humano: kensai/mago sem converter (só o mago subiu, 8/10), kensai/mago (9/10), furioso/clérigo (9/10), mago que virou guerreiro (9/11, o mago recuperou 2 níveis
  de uma vez) e guerreiro/ladrão 19/23 com 2,86 milhões (20/24 e dois poderes de nível alto escolhidos na tela). O ponto de perícia ganho ficou gravado.
  Depois, `provar_reforma.py`: salvar, recarregar, descansar, sair e voltar. Nenhuma perda. Só as fichas 2 e 4 ganharam poderes (Fúria; evasão e golpe do ladrão): são montadas e nunca tinham recebido a tabela da classe. [Provável] não acontece com personagem de verdade.
- [Certo, 23/12/2026, todas as escritas em sprite+0x568 lidas] nenhum efeito (opcode) nem ação limpa a marca durante a partida; as duas ações que regravam o campo inteiro só mexem no bit mais alto. Não procurar de novo.
  Disparo possível: caminho A (script que imita a evolução, serve no celular) ou converter o save no lançador do PC.
- DISPARO (decidido e provado em jogo em 23/12/2026 ~16h30): caminho B pelo lançador. Com o jogo aberto pelo atalho, `crash_eet.py jogar` liga um vigia (`classe_dupla.vigiar`): quando um save é gravado com alguém DA EQUIPE cuja classe nova
  passou a antiga, ele põe ao lado outro save, "Classes unidas ...", que aparece no topo da tela Carregar. O save do jogador nunca é tocado. Aviso do sistema uma vez por pessoa em cada partida; o manual e o resumo do 640 explicam.
  O caminho A foi descartado: imitar por script perderia perícias, magias e poderes de nível alto.
  Prova: `bash ferramentas/provas_dupla.sh unidas [--sem-depuracao]` (`provar_classes_unidas.py`), saída 0 nas duas formas: guerreiro 8 / mago 8 > 8/9 dentro do jogo > salva > o save novo aparece > carrega > 9/10, vida 79 > 83 > 90.
  Imoen, Nalia e Anomen já nascem de classe dupla: só entram se estiverem na equipe (a 1ª rodada do vigia converteu Imoen e Nalia paradas fora dela).
  FALTA: versão final; ver o aviso do sistema por cima do jogo em tela cheia; no celular não há vigia (com o P42: o mesmo `classe_dupla.py --vigiar` no Termux, [Palpite], sem prova).
- DEFEITO DO JOGO ORIGINAL (23/12/2026 ~22h25, provado em jogo): QUALQUER multiclasse com kit sobe de nível sem receber o poder de kit daquele nível, mesmo sem nunca ter sido classe dupla e mesmo quando só uma classe sobe.
  Casos (`provar_dupla.py` com outros CASOS, contados por `contar_poderes.py`): kensai puro 8 > 9 recebeu (SPCL141 e SPCL144 de 2 para 3); kensai/mago e furioso/mago 8/9 > 9/10, kensai/clérigo 8/9 > 9/9 e 9/10: nada.
  (Todas as fichas partem do mesmo kensai: no furioso o poder velho é do kensai; vale só o fato de não ter entrado nada.) A causa exata no `LevelUp` não foi achada. Não testado: multiclasse SEM kit (druida, patrulheiro).
  [Certo, lido no executável] `JoinParty` e a ação `AddKit` (274) tiram a tabela inteira e a refazem (`RemoveNewSpecialAbilities` + `AddNewSpecialAbilities`): por isso sair e voltar entrega, sem dobrar. `AddSuperKit` (289) só soma: DOBRA, não usar.
- CONSERTO, componente 760 do `univo_eet` (`lib/kitmulti.tpa`), provado em jogo na `_prova-ident1` (23/12 ~23h): ao subir de nível pela ficha, o script de mundo roda `AddKit` com o valor que a pessoa já tem; quem não tem kit usa `TRUECLASS` (0x4000).
  SEM KIT o defeito era o mesmo. `provar_dupla.py --sem-kit`, saída 0: guerreiro/druida, clérigo/patrulheiro, guerreiro/ladrão, o mesmo com o campo do kit zerado (`Kit(X,TRUECLASS)` não reconhece 0: precisa de `Kit(X,0)`) e ilusionista/ladrão (a escola fica).
  A tabela inteira é refeita: poder de nível anterior que faltava também chega. Limite: age quando a ficha volta à tela; quem fecha a ficha em menos de 1 s recebe na próxima vez que a abrir.

## P67: nenhuma estrela de perícia se perde na classe dupla
- [Certo, lido no executável] cada perícia guarda dois números: bits 0-2 = o que vale agora, bits 3-5 = o da outra classe. Ao mudar de classe o jogo troca os dois; quando a nova passa a antiga ele junta e fica o MAIOR
  (`CombineAllActiveInactiveProficiencies`, chamada em `ResetLevelUpPanel`). THAC0 e dano só usam o número ativo: por isso as estrelas "somem" no meio do caminho.
- Conserto: componente 630 do `univo_eet` (`lib/pericias.tpa`), que serve no PC e no celular sem mexer em save:
  1. a cada 60 s de relógio um feitiço invisível compara cada perícia; se a da classe antiga é maior, a ativa sobe até ela (ficha, THAC0 e dano). Repetir não acumula;
  2. ao abrir a tela de subir de nível o reforço sai e volta logo depois. Motivo: `ResetLevelUpPanel` soma "limite menos estrelas" das armas que a classe nova usa; com a adaga em 5 e limite 1 a conta fica negativa e o ponto novo SUMIA;
  3. o "+" recusa ponto em arma onde ele não renderia nada (adaga com 5 da classe antiga). Se não houver nenhuma arma útil, aceita, senão a tela não fecharia. Vale também na tela da mudança de classe.
- O limite da classe nova continua o da tabela `weapprof.2da`. Depois que ela passa a antiga, vale de novo o limite da antiga (guerreiro: 5).
- Prova: `ferramentas/provar_pericias.py` (com teste): guerreiro 8 / mago 5 com adaga 5, espada bastarda 4, cajado 2; sobe a mago 6 (ponto novo foi para o dardo, 1 estrela) e, em outra ficha, a mago 9.
  Armadilha: subir de nível deixa o jogo PAUSADO; "esperar 65 s" sem despausar não prova nada, por isso a prova confere o relógio do save.
- FALTA: ver em jogo a tela da própria mudança de classe, e a versão final.

## P68 e P69: manual e resumo na tela da classe dupla (23/12/2026)
- Componente 640 do `univo_eet` (`lib/duplatela.tpa` gera os dados, `lib/duplatela.lua` escreve o texto). Último da instalação: lê as tabelas e os itens já prontos. Se algo nosso falhar, volta o texto original do jogo.
- Manual no lugar do aviso antigo, antes de escolher. Resumo no último passo: perícias (e quais armas ficam guardadas), armas e armaduras agora e depois, habilidades por nível, vida, THAC0, proteções, nível e experiência da volta.
- [Certo, lido no executável] arma: enquanto a antiga dorme valem a classe nova E a combinação; depois, só a combinação (`CheckItemUsableByClass`). As proibições do kit valem sempre (`GetKitMask`).
- "Pode", "só algumas" e "não pode" saem de itens COMUNS de cada tipo (~60). Um item único pode fugir da regra do tipo.
- DEFEITO DO JOGO ORIGINAL, achado pela prova e visto também sem nada nosso: escolher a classe e desistir (Cancelar ou Voltar) apaga TODAS as estrelas para sempre, e trocar de ideia e confirmar outra classe também.
  Causa: `ResetProficienciesPanel` chama `RemoveAllOfType` nos efeitos de perícia. Quem escolhia magias de mago e desistia ficava com elas no livro.
  Conserto no 640: voltar um passo fecha a tela inteira, e a ficha recebe de volta as estrelas e perde as magias escolhidas.
- Provas (na cópia, ~1,5 min cada, duas partidas juntas): `provar_tela_dupla.py` (o texto do resumo contra o save, fotos) e `provar_cancelar_dupla.py` (4 casos). Fora do jogo: `test_duplatela.py`.
- ARMA PROIBIDA, provado em jogo com o mouse (`provar_arma_proibida.py`, saída 0, partida sem depuração): ao virar mago, o próprio jogo tira da mão a espada e do corpo as placas e guarda na mochila, sem perder nada; lá aparecem em
  vermelho. Arrastar a espada para a mão: "Não pode usar o objeto." A adaga entra. No guerreiro 8 / mago 9, que já recuperou a antiga, a mesma espada entra.
- MOCHILA CHEIA (`provar_arma_proibida.py --cheia`): as placas e a espada caem no chão, aos pés dele, SEM aviso do jogo. Nada some (contado na área salva), mas dava para ir embora sem ver: o manual e o resumo agora avisam.
- PARTIDA SEM DEPURAÇÃO: opção `--sem-depuracao` das provas (e do `foto_jogo.py`). O jogo cria o console `C` do mesmo jeito (`CLUAConsole::LuaInit`), e o `Eval` não olha o modo. `provar_pericias.py`, `provar_cancelar_dupla.py` e `provar_arma_proibida.py` saíram 0 assim: o 630 e o 640 funcionam numa partida normal.
- FALTA: clicar nos botões de verdade da tela da classe dupla (a prova chama as mesmas funções deles); versão final.

## P66: classes fracas, o que dizem (relatos lidos em 23/12/2026; medido depois, no fim deste bloco)
| Classe | Queixa | Fonte | Contraponto |
|---|---|---|---|
| Monge | fraco do nível 1 ao 8; vida de sacerdote, sem bônus de Constituição de guerreiro; sem elmo; aceleração melhorada não vale; na ToB o dano do punho perde para arma boa | [Beamdog 73623](https://forums.beamdog.com/discussion/73623/any-mod-that-actually-makes-monk-decent), [G3 21606](https://www.gibberlings3.net/forums/topic/21606-monks/page/2/) | no G3 dizem que do 14 em diante é até forte demais: o buraco é o começo |
| Ladrão e kits | THAC0 e armadura fracos, pouco dano fora de armadilha e ataque pelas costas até as HLAs | [Beamdog 72861](https://forums.beamdog.com/discussion/72861/factual-class-kit-major-strengths-and-weaknesses) | com HLA muda de figura |
| Discípulo de dragão | perde 1 magia por nível; armadura e regeneração não compensam | [Beamdog 40138](https://forums.beamdog.com/discussion/40138/what-are-your-feelings-about-ee-classes) | - |

Mods lidos só pela descrição, nenhum instalado:
- Monastic Orders (aquadrizzt): REFAZ o monge como kit de ladrão. Não serve: ele pediu só acréscimo.
- Talents of Faerûn (DavidW): discípulo de dragão ganha imunidade a paralisia no 7 e a encanto no 13. Só acrescenta: bom modelo. https://www.gibberlings3.net/subpages/tof/class/
- Improved Monk (Balthazar): poderes a mais e HLAs próprias, instala por último e aceita kits de outros mods. Candidato; ler o código antes. https://www.gibberlings3.net/forums/topic/38590-improvedmonk-balthazar-mode-armed-monk/

### Medido (23/12/2026, `ferramentas/medir_classes.py JOGO`, na cópia `_prova-fichas-final`, com SCS)
Régua igual para todos: vida no máximo do dado, sem atributo alto, uma arma só, mágica conforme o nível; fora HLA, itens e poderes ativados. Serve para comparar, não para prever a luta.
Dano médio por rodada (antes > com o componente 670):
| Classe | Nível 1 | 8 | 20 | 30 | 40 |
|---|---|---|---|---|---|
| Guerreiro (referência) | 3,9 | 11,1 | 27,3 | 29,7 | 30,4 |
| Monge | 1,2 > 2,5 | 5,5 > 9 | 48,6 | 49,3 | 43,5 |
| Ladrão, Caçador de Recompensas, Dançarino das Sombras | 1,6 | 1,9 > 3,4 | 3 > 16,2 | 3 > 18,9 | 2,9 > 18,6 |
| Assassino | 2,2 | 2,6 > 4,2 | 3,8 > 18,9 | 3,8 > 21,7 | 3,7 > 21,4 |
| Espadachim | 1,6 | 4,2 | 9,4 > 18,9 | 12,4 > 24,8 | 15,6 > 31,2 |
- MONGE: a queixa vale só até o nível ~11. Depois passa do guerreiro nesta régua (4 ataques no 18). [Certo, lido no executável] o punho ganha meio ataque a cada `UNARMED_DIVISOR` níveis (`clswpbon.2da`, 3), contando até o 20.
  Não medido: contra inimigo que exige arma melhor que +4 o punho não serve; arma boa e força pesam mais no guerreiro.
- LADRÃO: o caso grave. ~11% do dano do guerreiro no 20, sem magia que compense; e o CDTweaks 2620, que instalamos, deixa mais criaturas imunes ao golpe pelas costas.
- DISCÍPULO DE DRAGÃO: 45 magias por dia no 20 contra 54 do feiticeiro, uma a menos por círculo, como diz a descrição. CORREÇÃO (23/12, à noite): eu tinha escrito que o jogo original tirava duas. ERRADO: a `mxspldd.2da` traz 2 a menos,
  mas o motor soma 1 por círculo a quem tem kit (`GetMaxMemorizedSpellsMage`; visto na ficha em jogo). Não há defeito; o 670 deixou de mexer nessa tabela. Lição: número de tabela só vale depois de visto na ficha.
- Bardo e kits também batem pouco (3 a 5 por rodada), mas têm magia até o 8º círculo: não mexi. O Bufão é o de menos poderes: rever em jogo.

### O que se acrescentou: componente 670 do `univo_eet` (`lib/classes.tpa`), passo `univo-classes`, antes do 640
- Monge e os 4 kits: +2 para acertar e +2 de dano do 1 ao 11 (sai no 12, com o punho já mágico); +3 de vida nos níveis 1, 3, 5 e 7.
- Ladrão de classe ÚNICA e kits: +1/+1 nos níveis 4, 8, 12, 16, 20 e 24; meio ataque nos 10 e 20. O Espadachim só ganha os ataques (acerto e dano ele já tem). Multiclasse e classe dupla ficam fora (efeito 177, só classe 4).
- Discípulo de dragão: imune a paralisia no 7 e a encanto no 13 (modelo do Talents of Faerûn). As magias ficam como no original.
- A descrição de cada classe conta o reforço em português. Nenhum poder original saiu.
- PROVADO EM JOGO numa cópia (23/12 ~17h35, `ferramentas/provar_classes.py`, saída 0, partida sem depuração): cinco fichas nuas subindo pela tela do jogo. Bônus de acerto e dano na ficha: ladrão +1 no 4, +5 no 20, +6 no 50;
  Espadachim só com os dele e 2 ataques no 20; guerreiro/ladrão 20/23 sem nada; monge +2 no 1 e no 11, zero no 12; discípulo de dragão com 5 magias por círculo no 20. Salvar e recarregar não dobra.
- Visto depois na cópia idêntica à versão final (23/12 ~22h18, `provar_classes.py`, saída 0): monge e os 4 kits até o 50, 3 kits de ladrão até o 50.

### Tabela completa e veredito (23/12/2026 ~22h35, versão final): `docs/CLASSES-TABELA.md`
- No nível 30, dano por rodada com uma arma só: guerreiro 29,7; paladino e patrulheiro 24,9; monge 49,3; ladrão e kits 18,9 a 24,8 (sem o 670 eram 3). Abaixo de 5 só ficam bardo, clérigo, druida, mago, feiticeiro e xamã, todos com 40 a 59 magias por dia.
- BUFÃO, revisto: não tem poder por nível, mas a canção dele (`SPCL751A`, lida na versão final) obriga TODO inimigo perto a testar resistência a cada rodada: confusão no 1, mais lentidão no 15, mais desmaio no 20. Magias iguais às dos outros bardos (40 por dia, 8º círculo).
  Fraqueza real: chefe da ToB com resistência boa ou imune ignora a canção; contra ele o Bufão vale pelas magias. Não é inútil: não mexi.
- Ninguém ficou sem papel no fim da saga nesta régua. Limite dela: não mede luta de verdade.

## P70: toda raça em toda classe (23/12/2026)
- Regra pedida: a das edições atuais. Na 5ª edição nenhuma raça é proibida em nenhuma classe [Certo pela regra básica, de memória; nenhuma fonte aberta aqui].
- O CDTweaks já instalado (2360, 2380, 2357, 2371) libera as 7 raças nas 71 classes e kits, as multiclasses para todos e a classe dupla para não humanos. Sobrava UMA proibição: gnomo mago só podia ser ilusionista.
- Componente 680 do `univo_eet` (`lib/racas.tpa`, passo `univo-classes`): o gnomo recebe a lista de escolas do humano, inclusive mago sem escola; e qualquer 0 que um mod ponha na `clsrcreq.2da` vira 1.
- Conferir: `python3 ferramentas/conferir_racas.py JOGO` (só lê; saída 0 = nada proibido). Em jogo: `python3 ferramentas/provar_racas.py COPIA DESTINO`.
- Fora do pedido e mantido: atributo mínimo por classe, tendência exigida (paladino leal e bom) e itens de raça.
- PROVADO EM JOGO numa cópia (23/12 ~17h40, saída 0, com foto): elfo bardo, halfling feiticeira, gnomo transmutador, anão paladino e meio-orc monge criados na tela até a etapa da aparência. FALTA: a versão final.

## P199: só o que os livros dão (25/12/2026), componente 1280 do `univo_eet`, por cima do 670
Fonte única das vantagens a mais: `docs/classes-fontes.json`. Conferir: `python3 ferramentas/fontes_classes.py JOGO` (saída 0 = nenhuma sem fonte).
| Classe | Sai (sem livro) | Entra (SRD 3.5) |
|---|---|---|
| Monge e kits | +2/+2 do 1 ao 11; +3 de vida em 1, 3, 5 e 7 | rajada de golpes no punho: +1 ataque nos níveis 1 e 2, +1/2 nos 3 a 5, com -2 para acertar (-1 no 5). Do 6 em diante os ataques da classe já cobrem |
| Ladrão de classe única e kits | todo o dano; o acerto do 24; meio ataque nos 10 e 20 | +1 para acertar em 4, 8, 12, 16 e 20 (o livro dá até +15 no 20, o jogo 9: não passa); meio ataque nos 8 e 15. O Espadachim só ganha os ataques |
| Discípulo de dragão | encanto no 13; paralisia no 7 | sono e paralisia no 16, a apoteose, junto dos 100% de fogo |
- Quem já jogava com o reforço antigo: `UVLIMPA` em todo nível tira da ficha o que ficou gravado, ao subir o próximo nível.
- Os kits do Icewind Dale 2 não usam tabela `clab*`: a lista sai da `kitlist.2da` (a primeira versão do 1280 pulou `oholdord` e `ohbrkone`).
- O ataque furtivo e o resto dos livros (sopro por espécie, garras, asas) são da versão 2: P200 a P203.
