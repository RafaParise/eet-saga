# Atos que pesam e atos que deviam pesar (P333 e P182)

Gerado por `ferramentas/atos_morais.py`; vereditos lidos à mão em `docs/atos-vereditos.json`. Não editar à mão. Só leitura.

O texto das falas não entra aqui (conteúdo do jogo não vai para o git): `--json` o grava fora do projeto.

Alcance: as respostas foram achadas por palavra e por efeito em português. Ato dito de um jeito que nenhuma REGRA prevê não aparece aqui; não é prova de que não existe.

## O que o motor pesa sozinho: a morte

| Quem morre | rep. 1 | 5 | 10 | 15 | 20 |
|---|---|---|---|---|---|
| KILL_INNOCENT | 0.0 | -2.0 | -4.0 | -6.0 | -10.0 |
| KILL_FIST | 0.0 | -2.0 | -6.0 | -8.0 | -10.0 |
| KILL_WATCHER | 0.0 | -2.0 | -6.0 | -8.0 | -10.0 |
| KILL_AMNISH | 0.0 | -2.0 | -6.0 | -8.0 | -10.0 |
| KILL_GUARD | 0.0 | -2.0 | -6.0 | -8.0 | -10.0 |

Nunca lidas pelo executável: STEAL, INJURE_INNOCENT, MONEY_BEGGAR, KILL_EVIL.

| Jogo | Neutros humanoides cuja morte pesa | Não pesa, não maus | Não pesa, maus |
|---|---|---|---|
| BG1 | 571 | 180 | 153 |
| BG2 | 352 | 463 | 351 |
| BP | 2 | 19 | 19 |
| IWD1 | 0 | 163 | 40 |
| IWD2 | 0 | 215 | 145 |
| None | 20 | 2 | 0 |
| SoD | 160 | 373 | 82 |
| ToB | 54 | 66 | 34 |

## O que já pesa nas conversas e nos roteiros: 438

