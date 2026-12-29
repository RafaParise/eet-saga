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

## Falta
- A tabela com 100% das magias e poderes: escola x elemento, cor ou referência (morte, sagrado, portal, água...), com a origem de cada escolha.
- Os outros elementos no gerador (frio, eletricidade, ácido, sagrado, morte, água, terra, ar, mente...), cada um com movimento próprio, não só cor.
- Conjuração acelerada, interrompida, por roteiro, por item e por criatura; a opção de desligar o brilho.
- P344: as animações das próprias magias, comparadas com as do Icewind Dale.
