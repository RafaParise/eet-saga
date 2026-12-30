# As animações originais dos personagens, uma por uma (P351)

Gerado por `ferramentas/animacoes_originais.py JOGO --ler MEDIDA.json --documento docs/ANIMACOES-ORIGINAIS.md`. Cada quadro de cada direção foi medido por programa: arquivo ou ciclo que falta, quadro em que a figura some, salta ou encolhe. Arma e elmo são comparados com o corpo do mesmo quadro, que pode escondê-los.

**800 corpos de personagem, 688 desenhos de arma, escudo e elmo, 0 caso(s) sem explicação.** Nenhuma animação original foi trocada ou removida.

## Notas

1. corpo trazido do Icewind Dale 2 em formato de arquivo único: parado, andar, dano e queda moram todos no G1, conferidos ali (290 casos)
2. corpo próprio do Drizzt: só usa os golpes das duas cimitarras e nunca atira; o G1 dele também é arquivo único (23 casos)
3. corpo de personagem de história, de arquivo único, que nunca atira (12 casos)
4. DEFEITO do arquivo original, consertado pelo componente 2480: faltavam 2 ciclos no meio do último gesto de conjurar, e o elmo (ou o monge) apontava para outro lado (43 casos)
5. o ciclo que falta é o da última direção, que nos corpos antigos mora no arquivo A1E e está lá (5 casos)
6. monstro, não corpo de personagem: tem tabela de movimentos própria, e o ciclo que some é o desaparecer dele (59 casos)
7. olhado em 30/12/2026: a queda do mago, que se dobra no chão e cai para trás; o meio da figura vai e volta, o desenho está certo (42 casos)
8. olhado em 30/12/2026: a capa do mago abre com o golpe e volta; o corpo está no lugar (16 casos)
9. olhado em 30/12/2026: capacete e arma acompanham a cabeça e o braço de quem leva o golpe ou cai; na queda há um quadro em que a cabeça fica atrás do corpo (119 casos)
10. olhado em 30/12/2026: ao deitar e levantar, a cabeça passa por trás do ombro (4 casos)
11. olhado em 30/12/2026: o chapéu ou elmo acompanha quem se ajoelha ao conjurar (9 casos)
12. ciclos a mais, no fim do arquivo, que vieram do Icewind Dale 2 e o jogo não toca; os que ele toca estão completos (2 casos)

## Movimentos somados

O motor só tem estes movimentos; os novos são sequências montadas com quadros do próprio corpo, sem tocar nos arquivos originais:

- 15 ofícios (abrir fechadura, desarmar, furtar, esconder-se, cantar, soprar, expulsar mortos-vivos e os demais): `docs/ACOES-E-MOVIMENTOS.md`;
- gestos de conjurar por escola e o uso de poção, pergaminho e varinha: `docs/GESTOS.md`;
- arma guardada nas costas e na cintura: componente 2380.

## Corpo por corpo

