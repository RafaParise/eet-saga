# Animações das magias (P343 e P344)

A fala inteira está em `memoria/FALAS.md` (P343, P344): a animação da escola fica, misturada ao elemento ou à cor da magia; as animações das magias são refeitas com base no Icewind Dale.

## O que o motor faz ao conjurar (lido no executável, `CGameSprite::ApplyCastingEffect`, 29/12/2026)
1. **Campo 0x22 da magia (um número só):** 9 a 16 = brilho da escola (projéteis 0x6E a 0x75, `cgnecrom` a `cgdivina`) mais o som da conjuração; 17 a 34 = só faíscas coloridas; qualquer outro número = nada. Não aceita desenho novo por número.
2. **Efeitos de conjuração da magia (0x6E e 0x70):** aplicados no conjurador logo depois, no começo da conjuração. É por aqui que entra o elemento: efeito 140, parâmetro 2 = 0, parâmetro 1 = número do projétil nosso + 1. Desenha **por cima**, sem tirar o da escola. O WeiDU tem função pronta (`ADD_SPELL_CFEFFECT`).
3. **Duração:** a do brilho da escola é o tempo de conjurar x 10 + 4 tiques (15 tiques = 1 s). O nosso usa o modo de tempo 10 (tiques) com a mesma conta. O brilho acaba por contador próprio, com a sequência final do desenho.
4. **O desenho:** `.bam` de 3 sequências (abre, repete, fecha), somando luz (o preto some). Projétil: cópia do `cginvoca.pro` com o nome do `.bam` em 0x104.
5. 833 magias da saga já têm efeito de conjuração (321, 146, 171...): acrescentar, nunca substituir.

## A provar em partida
- Os dois brilhos aparecem juntos, no mesmo lugar e com o mesmo fim; magia lançada por roteiro, por item e por criatura; conjuração acelerada (o nosso pode sobrar um pouco); a opção de desligar o brilho.
