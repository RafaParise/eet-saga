# Animações corrigidas (P105, com P117 e P118)

Cada defeito de movimento achado nos jogos, com o que foi feito ou por que não. Números medidos na cópia em 25/12/2026.

| Defeito achado | Corrigido? | Como, ou por que não | Prova |
|---|---|---|---|
| A flecha não aparece na corda ao mirar: o arco dos jogos comprados é só a vara | sim | componente 1070: flecha da mão que puxa até passar o punho, clara com contorno; na posição em que a mão solta, ela some | `flecha_na_corda.py`: 0 quadro de mira sem flecha; arqueiro nos quatro lados, fotos `p105-lados`. De frente e de lado, o braço cobre parte da haste |
| Arma que não acompanha a mão | sim | nada a mover: nenhum desalinhado sem motivo | `mao_e_arma.py`: 0 em 4.592.289 quadros; os 37 com motivo já são assim nos três jogos comprados (`MAO-E-ARMA.md`) |
| Cada arma usava só parte dos golpes que o motor sabe sortear | sim | componente 995: todo ataque de mão sorteia os três golpes, sem tirar nenhum antigo | `golpes_variados.py` em 0; fotos `p118` |
| A arma sumia na estocada, nos corpos antigos do BG1 | sim | componente 1060: os desenhos que faltavam, gerados dos que existem | fotos `p118b` |
| Escudo invisível em seis corpos de halfling | sim | componente 1060: usa o escudo na altura certa | `cobertura_bonecos.py` em 0 |
| O Chapéu de Mago não aparecia nas raças novas | sim | componente 1080 | `cobertura_bonecos.py` em 0; foto em quatro raças |
| Elmo e bordão do mapa eram outro objeto que o do ícone | sim | componente 1130 | `cor_e_figura.py` em 0; fotos `p121-p129` |
| O corpo escolhido na janela se perdia ao ressuscitar, dissipar ou descansar | sim | componente 3 do `univo_aparencia` | `provar_corpo_fica.py` |
| Asas das demônias (`WINGS01`, `WINGS01B`) sem figura no inventário | não | uma nenhum personagem usa; a outra só vestem demônias, que não abrem o inventário e não a deixam cair | motivos em `cobertura-motivos.json` |
| Arma guardada nas costas ou na cintura; a segunda arma à mostra; bolsa no corpo | não | o motor só desenha a arma da mão. É hipótese a medir, da versão 2 | `BONECOS-DOS-ITENS.md` |
| Mais quadros por movimento (mais fluidez) | não | exigiria redesenhar cada corpo junto com cada arma: é arte nova, da versão 2 (P116) | pedido registrado, fora desta versão |