| Corpo | parado, andar, levar golpe, cair, deitar e levantar | golpes com arma na mão | golpes com duas armas e de mão vazia | conjurar | atirar com arco | atirar com besta | atirar com funda | andar nas direções do meio |
|---|---|---|---|---|---|---|---|---|
| CDFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFW3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDFW4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMW3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CDMW4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFW3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEFW4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CEMW3 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| CEMW4 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| CHFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFM1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFW3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHFW4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMM1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CHMW3 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| CHMW4 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| CIFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CIMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| CMNK1 | certo | certo | não tem | certo, com nota 4 | certo | certo | não tem | certo |
| CSHD | certo | certo | não tem | certo | certo | certo | não tem | certo |
| DEMB1 | certo, com nota 3 | certo | certo | certo | certo, com nota 3 | certo, com nota 3 | certo, com nota 3 | não tem |
| QDFC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFR1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFR2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFS1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFS2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFS3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDFS4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMR1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMR2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMS1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMS2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMS3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QDMS4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFR1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFR2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFS1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFS2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFS3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEFS4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMR1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMR2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMS1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMS2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMS3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QEMS4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFR1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFR2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFS1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFS2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFS3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGFS4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMR1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMR2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMS1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMS2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMS3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QGMS4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFR1 | certo | certo, com nota 5 | não tem | certo | certo | certo | não tem | certo |
| QHFR2 | certo | certo, com nota 5 | não tem | certo | certo | certo | não tem | certo |
| QHFS1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFS2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFS3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHFS4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMR1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMR2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMS1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMS2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMS3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QHMS4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIFC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIFC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIFC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIFC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIFF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIFF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIFF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIFF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIFR1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIFR2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIMC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIMC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIMC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIMC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIMF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIMF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIMF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIMF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIMR1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QIMR2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFR1 | certo | certo, com nota 5 | não tem | certo | certo | certo | não tem | certo |
| QOFR2 | certo | certo, com nota 5 | não tem | certo | certo | certo | não tem | certo |
| QOFS1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFS2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFS3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOFS4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMC1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMC2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMC3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMC4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMR1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMR2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMS1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMS2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMS3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| QOMS4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| UDRZ1 | certo, com nota 2 | certo, com nota 2 | certo, com nota 2 | certo, com nota 2 | certo, com nota 2 | certo, com nota 2 | certo, com nota 2 | certo |
| VA2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VA2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VA2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VA2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VA3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VA3W2 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VA3W3 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VA3W4 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VA4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VA4W2 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VA4W3 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VA4W4 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VB2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VB2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VB2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VB2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VB3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VB3W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VB3W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VB3W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VB4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VB4W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VB4W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VB4W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VC2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VC2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VC2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VC2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VC3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VC3W2 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VC3W3 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VC3W4 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VC4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VC4W2 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VC4W3 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VC4W4 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VD2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VD2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VD2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VD2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VD3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VD3W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VD3W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VD3W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VD4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VD4W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VD4W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VD4W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE3W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE3W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE3W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE4W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE4W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VE4W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF3W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF3W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF3W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF4W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF4W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VF4W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI3W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI3W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI3W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI4W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI4W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VI4W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ3W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ3W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ3W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ4W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ4W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VJ4W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VK2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VK2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VK2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VK2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VK3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VK3W2 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VK3W3 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VK3W4 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VK4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VK4W2 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VK4W3 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VK4W4 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| VL2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VL2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VL2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VL2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VL3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VL3W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VL3W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VL3W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VL4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VL4W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VL4W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VL4W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VS2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VS2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VS2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VS2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VS3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VS3W2 | certo, com nota 7 | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| VS3W3 | certo, com nota 7 | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| VS3W4 | certo, com nota 7 | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| VS4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VS4W2 | certo, com nota 7 | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| VS4W3 | certo, com nota 7 | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| VS4W4 | certo, com nota 7 | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| VT2W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VT2W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VT2W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VT2W4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VT3W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VT3W2 | certo | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| VT3W3 | certo | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| VT3W4 | certo | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| VT4W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| VT4W2 | certo | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| VT4W3 | certo | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| VT4W4 | certo | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| WDF21 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDF22 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDF23 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDF24 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDF31 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDF32 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDF33 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDF34 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDF41 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDF42 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDF43 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDF44 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM21 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM22 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM23 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM24 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM31 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM32 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM33 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM34 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM41 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM42 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM43 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WDM44 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF21 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF22 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF23 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF24 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF31 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF32 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF33 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF34 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF41 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF42 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF43 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEF44 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM21 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM22 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM23 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM24 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM31 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM32 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM33 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM34 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM41 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM42 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM43 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WEM44 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF21 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF22 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF23 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF24 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF31 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF32 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF33 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF34 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF41 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF42 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF43 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGF44 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM21 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM22 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM23 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM24 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM31 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM32 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM33 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM34 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM41 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM42 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM43 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WGM44 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF21 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF22 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF23 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF24 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF31 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF32 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF33 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF34 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF41 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF42 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF43 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHF44 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM21 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM22 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM23 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM24 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM31 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM32 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM33 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM34 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM41 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM42 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM43 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WHM44 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF21 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF22 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF23 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF24 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF31 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF32 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF33 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF34 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF41 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF42 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF43 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOF44 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM21 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM22 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM23 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM24 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM31 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM32 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM33 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM34 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM41 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM42 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM43 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| WOM44 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| XHFF1 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| XHFF2 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| XHFF3 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| XHFF4 | certo | certo | não tem | certo | certo | certo | não tem | certo |
| Y01B1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y01B2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y01B3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y01B4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y02B1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y02B2 | certo | certo | certo | certo, com nota 12 | certo | certo | certo | não tem |
| Y02B3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y02B4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y03B1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y03B2 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y03B3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y03B4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y04B1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y04B2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y04B3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y04B4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y05B1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y05B2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y05B3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y05B4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y06B1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y06B2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y06B3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y06B4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y07W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y07W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y07W3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y07W4 | certo, com nota 1; certo, com nota 12 | certo | certo | certo | certo | certo | certo | não tem |
| Y08W1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y08W2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| Y08W3 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| Y08W4 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| Y09W1 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y09W2 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y09W3 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y09W4 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y10W1 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y10W2 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y10W3 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y10W4 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y11B1 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y11B2 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y11B3 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y11B4 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y12B1 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y12B2 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y12B3 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y12B4 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y13B1 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y13B2 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y13B3 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y13B4 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y14B1 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y14B2 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y14B3 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y14B4 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y15B1 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y15B2 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y15B3 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y15B4 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y16B1 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y16B2 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y16B3 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| Y16B4 | certo, com nota 1 | certo | certo | certo | certo | certo | certo | não tem |
| ZBFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZBMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZEFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZEFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZEFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZEFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZEFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZEMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZEMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZEMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZEMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZEMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFW3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGFW4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMW3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZGMW4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFW3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHFW4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZHMW3 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| ZHMW4 | certo, com nota 7 | certo | certo | certo | certo | certo | certo | não tem |
| ZKFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZKMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMFW3 | certo | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| ZMFW4 | certo | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| ZMMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMMW1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMMW2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZMMW3 | certo, com nota 7 | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| ZMMW4 | certo, com nota 7 | certo, com nota 8 | certo | certo | certo | certo | certo | não tem |
| ZNFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZNMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZOMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZRFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZRFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZRFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZRFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZRFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZRMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZRMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZRMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZRMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZRMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZSMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUFB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUFB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUFB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUFC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUFF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUFT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUFT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUFT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUFT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUMB1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUMB2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUMB3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUMC4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUMF4 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUMT1 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUMT2 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUMT3 | certo | certo | certo | certo | certo | certo | certo | não tem |
| ZUMT4 | certo | certo | certo | certo | certo | certo | certo | não tem |