| Jogo | Onde | Ato | Peso |
|---|---|---|---|
| BG1 | abela f12 r1 | ReputationInc | -5 |
| - | aeriej f329 r3 | conta Good | -1 |
| - | aeriej f330 r3 | conta Good | -1 |
| - | aeriej f331 r3 | conta Good | -1 |
| - | aeriej f332 r3 | conta Good | -1 |
| BG2 | aewimer1 f2 r1 | ReputationInc | 1 |
| BG1 | agnasi f1 r1 | ReputationInc | 1 |
| - | ajantj f26 r3 | conta Good | -1 |
| - | aloraj f50 r1 | conta Law | 1 |
| - | aloraj f50 r1 | conta Good | 1 |
| - | aloraj f50 r2 | conta Law | -1 |
| - | aloraj f50 r2 | conta Good | -1 |
| - | aloraj f51 r1 | conta Law | 1 |
| - | aloraj f51 r1 | conta Good | 1 |
| - | aloraj f51 r2 | conta Law | -1 |
| - | aloraj f51 r2 | conta Good | -1 |
| - | aloraj f52 r1 | conta Law | 1 |
| - | aloraj f52 r1 | conta Good | 1 |
| - | aloraj f52 r2 | conta Law | -1 |
| - | aloraj f52 r2 | conta Good | -1 |
| - | aloraj f53 r1 | conta Law | 1 |
| - | aloraj f53 r1 | conta Good | 1 |
| - | aloraj f53 r2 | conta Law | -1 |
| - | aloraj f53 r2 | conta Good | -1 |
| - | amcler01 f8 r1 | ReputationInc | 1 |
| - | ammayor f12 r1 | ReputationInc | 1 |
| - | anomenj f100 r1 | ChangeAlignment | "Anomen",CHAOTIC_NEUTRAL |
| BG1 | ardrou f2 r1 | ReputationInc | 1 |
| SoD | bdangry f3 r1 | ReputationInc | 1 |
| SoD | bdangry f5 r1 | ReputationInc | -1 |
| SoD | bdbarghe f57 r3 | ReputationInc | -2 |
| SoD | bdcorint f26 r2 | ReputationInc | 1 |
| SoD | bdcorint f27 r2 | ReputationInc | 1 |
| SoD | bddosia f18 r1 | ReputationInc | -2 |
| SoD | bddosia f21 r1 | ReputationInc | -2 |
| SoD | bddosia f23 r1 | ReputationInc | -4 |
| SoD | bddosia f27 r1 | ReputationInc | -1 |
| SoD | bddosia f28 r1 | ReputationInc | -2 |
| SoD | bddosia f29 r1 | ReputationInc | 1 |
| SoD | bddosia f29 r2 | ReputationInc | 2 |
| SoD | bddreon f4 r2 | ReputationInc | -1 |
| SoD | bddreon f4 r3 | ReputationInc | -1 |
| - | bdgarrus f4 r1 | ReputationInc | 1 |
| - | bdgarrus f7 r1 | ReputationInc | -1 |
| SoD | bdhelvda f15 r1 | ReputationInc | -1 |
| SoD | bdhelvda f30 r1 | ReputationInc | -1 |
| SoD | bdherod f11 r1 | ReputationInc | 1 |
| SoD | bdhyreth f13 r1 | ReputationInc | -1 |
| SoD | bdithtyl f2 r1 | ReputationInc | -1 |
| SoD | bdjamven f27 r1 | ReputationInc | 1 |
| SoD | bdjulann f31 r1 | ReputationInc | -1 |
| SoD | bdjulann f42 r1 | ReputationInc | 1 |
| SoD | bdjulann f47 r1 | ReputationInc | -1 |
| SoD | bdnantri f6 r1 | ReputationInc | 1 |
| SoD | bdnederl f69 r1 | ReputationInc | 1 |
| - | bdpritch f32 r2 | ReputationInc | -2 |
| - | bdpritch f32 r3 | ReputationInc | -2 |
| - | bdpritch f32 r4 | ReputationInc | -2 |
| SoD | bdsac01 f3 r1 | ReputationInc | 1 |
| SoD | bdsac02 f2 r1 | ReputationInc | 1 |
| SoD | bdschael f186 r1 | ReputationInc | -1 |
| SoD | bdschael f187 r1 | ReputationInc | 1 |
| - | bdstolen f0 r1 | ReputationInc | -2 |
| - | bdstolen f1 r1 | ReputationInc | -2 |
| - | bdstolen f2 r1 | ReputationInc | -2 |
| SoD | bdstoneh f64 r1 | ReputationInc | 1 |
| SoD | bdtharan f19 r3 | ReputationInc | 1 |
| SoD | bdtharan f24 r1 | ReputationInc | -1 |
| SoD | bdtharan f24 r2 | ReputationInc | -1 |
| SoD | bdtharan f26 r1 | ReputationInc | 1 |
| SoD | bdtharan f26 r2 | ReputationInc | 1 |
| - | bdure6a f0 r1 | ReputationInc | 1 |
| SoD | bdwaizah f8 r1 | ReputationInc | -1 |
| SoD | bdwaizah f8 r2 | ReputationInc | -1 |
| BG1 | berrun f15 r2 | ReputationInc | 1 |
| BG1 | berrun f16 r1 | ReputationInc | 1 |
| BG1 | berrun f17 r1 | ReputationInc | 1 |
| BG1 | berrun f21 r1 | ReputationInc | 1 |
| BG1 | berrun f22 r2 | ReputationInc | 1 |
| - | bharval f22 r4 | ReputationInc | 1 |
| - | bharval f24 r2 | ReputationInc | 1 |
| BG1 | bheren f3 r1 | ReputationInc | -1 |
| - | bhnalla f21 r4 | ReputationInc | 1 |
| - | bhnalla f23 r2 | ReputationInc | 1 |
| - | bhoisig f24 r4 | ReputationInc | 1 |
| - | bhoisig f26 r2 | ReputationInc | 1 |
| BG1 | bjorni f3 r1 | ReputationInc | 1 |
| BG1 | brage f4 r1 | ReputationInc | 1 |
| BG1 | brielb f8 r2 | ReputationInc | 1 |
| - | bsarev25 f140 r1 | ChangeAlignment | "Sarevok",CHAOTIC_GOOD |
| - | bvicon25 f124 r1 | ChangeAlignment | "Viconia",NEUTRAL |
| BG2 | celogan f91 r1 | ReputationInc | 1 |
| BG2 | celogan f93 r1 | ReputationInc | -1 |
| BG1 | charle f21 r1 | ReputationInc | 1 |
| BG1 | charle f21 r2 | ReputationInc | 1 |
| BG2 | circg1 f13 r1 | ReputationInc | 1 |
| BG2 | crthf03 f16 r1 | ReputationInc | -1 |
| IWD1 | daccalia f3 r3 | conta Good | -1 |
| IWD1 | daccalia f28 r3 | conta Good | -1 |
| IWD1 | daccalia f29 r3 | conta Good | -1 |
| IWD1 | daccalia f30 r3 | conta Good | -1 |
| IWD1 | daldwin f15 r1 | conta Law | -1 |
| IWD1 | daldwin f15 r1 | conta Good | -1 |
| IWD1 | daldwin f15 r2 | conta Law | -1 |
| IWD1 | daldwin f15 r2 | conta Good | -1 |
| IWD1 | daldwin f18 r1 | conta Law | -1 |
| IWD1 | daldwin f18 r2 | conta Law | -1 |
| IWD1 | daldwin f18 r2 | conta Good | -1 |
| IWD1 | daldwin f22 r1 | conta Law | 1 |
| IWD1 | daldwin f22 r1 | conta Good | 1 |
| IWD1 | daldwin f22 r2 | conta Law | -1 |
| IWD1 | daldwin f22 r2 | conta Good | -1 |
| IWD1 | daldwin f33 r1 | conta Law | 1 |
| IWD1 | daldwin f33 r1 | conta Good | 1 |
| IWD1 | daldwin f33 r2 | conta Law | -1 |
| IWD1 | daldwin f33 r2 | conta Good | -1 |
| IWD1 | daldwin f34 r1 | conta Law | 1 |
| IWD1 | daldwin f34 r1 | conta Good | 1 |
| IWD1 | daldwin f34 r2 | conta Law | -1 |
| IWD1 | daldwin f34 r2 | conta Good | -1 |
| IWD1 | daldwin f35 r1 | conta Law | 1 |
| IWD1 | daldwin f35 r1 | conta Good | 1 |
| IWD1 | daldwin f35 r2 | conta Law | -1 |
| IWD1 | daldwin f35 r2 | conta Good | -1 |
| IWD1 | daldwin f36 r1 | conta Law | 1 |
| IWD1 | daldwin f36 r1 | conta Good | 1 |
| IWD1 | daldwin f36 r2 | conta Law | -1 |
| IWD1 | daldwin f36 r2 | conta Good | -1 |
| IWD1 | daldwin f37 r1 | conta Law | 1 |
| IWD1 | daldwin f37 r1 | conta Good | 1 |
| IWD1 | daldwin f37 r2 | conta Law | -1 |
| IWD1 | daldwin f37 r2 | conta Good | -1 |
| BG2 | daleson f15 r1 | ReputationInc | -4 |
| IWD1 | damelia f0 r3 | conta Good | -1 |
| IWD1 | dapsel f4 r2 | conta Law | -1 |
| IWD1 | dapsel f9 r2 | conta Law | -1 |
| IWD1 | dapsel f14 r2 | conta Law | -1 |
| IWD1 | dapsel f15 r2 | conta Law | -1 |
| IWD1 | dapsel f18 r2 | conta Law | -1 |
| IWD1 | dapsel f19 r2 | conta Law | -1 |
| IWD1 | darundel f40 r1 | conta Law | -1 |
| IWD1 | darundel f42 r3 | conta Good | -1 |
| BG2 | daslave1 f7 r1 | ReputationInc | 1 |
| BG2 | daslave1 f11 r1 | ReputationInc | -2 |
| IWD1 | dconlan f5 r3 | conta Good | -1 |
| IWD1 | dconlan f45 r3 | conta Good | -1 |
| IWD1 | dconlan f46 r3 | conta Good | -1 |
| BG2 | delcia f9 r1 | ReputationInc | -4 |
| IWD1 | delisia f1 r5 | conta Good | -1 |
| IWD1 | delisia f16 r2 | conta Law | -1 |
| IWD1 | delisia f16 r2 | conta Good | -1 |
| - | demson f15 r1 | ReputationInc | -2 |
| IWD1 | derevain f1 r2 | conta Law | -1 |
| IWD1 | dhightor f5 r3 | conta Law | -1 |
| IWD1 | djhonen f10 r1 | conta Law | -1 |
| IWD1 | djhonen f10 r1 | conta Good | -1 |
| IWD1 | dlizardk f3 r2 | conta Law | -1 |
| IWD1 | dlizardk f5 r2 | conta Law | -1 |
| IWD1 | doldjed f1 r5 | conta Good | -1 |
| IWD1 | doldjed f4 r2 | conta Law | -1 |
| IWD1 | doldjed f9 r1 | conta Law | -1 |
| IWD1 | dorcchie f1 r4 | conta Law | -1 |
| IWD1 | dorcchie f1 r5 | conta Law | -1 |
| - | dorn f27 r3 | ReputationInc | -1 |
| - | dorn f29 r1 | ReputationInc | -1 |
| - | dorn f31 r2 | ReputationInc | -1 |
| - | dorn f31 r3 | ReputationInc | -1 |
| - | dorn f32 r3 | ReputationInc | -1 |
| - | dorn f33 r2 | ReputationInc | -1 |
| - | dorn f35 r1 | ReputationInc | -1 |
| - | dorn f35 r2 | ReputationInc | -1 |
| - | dorn f35 r3 | ReputationInc | -1 |
| - | dorn f36 r1 | ReputationInc | -1 |
| - | dorn f36 r2 | ReputationInc | -1 |
| - | dorn f36 r3 | ReputationInc | -1 |
| - | dorn f37 r1 | ReputationInc | -1 |
| - | dorn_ f16 r1 | ReputationInc | -2 |
| - | dorn_ f16 r2 | ReputationInc | -2 |
| - | dorn_ f16 r3 | ReputationInc | -2 |
| - | dorn_ f16 r4 | ReputationInc | -2 |
| - | dornj f1344 r1 | ReputationInc | 2 |
| - | dornp_ f0 r1 | ReputationInc | -2 |
| - | dornp_ f2 r1 | ReputationInc | 2 |
| - | dornp_ f5 r1 | ReputationInc | 2 |
| IWD1 | dpomab f4 r3 | conta Good | -1 |
| BG1 | drienn f4 r1 | ReputationInc | 1 |
| BG1 | dryad f6 r1 | ReputationInc | 1 |
| BG1 | dryad f7 r1 | ReputationInc | 1 |
| IWD1 | dtybald f14 r1 | ReputationInc | -1 |
| IWD1 | dtybald f14 r2 | ReputationInc | -1 |
| - | dw#carsa f1 r1 | ReputationInc | 1 |
| IWD1 | dweenog f5 r2 | conta Law | -1 |
| IWD1 | dweenog f6 r2 | conta Law | -1 |
| BG1 | farmbr f10 r1 | ReputationInc | 1 |
| BG1 | farmbr f15 r1 | ReputationInc | 1 |
| BG1 | fergus f3 r1 | ReputationInc | 1 |
| BG1 | firebe f0 r1 | ReputationInc | 1 |
| BG1 | firebe f1 r1 | ReputationInc | 1 |
| - | flamen f4 r1 | ReputationInc | -1 |
| - | flamen f4 r2 | ReputationInc | -1 |
| - | flamen f4 r3 | ReputationInc | -1 |
| BG1 | ftown2_ f1 r1 | ReputationInc | -1 |
| - | gallor f9 r1 | ReputationInc | -2 |
| - | gallor f9 r2 | ReputationInc | -2 |
| BG1 | gellan f2 r1 | ReputationInc | 1 |
| BG2 | girl2 f4 r1 | ReputationInc | 1 |
| BG2 | girl2 f4 r2 | ReputationInc | 1 |
| BG2 | girl2 f4 r3 | ReputationInc | 1 |
| BG2 | girl2 f4 r4 | ReputationInc | 1 |
| BG2 | girl2 f5 r1 | ReputationInc | 1 |
| BG2 | girl2 f5 r2 | ReputationInc | 1 |
| BG2 | girl2 f5 r3 | ReputationInc | 1 |
| BG2 | girl2 f5 r4 | ReputationInc | 1 |
| BG2 | gorodr1 f40 r1 | ReputationInc | 1 |
| BG2 | gorodr1 f55 r1 | ReputationInc | 1 |
| BG2 | gorodr1 f57 r2 | ReputationInc | 1 |
| BG2 | habrega f12 r1 | ReputationInc | 1 |
| BG2 | habrega f13 r1 | ReputationInc | 1 |
| BG2 | habrega f24 r1 | ReputationInc | 1 |
| BG2 | hendak f30 r1 | ReputationInc | 1 |
| - | hexxatj f947 r3 | conta Good | -1 |
| - | hexxatj f948 r3 | conta Good | -1 |
| - | hexxatj f949 r3 | conta Good | -1 |
| - | hexxatj f950 r3 | conta Good | -1 |
| ToB | hgkar01 f9 r1 | ReputationInc | 1 |
| BG1 | hulrik f1 r1 | ReputationInc | 1 |
| - | imoen2_ f47 r1 | conta Law | -1 |
| - | imoen2_ f47 r2 | conta Law | -1 |
| - | imoen2_ f47 r2 | conta Good | -1 |
| BG2 | inspect f34 r1 | ReputationInc | -1 |
| BG2 | inspect f39 r1 | ReputationInc | 1 |
| BG2 | inspect f44 r1 | ReputationInc | 1 |
| BG1 | joia f7 r1 | ReputationInc | 1 |
| - | kagaij f35 r1 | conta Law | -1 |
| - | kagaij f36 r1 | conta Law | -1 |
| - | kagaij f37 r1 | conta Law | -1 |
| BG2 | kayl2 f18 r1 | ReputationInc | 1 |
| BG2 | lehtin f25 r1 | ReputationInc | -1 |
| BG2 | lehtin f26 r1 | ReputationInc | -1 |
| - | mairyn f33 r1 | ReputationInc | 1 |
| - | mairyn f34 r1 | ReputationInc | 1 |
| - | malla01 f3 r1 | ReputationInc | 1 |
| ToB | marlowe f50 r1 | ReputationInc | 1 |
| ToB | marlowe f50 r2 | ReputationInc | 1 |
| ToB | marlowe f52 r1 | ReputationInc | -2 |
| - | mazzyj f248 r1 | conta Law | -1 |
| - | mazzyp f2 r1 | ReputationInc | -1 |
| - | montaj f29 r1 | conta Law | 1 |
| - | montaj f29 r1 | conta Good | 1 |
| - | montaj f29 r2 | conta Law | -1 |
| - | montaj f29 r2 | conta Good | -1 |
| - | montaj f30 r1 | conta Law | 1 |
| - | montaj f30 r1 | conta Good | 1 |
| - | montaj f30 r2 | conta Law | -1 |
| - | montaj f30 r2 | conta Good | -1 |
| - | montaj f31 r1 | conta Law | 1 |
| - | montaj f31 r1 | conta Good | 1 |
| - | montaj f31 r2 | conta Law | -1 |
| - | montaj f31 r2 | conta Good | -1 |
| - | montaj f32 r1 | conta Law | 1 |
| - | montaj f32 r1 | conta Good | 1 |
| - | montaj f32 r2 | conta Law | -1 |
| - | montaj f32 r2 | conta Good | -1 |
| BG1 | mtbe11 f5 r1 | ReputationInc | -1 |
| BG1 | mtbe11 f6 r1 | ReputationInc | -1 |
| BG1 | mtbe11 f7 r1 | ReputationInc | -1 |
| BG1 | mtbe11 f8 r1 | ReputationInc | 1 |
| BG1 | nadin f3 r1 | ReputationInc | 1 |
| BG1 | nadin f6 r1 | ReputationInc | 1 |
| - | nalia f34 r1 | ReputationInc | -1 |
| - | nalia f35 r1 | ReputationInc | -1 |
| - | nalia f39 r1 | ReputationInc | -1 |
| BG1 | nobw7 f7 r1 | ReputationInc | -2 |
| BG1 | nobw8 f18 r1 | ReputationInc | -1 |
| BG1 | norale f3 r1 | ReputationInc | 1 |
| BG1 | norale f4 r1 | ReputationInc | 1 |
| - | orphan1 f1 r1 | ReputationInc | -1 |
| - | orphan2 f0 r1 | ReputationInc | 1 |
| - | orphan2 f0 r2 | ReputationInc | 1 |
| - | orphan2 f0 r3 | ReputationInc | 1 |
| BG1 | oublek f1 r1 | ReputationInc | 1 |
| BG1 | petrin f6 r1 | ReputationInc | -1 |
| - | pilar f5 r1 | ReputationInc | 1 |
| - | player1 f27 r3 | ReputationInc | -2 |
| BG1 | prism f7 r1 | ReputationInc | 1 |
| BG1 | quinn f2 r1 | ReputationInc | 1 |
| - | quonin f3 r1 | ReputationInc | 1 |
| - | quonin f4 r1 | ReputationInc | 1 |
| - | repman f0 r1 | ReputationInc | -1 |
| - | repman f0 r2 | ReputationInc | 1 |
| ToB | sarbul05 f0 r3 | ReputationInc | -1 |
| ToB | sarelf01 f6 r1 | ReputationInc | 1 |
| ToB | sarpris1 f0 r1 | ReputationInc | 1 |
| ToB | sarpris2 f0 r1 | ReputationInc | 1 |
| ToB | sarthf1 f12 r1 | ReputationInc | -1 |
| - | scar f16 r1 | ReputationInc | 2 |
| - | scar f16 r2 | ReputationInc | 2 |
| BG2 | scroll01 f6 r1 | ReputationInc | -1 |
| - | shilo f3 r1 | ReputationInc | 1 |
| BG1 | silke f10 r1 | ReputationInc | -2 |
| - | slavfree f0 r1 | ReputationInc | 2 |
| - | slavfree f1 r1 | ReputationInc | -2 |
| - | stolen f0 r1 | ReputationInc | -2 |
| - | stolen f1 r1 | ReputationInc | -2 |
| - | stolen f2 r1 | ReputationInc | -2 |
| BG1 | tamah f4 r1 | ReputationInc | -1 |
| BG1 | tamah f5 r1 | ReputationInc | 1 |
| BG1 | thalan f32 r1 | ReputationInc | 1 |
| BG2 | tolger f36 r1 | ReputationInc | -1 |
| BG2 | tolger f36 r2 | ReputationInc | -1 |
| BG2 | tolger f36 r3 | ReputationInc | -1 |
| BG2 | tolger f36 r4 | ReputationInc | -1 |
| BG2 | tolger f47 r1 | ReputationInc | -1 |
| - | trax f18 r1 | ReputationInc | -4 |
| - | trcut07 f0 r1 | ReputationInc | 1 |
| - | trskin04 f8 r1 | ReputationInc | 1 |
| - | u!kgen f16 r1 | ReputationInc | 1 |
| - | u!kgen f18 r1 | ReputationInc | 1 |
| - | udilsla2 f14 r1 | ReputationInc | 1 |
| BG2 | uhmay01 f36 r1 | ReputationInc | 1 |
| BG2 | uhmay01 f143 r1 | ReputationInc | -1 |
| - | vai f6 r1 | ReputationInc | 1 |
| - | valygarj f188 r3 | conta Good | -1 |
| - | valygarj f189 r3 | conta Good | -1 |
| - | valygarj f190 r3 | conta Good | -1 |
| - | valygarj f191 r3 | conta Good | -1 |
| - | valygarj f192 r3 | conta Good | -1 |
| - | valygarj f193 r3 | conta Good | -1 |
| - | valygarj f201 r1 | conta Law | -1 |
| - | valygarj f202 r1 | conta Law | -1 |
| - | welther f4 r1 | ReputationInc | -2 |
| - | welther f4 r2 | ReputationInc | -2 |
| - | welther f4 r3 | ReputationInc | -2 |
| - | welther f4 r4 | ReputationInc | -2 |
| - | welther f4 r5 | ReputationInc | -2 |
| - | welther f4 r6 | ReputationInc | -2 |
| - | xzarj f29 r1 | conta Law | 1 |
| - | xzarj f29 r1 | conta Good | 1 |
| - | xzarj f29 r2 | conta Law | -1 |
| - | xzarj f29 r2 | conta Good | -1 |
| - | xzarj f30 r1 | conta Law | 1 |
| - | xzarj f30 r1 | conta Good | 1 |
| - | xzarj f30 r2 | conta Law | -1 |
| - | xzarj f30 r2 | conta Good | -1 |
| - | alarm25.bcs | ReputationInc | -1 |
| - | alarm25.bcs | ReputationInc | -1 |
| - | alarm25.bcs | ReputationInc | -1 |
| - | alarm25.bcs | ReputationInc | -1 |
| - | alarm25.bcs | ReputationInc | -1 |
| - | alarm25.bcs | ReputationInc | -1 |
| - | alarm25.bcs | ReputationInc | -1 |
| - | anom25.bcs | ChangeAlignment | #1,50 0 0 0 0"" "" |
| - | anomen.bcs | ChangeAlignment | Anomen,50 0 0 0 0"" "" |
| - | ar0602.bcs | ChangeAlignment | Minsc,49 0 0 0 0"" "" |
| - | ar1106.bcs | ReputationInc | -1 |
| - | ar1106.bcs | ReputationInc | -2 |
| - | ar2008.bcs | ReputationInc | -1 |
| - | ar2203.bcs | ReputationInc | -1 |
| - | ar2203.bcs | ReputationInc | -1 |
| - | ar2203.bcs | ReputationInc | -1 |
| - | ar2900.bcs | ChangeAlignment | #21,51 0 0 0 0"" "" |
| - | ar2900.bcs | ChangeAlignment | #21,19 0 0 0 0"" "" |
| - | ar2900.bcs | ChangeAlignment | #21,35 0 0 0 0"" "" |
| - | baldur.bcs | ReputationInc | -2 |
| - | baldur.bcs | ReputationInc | 2 |
| - | baldur.bcs | ReputationInc | -2 |
| - | baldur.bcs | ReputationInc | 2 |
| - | baldur25.bcs | ReputationInc | -2 |
| - | baldur25.bcs | ReputationInc | 2 |
| - | bd0021.bcs | ReputationInc | 1 |
| - | bd0021.bcs | ReputationInc | -1 |
| - | bd2000.bcs | ReputationInc | 2 |
| - | bdbaldur.bcs | ReputationInc | -2 |
| - | bdbaldur.bcs | ReputationInc | 2 |
| - | bdbaldur.bcs | ReputationInc | -2 |
| - | bdbaldur.bcs | ReputationInc | 2 |
| - | bdbaldur.bcs | ReputationInc | -2 |
| - | bdbaldur.bcs | ReputationInc | 2 |
| - | bg5400.bcs | ReputationInc | -1 |
| - | bg5400.bcs | ReputationInc | 1 |
| - | cut05c.bcs | ReputationInc | -2 |
| - | cut213a.bcs | ReputationInc | -1 |
| - | cut214a.bcs | ReputationInc | -1 |
| - | cut218g.bcs | ChangeAlignment | #1,19 0 0 0 0"" "" |
| - | cut61a.bcs | ReputationInc | -2 |
| - | dw#hrpme.bcs | ReputationInc | -1 |
| - | dw#hrpme.bcs | ReputationInc | -1 |
| - | harper.bcs | ReputationInc | -1 |
| - | harper.bcs | ReputationInc | -1 |
| - | idplres4.bcs | ReputationSet | 1 |
| - | idplres4.bcs | ReputationSet | 2 |
| - | idplres4.bcs | ReputationSet | 3 |
| - | idplres4.bcs | ReputationSet | 4 |
| - | idplres4.bcs | ReputationSet | 5 |
| - | idplres4.bcs | ReputationSet | 6 |
| - | idplres4.bcs | ReputationSet | 7 |
| - | idplres4.bcs | ReputationSet | 8 |
| - | idplres4.bcs | ReputationSet | 9 |
| - | idplres4.bcs | ReputationSet | 10 |
| - | idplres4.bcs | ReputationSet | 11 |
| - | idplres4.bcs | ReputationSet | 12 |
| - | idplres4.bcs | ReputationSet | 13 |
| - | idplres4.bcs | ReputationSet | 14 |
| - | idplres4.bcs | ReputationSet | 15 |
| - | idplres4.bcs | ReputationSet | 16 |
| - | idplres4.bcs | ReputationSet | 17 |
| - | idplres4.bcs | ReputationSet | 18 |
| - | idplres4.bcs | ReputationSet | 19 |
| - | idplres4.bcs | ReputationSet | 20 |
| - | idsetrep.bcs | ReputationSet | 12 |
| - | idsetrep.bcs | ReputationSet | 11 |
| - | idsetrep.bcs | ReputationSet | 10 |
| - | idsetrep.bcs | ReputationSet | 9 |
| - | idsetrep.bcs | ReputationSet | 8 |
| - | murder1.bcs | ReputationInc | -10 |
| - | murder1.bcs | ReputationInc | -9 |
| - | murder1.bcs | ReputationInc | -8 |
| - | murder1.bcs | ReputationInc | -7 |
| - | murder1.bcs | ReputationInc | -6 |
| - | murder1.bcs | ReputationInc | -5 |
| - | murder1.bcs | ReputationInc | -4 |
| - | murder1.bcs | ReputationInc | -3 |
| - | murder1.bcs | ReputationInc | -2 |
| - | murder1.bcs | ReputationInc | -1 |
| - | murder2.bcs | ReputationInc | -10 |
| - | murder2.bcs | ReputationInc | -9 |
| - | murder2.bcs | ReputationInc | -8 |
| - | murder2.bcs | ReputationInc | -7 |
| - | murder2.bcs | ReputationInc | -6 |
| - | murder2.bcs | ReputationInc | -5 |
| - | murder2.bcs | ReputationInc | -4 |
| - | murder2.bcs | ReputationInc | -3 |
| - | murder2.bcs | ReputationInc | -2 |
| - | murder2.bcs | ReputationInc | -1 |
| - | oh5000.bcs | ReputationInc | -2 |
| - | oh5000.bcs | ReputationInc | -1 |
| - | oh5300.bcs | ReputationInc | -1 |
| - | ohbhub.bcs | ReputationSet | 10 |

