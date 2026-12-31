# Animações das magias (P343 e P344)

A fala inteira está em `memoria/FALAS.md` (P343, P344): a animação da escola fica, misturada ao elemento ou à cor da magia; as animações das magias são refeitas com base no Icewind Dale.

## O que o motor faz ao conjurar (lido no executável, `CGameSprite::ApplyCastingEffect`, 29/12/2026)
1. **Campo 0x22 da magia (um número só):** 9 a 16 = brilho da escola (projéteis 0x6E a 0x75, `cgnecrom` a `cgdivina`) mais o som da conjuração; 17 a 34 = só faíscas coloridas; qualquer outro número = nada. Não aceita desenho novo por número.
2. **Efeitos de conjuração da magia (0x6E e 0x70):** aplicados no conjurador logo depois, no começo da conjuração. É por aqui que entra o elemento: efeito 140, parâmetro 2 = 0, parâmetro 1 = número do projétil nosso no `projectl.ids`, **sem somar 1** (o IESDP manda somar; o motor já soma, e com +1 nada aparece). Desenha **por cima**, sem tirar o da escola. O WeiDU tem função pronta (`ADD_SPELL_CFEFFECT`).
3. **Duração:** a do brilho da escola é o tempo de conjurar x 10 + 4 tiques (15 tiques = 1 s). O nosso usa o modo de tempo 10 (tiques) com a mesma conta. O brilho acaba por contador próprio, com a sequência final do desenho.
4. **O desenho:** `.bam` de 3 sequências (abre, repete, fecha), somando luz (o preto some). Projétil: cópia do `cginvoca.pro` com o nome do `.bam` em 0x104.
5. 833 magias da saga já têm efeito de conjuração (321, 146, 171...): acrescentar, nunca substituir.

6. **Armadilha:** o motor lê os efeitos de conjuração sempre do começo da tabela de efeitos e ignora o índice em 0x6E (`CResSpell::GetCastingEffect`). O efeito novo entra depois dos que já estão lá, e os índices das habilidades sobem 1 (é o que o `ADD_SPELL_CFEFFECT` faz).

## Provado em partida (29/12/2026, `_prova-classes`, `ferramentas/provar_brilho.py`)
- Os dois brilhos aparecem juntos e no mesmo lugar; o da escola não muda. Vale para desenho nosso e do jogo, com tempo em segundos (0) ou em tiques (10).
- Desenho: `ferramentas/brilho_elemental.py` faz o elemento nascer da forma do brilho da escola; serve às oito escolas.

## Os vinte elementos (29/12/2026)
A tabela com as 1.674 magias e poderes é `docs/ELEMENTO-DAS-MAGIAS.md` (`ferramentas/elemento_da_magia.py`): primeiro o que os efeitos fazem, depois o nome, depois a referência da escola; 410 foram lidas e decididas uma a uma (`DECIDIDO`, no programa). Mesmo título, mesmo elemento. Referência quando nada diz o elemento: necromancia = morte, alteração = mudança, encantamento = mente, abjuração = escudo, ilusão = miragem, invocação = portal, evocação = força, adivinhação = visão; na evocação e na invocação de sacerdote, sagrado, porque o poder vem da divindade.

Desenhos em `ferramentas/desenhos_elementais.py` (o fogo, em `brilho_elemental.py`), todos nossos, feitos por programa a partir da forma do brilho da escola. Cada um tem movimento próprio e fecha a volta em 12 quadros: frio (agulhas que crescem, flocos e névoa que desce), raio (descargas que saltam), ácido (escorre e pinga), veneno (bolhas sobem da fumaça e estouram), água (ondas abrem no chão, gotas saltam), pedra (lascas claras giram em volta; cor quase cinza, porque o motor soma a luz e o marrom virava brasa), vento (fitas em espiral), raiz (gavinhas crescem e enrolam), sagrado (fachos do alto), morte (véus puxados para dentro), vida (duas fitas sobem trançadas), mente (espiral que fecha), portal (boca oval que gira), tempo (mostrador e ponteiro), miragem (cópias coloridas do próprio brilho), visão (olho que varre), escudo (casca de placas), força (setas para o centro), mudança (o contorno se desprende em ondas). A saga usa 101 pares; folha em `~/Jogos/_fotos-provas/p343/cem-pares.png`.

## O componente 2320
`ferramentas/brilho_das_magias.py montar` gera tudo do jogo como ele está na hora (desenhos, projéteis e o `.tph`), e `conferir` prova depois: um só brilho por magia, o par certo, a duração da escola, os índices das habilidades inteiros. Entra depois de tudo que cria ou copia magia.

## Falta
- Conjuração acelerada, interrompida, por roteiro, por item e por criatura; a opção de desligar o brilho.
- P344: as animações das próprias magias, comparadas com as do Icewind Dale.
