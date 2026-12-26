# Quantas criaturas o motor põe em cada ponto de surgimento (P240)

Lido no próprio executável em 26/12/2026 (`CGameSpawning::DoAIUpdate`, `::Spawn`, `::GetDifficulty`, `::GetMaximum`). Quem confere em jogo: `ferramentas/provar_encontros.py`.

## Quantas
- **verba = base × soma dos níveis da equipe ÷ 100** (parte inteira). Base = campo 0x76 do ponto. A soma é de TODOS os da equipe; quem tem duas classes entra com a média delas.
- **criaturas = verba ÷ poder da criatura** (parte inteira), nunca menos de 1, nunca mais que o máximo do ponto (0x84). Poder = campo 0x18 da ficha (.cre).
- Sorteia-se UMA criatura da lista e repete-se ela. Com o bit 0x40 do modo (0x7a), cada uma é sorteada de novo. Se a sorteada não cabe na verba, sai uma só da primeira da lista.
- Com o bit 0x08, a verba e o máximo mudam com a dificuldade do jogo. Os pontos da BG2800 e da BG2700 não o usam.
- **Os convidados não entram na soma**: ela percorre só os retratos da equipe.

Exemplo: seis de nível 1, base 200 = verba 12 = 3 gibberlings (poder 4) ou 1 lobo (poder 7). Com base 1, sai sempre UMA criatura até a soma dos níveis passar de 200 × o poder dela.

## Quando
Todas estas ao mesmo tempo: ponto ligado; hora do dia permitida (0x88); o ponto **fora da vista** da equipe; alguém a menos de 800 passos (o eixo vertical vale 4/3), e aqui **convidado serve**.
A chance (0x8c de dia, 0x8e de noite) é sorteada uma vez a cada N segundos (0x78, que é 6 nos pontos da BG2800 e da BG2700), não uma vez por visita: quem anda devagar por perto encontra mais, quem passa reto pode não encontrar nada.
Depois de disparar, o intervalo cresce uma vez e meia. Com o bit 0x01, o ponto não volta.

## O que serve para o P240
- Mexer só no máximo não adianta com nível baixo: quem segura é a verba. Mexer só na base não adianta com nível alto: quem segura é o máximo.
- Base para ter N criaturas de poder P com soma de níveis S: `teto(100 × N × P ÷ S)`. Para 6 gibberlings contra seis de nível 1: 400.
- A equipe de uma pessoa já recebe menos sem fazer nada: a soma dela é menor.
- Contar os 2 convidados o motor não faz: ou a base sobe em proporção (8/6), ou um roteiro põe os que faltam.