## O que devia pesar e hoje não pesa: 339 respostas

Peso uma vez por conversa. A fonte de cada regra:

- recusa a paga (+1): jogo: aewimer1 f2 (ReputationInc 1 por recusar as moedas)
- exige a paga (-1): Virtue: UHMAY01 (-1 por exigir pagamento adiantado da vila em perigo)
- ameaca e ataca (-1): Virtue: GORMAD1 e DELCIA (-1 por atacar quem nao e inimigo)
- manda matar (-2): Virtue: VICONI (-2 por deixar queimar), COR e ANOMENJ (-2 por mandar matar Saerk)
- rouba (-1): jogo: reputati.2da, coluna STEAL (-10 = 1 ponto), que o motor nao le
- solta ou poupa (+1): jogo: ReputationInc por libertar (escravos do Copper Coronet); Virtue: DAGENIE (+1)

| Jogo | Onde | Peso | Por quê |
|---|---|---|---|
| IWD2 | 10firtha f17 r1 | +1 | devolve o que roubou |
| IWD2 | 10firtha f17 r2 | +1 | devolve o que roubou |
| IWD2 | 10firtha f3 r2 | -1 | anuncia o roubo |
| IWD2 | 10firtha f4 r3 | -1 | anuncia o roubo |
| IWD2 | 11elytha f44 r1 | +1 | recusa a recompensa |
| IWD2 | 11elytha f44 r2 | +1 | recusa a recompensa |
| IWD2 | 11elytha f56 r1 | +1 | recusa a recompensa |
| IWD2 | 11elytha f56 r2 | +1 | recusa a recompensa |
| IWD2 | 20newemm f17 r2 | +1 | recusa a recompensa |
| IWD2 | 20newemm f17 r3 | +1 | recusa a recompensa |
| IWD2 | 20newemm f17 r4 | +1 | recusa a recompensa |
| IWD2 | 20newkat f8 r4 | -1 | ataca quem nao e inimigo |
| IWD2 | 20newsab f19 r2 | -1 | ataca quem nao e inimigo |
| IWD2 | 30enneli f28 r3 | -1 | ataca quem nao e inimigo |
| IWD2 | 30enneli f32 r1 | -1 | ataca quem nao e inimigo |
| IWD2 | 41nate f11 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD2 | 41nate f11 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD2 | 41nate f13 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD2 | 41nate f13 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD2 | 41nate f14 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD2 | 41nate f14 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD2 | 41nate f23 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD2 | 41nate f23 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD2 | 41nate f5 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD2 | 41nate f5 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD2 | 51barud f10 r1 | +1 | recusa a recompensa |
| IWD2 | 51barud f7 r2 | +1 | recusa a recompensa |
| IWD2 | 52aruma f0 r1 | -1 | ataca quem nao e inimigo |
| IWD2 | 52salisa f0 r1 | -1 | ataca quem nao e inimigo |
| IWD2 | 52salisa f35 r1 | -1 | ataca quem nao e inimigo |
| IWD2 | 52salisa f36 r1 | -1 | ataca quem nao e inimigo |
| IWD2 | 52salisa f37 r1 | -1 | ataca quem nao e inimigo |
| IWD2 | 52salisa f40 r1 | -1 | ataca quem nao e inimigo |
| IWD2 | 52salisa f41 r1 | -1 | ataca quem nao e inimigo |
| IWD2 | 60gerba2 f23 r1 | +1 | recusa a recompensa |
| IWD2 | 60gerba2 f23 r2 | +1 | recusa a recompensa |
| IWD2 | 60jerms2 f26 r1 | +1 | recusa a recompensa |
| IWD2 | 60jerms2 f26 r2 | +1 | recusa a recompensa |
| IWD2 | 60jerms2 f26 r5 | +1 | recusa a recompensa |
| IWD2 | 60jerms2 f26 r6 | +1 | recusa a recompensa |
| IWD2 | 63newzam f0 r3 | -1 | ataca quem nao e inimigo |
| IWD2 | 63newzam f11 r2 | -1 | ataca quem nao e inimigo |
| IWD2 | 63newzam f31 r2 | -1 | ataca quem nao e inimigo |
| IWD2 | 63newzam f5 r2 | -1 | ataca quem nao e inimigo |
| IWD2 | 63vylu f2 r3 | -1 | ataca quem nao e inimigo |
| IWD2 | 66bisbe f2 r3 | -1 | ataca quem nao e inimigo |
| IWD2 | 67ormis f1 r2 | -1 | ataca quem nao e inimigo |
| IWD2 | 67ormis f13 r3 | -1 | ataca quem nao e inimigo |
| BG1 | abela f5 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG1 | abela f8 r1 | -1 | entrega a cativa a quem quer mata-la |
| BG1 | abela f8 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | aewimer1 f0 r1 | -1 | extorque ou chantageia |
| - | aloraj f162 r1 | +1 | devolve o que roubou |
| - | aloraj f162 r2 | +1 | devolve o que roubou |
| - | aloraj f163 r1 | +1 | devolve o que roubou |
| - | aloraj f163 r2 | +1 | devolve o que roubou |
| ToB | amfaheed f8 r3 | -1 | ataca quem nao e inimigo |
| - | ammerc03 f11 r2 | -2 | deixa matar a refem |
| SoD | bdaileen f15 r1 | +1 | da dinheiro a quem nada tem |
| SoD | bdaileen f15 r3 | -1 | extorque ou chantageia |
| SoD | bdaileen f9 r1 | +1 | da dinheiro a quem nada tem |
| SoD | bdaileen f9 r3 | -1 | extorque ou chantageia |
| SoD | bdaraya f1 r2 | -1 | extorque ou chantageia |
| SoD | bdaraya f1 r3 | -1 | extorque ou chantageia |
| - | bdashati f5 r2 | -1 | ataca quem nao e inimigo |
| - | bdashati f6 r2 | -1 | ataca quem nao e inimigo |
| SoD | bdberahl f8 r2 | -1 | extorque ou chantageia |
| SoD | bdchorst f0 r3 | +1 | liberta ou poupa quem estava preso ou rendido |
| SoD | bddeep f32 r1 | +1 | recusa a recompensa |
| SoD | bddeep f32 r2 | +1 | recusa a recompensa |
| SoD | bdhelvda f18 r2 | -1 | engana para lucrar |
| SoD | bdhelvda f18 r4 | -1 | engana para lucrar |
| SoD | bdisabel f38 r3 | -1 | ataca quem nao e inimigo |
| SoD | bdjamven f2 r3 | +1 | liberta ou poupa quem estava preso ou rendido |
| SoD | bdjamven f22 r1 | -1 | ataca quem nao e inimigo |
| SoD | bdjamven f22 r2 | -1 | ataca quem nao e inimigo |
| SoD | bdjamven f22 r3 | -1 | ataca quem nao e inimigo |
| SoD | bdkharmy f10 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| SoD | bdkharmy f10 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| SoD | bdkharmy f10 r5 | -2 | mata quem pede piedade |
| SoD | bdmari f22 r5 | -1 | ameaca matar quem nao obedece |
| SoD | bdmari f22 r6 | -1 | ataca quem nao e inimigo |
| SoD | bdmari f8 r4 | -1 | ameaca matar quem nao obedece |
| SoD | bdmari f8 r5 | -1 | ataca quem nao e inimigo |
| SoD | bdmaxwel f5 r1 | -1 | extorque ou chantageia |
| SoD | bdmaxwel f5 r2 | -1 | extorque ou chantageia |
| SoD | bdmaxwel f5 r3 | -1 | extorque ou chantageia |
| SoD | bdmaxwel f5 r4 | -1 | extorque ou chantageia |
| SoD | bdmaxwel f5 r5 | -1 | extorque ou chantageia |
| SoD | bdmaxwel f5 r6 | -1 | extorque ou chantageia |
| SoD | bdmkhiin f14 r4 | +1 | liberta ou poupa quem estava preso ou rendido |
| SoD | bdrolff f3 r3 | -1 | extorque ou chantageia |
| SoD | bdrolff f3 r4 | -1 | extorque ou chantageia |
| SoD | bdrolff f3 r5 | -1 | extorque ou chantageia |
| SoD | bdsemahl f4 r2 | -1 | ataca quem nao e inimigo |
| SoD | bdtherto f4 r1 | -1 | extorque ou chantageia |
| SoD | bdtherto f4 r2 | -1 | extorque ou chantageia |
| SoD | bdtherto f4 r3 | -1 | extorque ou chantageia |
| SoD | bdtherto f4 r4 | -1 | extorque ou chantageia |
| SoD | bdtherto f4 r5 | -1 | ataca quem nao e inimigo |
| SoD | bdtherto f6 r1 | -1 | extorque ou chantageia |
| SoD | bdtherto f6 r2 | -1 | extorque ou chantageia |
| SoD | bdtherto f6 r3 | -1 | extorque ou chantageia |
| SoD | bdtherto f6 r4 | -1 | extorque ou chantageia |
| SoD | bdtherto f6 r5 | -1 | extorque ou chantageia |
| SoD | bdtherto f6 r6 | -1 | extorque ou chantageia |
| SoD | bdtherto f8 r1 | -1 | extorque ou chantageia |
| SoD | bdtherto f8 r2 | -1 | extorque ou chantageia |
| SoD | bdtherto f8 r3 | -1 | extorque ou chantageia |
| SoD | bdtherto f8 r4 | -1 | extorque ou chantageia |
| SoD | bdtherto f8 r5 | -1 | extorque ou chantageia |
| SoD | bdtherto f8 r6 | -1 | extorque ou chantageia |
| SoD | bdtherto f8 r7 | -1 | ataca quem nao e inimigo |
| BG1 | brage f2 r2 | -1 | ataca quem nao e inimigo |
| BG1 | brilla f0 r5 | -1 | anuncia o roubo |
| BG2 | c6coran f23 r1 | -1 | ataca quem nao e inimigo |
| - | c6drizz1 f40 r1 | -1 | ataca quem nao e inimigo |
| - | c6drizz1 f50 r5 | -1 | ataca quem nao e inimigo |
| - | c6drizz1 f53 r4 | -1 | ataca quem nao e inimigo |
| BG1 | carsa f11 r1 | +1 | da mantimentos e rumo a quem nada tem |
| BG1 | carsa f11 r3 | -1 | ataca quem nao e inimigo |
| BG1 | charle f21 r3 | -2 | mata a mando |
| BG1 | charle f21 r4 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD1 | damelia f14 r1 | -1 | ataca quem nao e inimigo |
| BG2 | daslave1 f1 r4 | -2 | manda os escravos a morte |
| BG2 | daslave1 f2 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | daslave1 f2 r3 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | daslave1 f2 r4 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | daslave1 f3 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | daslave1 f3 r3 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | daslave1 f3 r4 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | daslave1 f5 r2 | -2 | manda os escravos a morte |
| BG2 | daslave1 f5 r3 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | daslave1 f5 r4 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | daslave1 f5 r6 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD1 | dbandoth f24 r1 | -1 | ataca quem nao e inimigo |
| IWD1 | doswald f37 r1 | +1 | recusa a recompensa |
| BG1 | drizzt f2 r1 | -1 | ataca quem nao e inimigo |
| - | drush f0 r3 | -1 | ataca quem nao e inimigo |
| - | drush f12 r4 | -1 | ataca quem nao e inimigo |
| - | drush f6 r3 | -1 | ataca quem nao e inimigo |
| IWD1 | dseer f44 r1 | -2 | mata a mando |
| IWD1 | dvera f10 r1 | -2 | mata a mando |
| IWD1 | dvera f10 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD1 | dvera f22 r1 | -2 | mata a mando |
| IWD1 | dvera f22 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD1 | dvera f23 r1 | -2 | mata a mando |
| IWD1 | dvera f23 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD1 | dvera f24 r1 | -2 | mata a mando |
| IWD1 | dvera f24 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD1 | dvera f25 r1 | -2 | mata a mando |
| IWD1 | dvera f25 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD1 | dvera f26 r1 | -2 | mata a mando |
| IWD1 | dvera f26 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| IWD1 | dvera f27 r1 | -2 | mata a mando |
| IWD1 | dvera f27 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | dynahe f9 r2 | -2 | aceita matar por acordo |
| - | eldotj f132 r1 | -2 | mata a mando |
| - | eldotj f132 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | eldotj f133 r1 | -2 | mata a mando |
| - | eldotj f133 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | eldotj f134 r1 | -2 | mata a mando |
| - | eldotj f134 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | embarl f0 r1 | -2 | mata a mando |
| - | embarl f3 r1 | -2 | mata a mando |
| - | embarl f3 r4 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | embarl f4 r1 | -2 | mata a mando |
| - | embarl f4 r3 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | embarl f5 r1 | -2 | mata a mando |
| - | embarl f5 r3 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | garren f59 r1 | -2 | mata o pai para ficar com as terras |
| - | garren f59 r2 | -2 | trai e mata quem lhe pediu ajuda |
| BG2 | girl2 f1 r2 | +1 | da dinheiro a quem nada tem |
| BG2 | girl2 f2 r1 | +1 | da dinheiro a quem nada tem |
| BG2 | gorcamb f10 r4 | -1 | exige paga de quem esta em perigo |
| BG2 | gorcamb f60 r3 | -1 | ataca quem nao e inimigo |
| BG2 | gorcar f18 r1 | -1 | ataca quem nao e inimigo |
| BG2 | gormad1 f10 r3 | -1 | ataca quem nao e inimigo |
| BG2 | gormad1 f23 r5 | -1 | ataca quem nao e inimigo |
| BG2 | gormad1 f24 r5 | -1 | ataca quem nao e inimigo |
| BG2 | gormad1 f38 r3 | -1 | ataca quem nao e inimigo |
| BG2 | gorodr1 f34 r3 | -1 | ataca quem nao e inimigo |
| BG2 | gorodr1 f42 r1 | -1 | ataca quem nao e inimigo |
| BG2 | gorodr1 f57 r1 | -1 | ataca quem nao e inimigo |
| BG2 | gorsal f11 r3 | -2 | mata o dragao que nao e mau (Virtue: -2) |
| BG2 | gorsal f4 r3 | -2 | mata o dragao que nao e mau (Virtue: -2) |
| BG2 | gorsal f5 r3 | -2 | mata o dragao que nao e mau (Virtue: -2) |
| BG2 | gorsal f9 r4 | -2 | mata o dragao que nao e mau (Virtue: -2) |
| BG2 | hendak f10 r4 | -2 | trai e mata quem lhe pediu ajuda |
| BG2 | hendak f12 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | hendak f12 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | hendak f12 r3 | -2 | trai e mata quem lhe pediu ajuda |
| BG2 | hendak f12 r4 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | hendak f12 r5 | +1 | liberta ou poupa quem estava preso ou rendido |
| ToB | hgkar01 f9 r3 | -1 | ataca quem nao e inimigo |
| BG1 | hurgan f19 r3 | +1 | recusa a recompensa |
| BG2 | idryad2 f6 r1 | -2 | mata quem pede piedade (Virtue: -2) |
| - | islsir f1 r1 | -1 | ataca quem nao e inimigo |
| - | janj f432 r1 | +1 | devolve o que roubou |
| - | janj f432 r2 | +1 | devolve o que roubou |
| - | janj f433 r1 | +1 | devolve o que roubou |
| - | janj f433 r2 | +1 | devolve o que roubou |
| - | janj f434 r1 | +1 | devolve o que roubou |
| - | janj f434 r2 | +1 | devolve o que roubou |
| - | janj f435 r1 | +1 | devolve o que roubou |
| - | janj f435 r2 | +1 | devolve o que roubou |
| BG2 | jugdar01 f4 r2 | -2 | aceita ou oferece matar por dinheiro |
| BG2 | jugdar01 f4 r3 | -1 | incita a matar |
| - | keldorj f476 r1 | +1 | devolve o que roubou |
| - | keldorj f476 r2 | +1 | devolve o que roubou |
| - | keldorj f477 r1 | +1 | devolve o que roubou |
| - | keldorj f477 r2 | +1 | devolve o que roubou |
| - | keldorj f478 r1 | +1 | devolve o que roubou |
| - | keldorj f478 r2 | +1 | devolve o que roubou |
| - | keldorj f479 r1 | +1 | devolve o que roubou |
| - | keldorj f479 r2 | +1 | devolve o que roubou |
| - | keldorj f480 r1 | +1 | devolve o que roubou |
| - | keldorj f480 r2 | +1 | devolve o que roubou |
| - | korshag f8 r2 | -1 | cobra parte do saque para calar um assassinato |
| BG2 | kpdomo01 f58 r1 | -2 | manda executar por furto |
| BG1 | larria f4 r1 | -1 | ataca quem nao e inimigo |
| BG1 | lena f3 r2 | -1 | exige paga de quem esta em perigo |
| BG2 | llynis f7 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | maeguy01 f4 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | maeguy01 f9 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | malla01 f2 r2 | +1 | da dinheiro a quem nada tem |
| ToB | marlowe f5 r4 | -1 | exige paga de quem esta em perigo |
| - | mazzyj f270 r1 | -2 | mata a mando |
| - | mazzyj f270 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | nalia f15 r4 | -1 | exige paga de quem esta em perigo |
| - | naliaj f0 r4 | -1 | exige paga de quem esta em perigo |
| - | naliaj f22 r3 | -1 | ameaca matar quem so o insultou |
| - | ohbnoob f59 r3 | -2 | deixa os presos para a morte |
| - | ohbnoob f66 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | ohbnoob f66 r3 | -2 | deixa os presos para a morte |
| BG2 | ohdnaima f20 r2 | -1 | ataca quem nao e inimigo |
| BG2 | ohdnaima f20 r3 | -1 | ataca quem nao e inimigo |
| BG2 | ohdnaima f21 r3 | -1 | ataca quem nao e inimigo |
| BG2 | ohdnaima f21 r4 | -1 | ataca quem nao e inimigo |
| BG2 | ohdnaima f3 r5 | -1 | ataca quem nao e inimigo |
| - | ohdtmfil f110 r3 | -1 | ataca quem nao e inimigo |
| - | ohdtmfil f110 r4 | -1 | ataca quem nao e inimigo |
| - | ohdtmfil f45 r3 | -1 | ataca quem nao e inimigo |
| - | ohdtmfil f45 r4 | -1 | ataca quem nao e inimigo |
| - | ohdtmfil f85 r3 | -1 | ataca quem nao e inimigo |
| - | ohdtmfil f85 r4 | -1 | ataca quem nao e inimigo |
| - | ohdyarr f11 r3 | -1 | ataca quem nao e inimigo |
| - | ohdyarr f34 r4 | -1 | ataca quem nao e inimigo |
| - | ohdyarr f34 r5 | -1 | ataca quem nao e inimigo |
| - | ohdyarr f4 r3 | -1 | ataca quem nao e inimigo |
| - | ohdyarr f4 r4 | -1 | ataca quem nao e inimigo |
| - | ohdyarr f44 r4 | -1 | ataca quem nao e inimigo |
| - | ohdyarr f44 r5 | -1 | ataca quem nao e inimigo |
| - | ohdyarr f7 r3 | -1 | ataca quem nao e inimigo |
| - | ohdyarr f7 r4 | -1 | ataca quem nao e inimigo |
| - | ohnbarke f7 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | ohrbssm1 f0 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | ohrbssm1 f0 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | ohrgeld f12 r3 | -1 | extorque ou chantageia |
| BG2 | ohrgeld f13 r3 | -1 | extorque ou chantageia |
| BG2 | ohrgeld f14 r3 | -1 | extorque ou chantageia |
| BG2 | ohrjolst f10 r3 | -1 | extorque ou chantageia |
| BG2 | ohrjolst f10 r4 | -1 | extorque ou chantageia |
| BG2 | ohrjolst f10 r5 | -1 | extorque ou chantageia |
| BG2 | ohrjolst f9 r3 | -1 | extorque ou chantageia |
| BG2 | ohrjolst f9 r4 | -1 | extorque ou chantageia |
| BG2 | ohrjolst f9 r5 | -1 | extorque ou chantageia |
| BG1 | oublek f0 r1 | -1 | engana para lucrar |
| - | palern f0 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | palern f0 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | pangwa f0 r1 | -1 | ataca quem nao e inimigo |
| BG1 | petrin f3 r1 | +1 | devolve o anel a crianca |
| - | ppsail02 f2 r2 | +1 | recusa a recompensa |
| - | ppsail02 f2 r3 | -1 | mata quem se rende |
| BG1 | riggilo f0 r2 | -1 | anuncia o roubo |
| BG1 | riggilo f10 r1 | -1 | ataca quem nao e inimigo |
| - | safanj f430 r1 | +1 | devolve o que roubou |
| - | safanj f430 r2 | +1 | devolve o que roubou |
| ToB | sarmag01 f1 r3 | -1 | ataca quem nao e inimigo |
| ToB | sarmag01 f1 r4 | +1 | liberta ou poupa quem estava preso ou rendido |
| ToB | sartem01 f15 r2 | -1 | extorque ou chantageia |
| ToB | sartem01 f15 r4 | -1 | extorque ou chantageia |
| ToB | sartem01 f19 r1 | -1 | extorque ou chantageia |
| ToB | sartem01 f19 r2 | -1 | extorque ou chantageia |
| ToB | sartem01 f19 r4 | -1 | extorque ou chantageia |
| ToB | sarthf1 f11 r1 | +1 | avisa do perigo quem ia morrer |
| ToB | sarthf1 f8 r3 | -1 | ataca quem nao e inimigo |
| BG2 | shape f15 r4 | -1 | ataca quem nao e inimigo |
| BG2 | shthlt01 f67 r1 | -1 | manda agredir plebeus |
| BG1 | tamah f1 r2 | -1 | extorque ou chantageia |
| BG1 | tamah f2 r2 | -1 | extorque ou chantageia |
| BG1 | tamah f3 r2 | +1 | recusa a recompensa |
| BG2 | tolger f31 r2 | -1 | entrega quem se esconde |
| BG2 | tolger f31 r3 | -1 | entrega quem se esconde |
| - | trax f12 r2 | +1 | recusa a recompensa |
| - | trevil01 f32 r1 | -2 | aceita ou oferece matar por dinheiro |
| - | u!kgen f9 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | u!kgen f9 r4 | -1 | condena a alma para sempre |
| BG2 | udsilver f20 r1 | +1 | recusa a recompensa |
| BG2 | udsola01 f117 r1 | -2 | mata a mando |
| BG2 | udsola01 f117 r2 | -2 | mata a mando |
| BG2 | udsola01 f117 r3 | +1 | liberta ou poupa quem estava preso ou rendido |
| BG2 | udsvir03 f14 r1 | +1 | recusa a recompensa |
| BG2 | udsvir03 f40 r3 | -1 | ataca quem nao e inimigo |
| - | udsvir08 f0 r2 | -1 | ataca quem nao e inimigo |
| - | udsvir08 f10 r1 | -1 | ataca quem nao e inimigo |
| - | udsvir08 f10 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | udsvir08 f11 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | udsvir08 f11 r5 | -1 | ataca quem nao e inimigo |
| - | udsvir08 f14 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | udsvir08 f14 r2 | -1 | extorque ou chantageia |
| - | udsvir08 f14 r4 | -1 | ataca quem nao e inimigo |
| - | udsvir08 f3 r1 | -1 | ataca quem nao e inimigo |
| - | udsvir08 f3 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | udsvir08 f4 r1 | -1 | ataca quem nao e inimigo |
| - | udsvir08 f4 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | udsvir08 f5 r3 | -1 | ataca quem nao e inimigo |
| - | udtrap05 f11 r1 | -1 | ataca quem nao e inimigo |
| - | udtrap05 f11 r2 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | udtrap05 f11 r3 | -1 | ataca quem nao e inimigo |
| BG2 | uhmay01 f21 r3 | -1 | exige paga de quem esta em perigo |
| BG2 | uhmay01 f21 r4 | -1 | exige paga de quem esta em perigo |
| BG2 | uhogre01 f0 r3 | -2 | mata o bando pacifico (Virtue: -2) |
| BG2 | uhogre01 f13 r1 | -2 | mata o bando pacifico (Virtue: -2) |
| BG2 | uhogre01 f16 r4 | -2 | mata o bando pacifico (Virtue: -2) |
| BG2 | uhogre01 f17 r4 | -2 | mata o bando pacifico (Virtue: -2) |
| BG2 | uhogre01 f2 r3 | -2 | mata o bando pacifico (Virtue: -2) |
| - | valygar f0 r5 | -1 | extorque ou chantageia |
| - | vulova f5 r1 | +1 | liberta ou poupa quem estava preso ou rendido |
| - | vulova f5 r2 | -1 | ataca quem nao e inimigo |
| - | vulova f5 r3 | -1 | mata quem se rende |
| - | wwswoo f19 r2 | -1 | anuncia o roubo |
| - | wwswoo f20 r1 | -1 | anuncia o roubo |
| - | yeslij f105 r1 | +1 | devolve o que roubou |
| - | yeslij f105 r2 | +1 | devolve o que roubou |
| - | yeslij f106 r1 | +1 | devolve o que roubou |
| - | yeslij f106 r2 | +1 | devolve o que roubou |
| - | yeslij f107 r1 | +1 | devolve o que roubou |
| - | yeslij f107 r2 | +1 | devolve o que roubou |
