# O mesmo desenho, no passo de cada um, em todos os jogos: componente 2650 (P377)

Feito por `ferramentas/mesmo_corpo.py` sobre `_prova-congelada`; não editar à mão.
Passo = `move_scale`; porte = `ellipse` (o círculo) e `personal_space` (o lugar que ocupa para passar). Corpo próprio = o `.ini` do gêmeo com o passo e o porte do Icewind Dale: muda a aparência, não o passo (EET, 30/12/2026).

| Corpo do Icewind Dale | Desenho | Número | Fichas trocadas | Ficam | Passo | Diferença | Círculo | Espaço |
|---|---|---|---|---|---|---|---|---|
| DRAGON_GREEN_IWD | DRAGON_GREEN | 0x1203, o do gêmeo | 0 | 0 | 12 para 14 | +17% | 72 para 72 | 7 para 13 |
| ELEMENTAL_EARTH_IWD | ELEMENTAL_EARTH | 0x7F6B, próprio | 14 | 0 | 7 para 7 | igual | 36 para 36 | 3 para 3 |
| ELEMENTAL_FIRE_IWD | ELEMENTAL_FIRE | 0x7F6C, próprio | 7 | 0 | 7 para 7 | igual | 36 para 36 | 3 para 3 |
| GIANT_FIRE_IWD | GIANT_FIRE | 0x7F6D, próprio | 2 | 2 | 7 para 7 | igual | 48 para 48 | 3 para 3 |
| GOBLIN_AXE_IWD | GOBLIN_AXE | 0xE400, o do gêmeo | 80 | 0 | 7 para 7 | igual | 16 para 16 | 3 para 3 |
| GOBLIN_BOW_IWD | GOBLIN_BOW | 0xE410, o do gêmeo | 14 | 0 | 7 para 7 | igual | 16 para 16 | 3 para 3 |
| GOBLIN_ELITE_AXE_IWD | GOBLIN_ELITE_AXE | 0xE420, o do gêmeo | 21 | 0 | 7 para 7 | igual | 16 para 16 | 3 para 3 |
| GOBLIN_ELITE_BOW_IWD | GOBLIN_ELITE_BOW | 0xE430, o do gêmeo | 11 | 0 | 7 para 7 | igual | 16 para 16 | 3 para 3 |
| GOLEM_IRON_IWD | GOLEM_IRON | 0x7F04, o do gêmeo | 6 | 0 | 8 para 4 (já com o 2640) | -50% | 24 para 32 | 3 para 5 |
| MARILITH_IWD | MARILITH | 0xE091, próprio | 1 | 0 | 8 para 8 | igual | 16 para 16 | 3 para 3 |
| SAHUAGIN_IWD | SAHUAGIN | 0x7F6E, próprio | 10 | 0 | 8 para 8 | igual | 24 para 24 | 3 para 3 |
| SAHUAGIN_LARGE_IWD | SAHUAGIN_LARGE | 0x7F6F, próprio | 6 | 0 | 8 para 8 | igual | 24 para 24 | 3 para 3 |

**Provado em partida (30/12/2026, `provar_mesmo_corpo.py`):** os seis corpos próprios aparecem e chegam junto do corpo que substituem, na mesma reta. A régua anda em degraus de ~0,6 s: diferença menor que uns 14% não apareceria.

**Golem de ferro, espaço de 3 para 5:** passa a precisar de um vão maior. Não medido: se alguma área do Icewind Dale o põe num lugar estreito demais.

## Fichas que ficam

| Ficha | Nome | Corpo | Motivo |
|---|---|---|---|
| 61dlotha | Rei Lothar | GIANT_FIRE_IWD | o corpo GIANT_FIRE não desenha espada, que ela leva na mão: trocar deixaria a arma invisível (regra da EET, 30/12/2026) |
| 61lothar | Rei Lothar | GIANT_FIRE_IWD | o corpo GIANT_FIRE não desenha espada, que ela leva na mão: trocar deixaria a arma invisível (regra da EET, 30/12/2026) |

## Fichas trocadas

| Corpo novo | Fichas |
|---|---|
| ELEMENTAL_EARTH | 41sear16, 41sear20, 41sear24, 53eaelem, 63eele, 63eele2, cyearthe, eele8013, elemeart, esmerth, uvmear16, uvmear20, uvmear24, uvmlear |
| ELEMENTAL_FIRE | 41sfir16, 41sfir24, 61pyros, 61pyrosd, cyfiree, elemfire, uvmlfir |
| GIANT_FIRE | giantfi2, giantfir |
| GOLEM_IRON | 52golir, 53mgolem, 61goliro, 64igolem, cyirong, golemiro |
| MARILITH | tanarri |
| SAHUAGIN | bdgurgle, rndsawar, sacler, saclerbw, saclersp, saeguard, sawar, sawarbw, sawarsp, xactile |
| SAHUAGIN_LARGE | sagrdm, saking, saprince, sarguard, sarpries, sarunpr |
| GOBLIN_AXE | 00gob, 00sgobln, 00worgra, 00worgrd, 10gob, 10gobc, 10gobd, 10gobf, 10gobh, 10gobsc, 10gobw, 11deadg, 11gob, 11gobs, 12btdd27, 12btdd28, 12btdd29, 12btdd30, 12btdd31, 12btdd32, 12btdd33, 12btdd34, 12btdd35, 12btdd36, 12btdd37, 12btdd38, 12btdd39, 12btdd40, 12btdd41, 12btdd42, 12btdd43, 12btdd44, 12btdd45, 12btdd46, 12btdd47, 12btdd48, 12btdd49, 12btdd50, 12btdd51, 12btdd52, 12btdd53, 12btdd54, 12btdd55, 12btdd56, 12btdd57, 12btdd58, 12btdd59, 12btdd60, 12gob, 12gobd, 30dgob, 30gbwlpr, 30gobded, 30gobhos, 30gobpoh, 30gobpon, 30gobs, 30gobwlp, 30ilquag, 30tequag, 31gobho, 41sgobln, 53gobfod, 64gobapr, 65gobwlp, goblin, goblind, goboaxe, sdgobax1, ss1gob1, ss1gob2, ss1gob3, uvmgobln, uvx459, uvx461, uvy211, uvy233, uvy319, uvy328, weenog |
| GOBLIN_BOW | 00gobar, 10gobar, 10gobard, 10gobarw, 12gobar, 30gobars, goblina, goblinad, gobobow, sdgobbw1, uvx456, uvy212, uvy213, uvy234 |
| GOBLIN_ELITE_AXE | 00gobe, 10rukwu, 10ulek, 11rhaek, 12gobe, 30dekgob, 30dgobe, 30gobes, 30gobhoe, 31gobhoe, gobline, goblinsp, ms2gobe, rkpgobe, sdgobax2, sdgobtrn, uvx391, uvx393, uvy235, uvy241, uvy318 |
| GOBLIN_ELITE_BOW | 00gobare, 30gobaes, gobehq1, goblinea, rkpgobea, sdgobbw2, uvx392, uvy214, uvy238, uvy240, uvy323 |
