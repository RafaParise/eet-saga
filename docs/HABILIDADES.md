# P96: habilidades de classe e kit contra os jogos originais (a12, 24/12/2026)
Lido em `~/Jogos/_leitura-24dez`, sem abrir jogo e sem escrever lá. Tabela completa: `HABILIDADES-TABELA.md`. Rodar de novo na versão final:
`python3 habilidades_originais.py JOGO --md HABILIDADES-TABELA.md` (2 s; sai 1 se houver diferença sem motivo escrito em `habilidades-motivos.json`).

**Não fecha o P96.** Cobre os cinco jogos na cópia de leitura; o pedido vale para a versão final, e os kits do IWD2 têm o que aplicar (seção abaixo).

## DEFEITO (1, atinge PALADIN, CAVALIER, INQUISITOR e UNDEAD_HUNTER)
**Proteção contra o Mal (`spcl213`) dura 7200 s.** Medido nos `.bif` originais: BG1 60 s, BG2 60 s, toque em 1 criatura, um uso ganho por nível.
- IWD1: é OUTRO arquivo (`spcl212`), 1440 s fixos (24 turnos, uma forma só, não cresce por nível), só em si mesmo, um uso no nível 1.
- Quem fez: IWDification 100, linha 756 do `setup-iwdification.tp2` (`duration_high = 7200`), por cima do poder do BG. A saga ficou com os usos do BG e uma duração que nenhum jogo tem.
- Proposta (corrigida depois da pergunta do eet; a 1ª versão dizia 1440): voltar `spcl213.spl` a 60 s e alvo toque (1 no cabeçalho; hoje 5). O texto na tela já está certo. Não apliquei nada.

## DECISÃO do Rafael
- Druida: o IWDification 70 tirava lobo, urso-negro e urso-pardo e as resistências dos níveis 18, 21 e 24 ao dar as seis formas do IWD1. Isso NÃO era decisão do Rafael (ele pediu "sempre mais"): o componente 1380 (26/12) devolve tudo, somado.
  É regra original do IWD1, não do BG. Fica assim ou volta?

## Wyvern e salamandra: foi o EE Fixpack, não o iwd1_eet
- `plywyvrn.itm`: 1d6+2 no BG1 e no BG2, 1d6 logo depois do Fixpack. `plysala.itm`: 1d8+3 no BG1 e no BG2, 1d8 logo depois do Fixpack.
- O `iwd1_eet` não tocou nenhum dos dois (cópias de antes do WeiDU). NÃO achei no Fixpack o motivo escrito: falta decidir se o bônus volta.

## O que está certo
- Fora esses casos, toda diferença tem motivo: conserto do Fixpack (duração do Golpe Atordoante, chances que somavam 101%), marcador do SCS ou regra do IWD1.
- Canções: as seis do IWD1 têm os mesmos bônus; Espadachim, Bufão e Escaldo mantêm a própria e, desde 25/12 (componente 1100, decisão do Rafael), aprendem também as seis; um poder a mais devolve a própria.

## Kits do IWD2: os poderes da saga não são os do IWD2
Tabela com original, conversão e motivo: `KITS-IWD2-TABELA.md`. Conferir: `python3 kits_iwd2.py JOGO --md KITS-IWD2-TABELA.md` (2 s; sai 1 enquanto faltar).
O IWD2_EET trouxe o nome dos kits e inventou os poderes. O original está nas tabelas `CLABCL01` a `09` do IWD2, todos 1 vez por dia desde o nível 1.
Proposta, pela regra do Rafael (número do original; sem desvantagem inventada; só acrescentar). Não apliquei nada:
1. **13 poderes a acrescentar** em 8 clérigos. São 9 magias novas (Toque da Dor também pede o item), Identificar e 3 bônus fixos. "Resistência de Ilmater" já existe com
   outro número (`ilmendu`: dobra os PV e +2 nos testes): o nome fica com o +6 de Constituição do original. A `ilmendu` também é do Paladino de Ilmater e do Monge dos Quebrados:
   lá é acréscimo do mod; renomear, não apagar.
2. **9 desvantagens a tirar**: expulsar mortos-vivos volta a Selûne, Oghma, Bane e Paladino de Helm (tirar `AP_SPCL235`); Imposição de Mãos ao Paladino de Mystra; 2 pontos em espada
   de duas mãos ao Paladino de Ilmater; Golpe Atordoante, a cura própria do nível 7 e Palma Vibrante ao Monge dos Quebrados.
3. **4 alinhamentos a abrir**: Oghma NB e NM, Bane LN, Mask N. Os que a saga aceita a mais ficam.
4. **Magias de domínio** (`LISTDOMN`): 9 clérigos, 9 níveis, duas magias por nível, uma por dia à escolha. A saga dá 5 das 162. Equivalente: um poder por nível que abre o menu das duas
   (efeito 214). Os níveis 8 e 9 não existem para sacerdote na 2ª edição: dar nos níveis 15 e 17 de clérigo, como no IWD2.
   21 dessas linhas dependem de magia ainda por criar (P93).
- **Não se converte** (motivo na tabela): machado de Tempus, CD de Bane, multiclasse das ordens. Ficam para P89 e P90: Luta às Cegas e as perícias de Bane e Oghma.
- **Duração**: no arquivo do IWD2 é um número fixo, mesmo quando o texto diz "por nível"; as magias comuns dele são iguais nisso. Vale o texto. [Provável] que a conta esteja no executável.
- **Wiki**: não achei página da Fandom para os clérigos do IWD2 (a "Cleric" de lá só tem os do IWD1). Conferência: https://pbg.bgforge.net/iwd2/character/classes/priests/cleric/index.html
- Os kits que também são do BG2 ou do IWD1 (Talos, Helm, Lathander, Tempus, Lua Negra) mantêm as desvantagens de lá, que são originais.

## REMENDO PRONTO (itens 1, 2 e 3): `kits_iwd2.tph`, provado em miniatura; falta aplicar e ver em jogo
- Prova: `python3 provar_kits_iwd2.py JOGO` (~20 s; `--textos` mostra as descrições). WeiDU de verdade numa cópia temporária: poder, perda e alinhamento em 0, nenhum poder antigo
  perdido, reinstala igual, desinstala devolvendo tudo. `kits_iwd2.py JOGO` é o portão depois de aplicar (hoje ainda sai 1: domínios).
- Aplicar: componente novo do `univo_eet`, depois do 760. `python3 provar_kits_iwd2.py --icones univo_eet/lib/icones_kits` tira do IWD2 dele os 9 ícones que a saga não tem; no componente,
  `OUTER_SPRINT uvk_icones ~univo_eet/lib/icones_kits~` e `INCLUDE` do tph. Se o `corrigir_textos.py` mexer nas mesmas descrições, ele roda depois.
- Além dos três itens: clérigo de Mask volta a poder ser duplo com guerreiro, mago e patrulheiro (o mod só deixava ladrão, o IWD2 não proíbe); o poder antigo passa a se chamar
  Favor de Ilmater, o nome que as descrições já usavam; as descrições perdem as desvantagens que saíram e três que já não eram verdade.
- **Identificar não é a magia copiada**: o motor só procura a `SPWI110` memorizada na lista de mago (lido no executável). Virou +200 de Conhecimento por 1 turno: abrir a descrição identifica.
- Personagem pronto (.chr) RECEBE os poderes do nível 1 ao ser importado num jogo novo (visto em 24/12 com a Astrid, kit de Helm). Quem já está num save em andamento: não conferido.
- VER EM JOGO: criar um clérigo de Ilmater e um de Oghma; Toque da Dor some depois de acertar uma vez; Identificar abre um objeto; ícone de estado no retrato; ficha com o texto novo.
- Efeito 214 (menu de escolha, para os domínios): [Certo] que funciona como poder inato: o `SPCL621` (Invocar Animal Espiritual) original é assim.

## Falta para o P96
- Magias de domínio (item 4), num segundo remendo. Antes: ler no executável com que nível o clérigo lança magia de MAGO pelo menu (`CGameSprite::GetCasterLevel`).
- Poderes de alto nível (HLA) e o dano das armas mágicas das formas: o programa compara magia e tabela, não item.
- Rodar na versão final. Páginas da wiki conferidas uma a uma pelo site; as formas de druida e as canções apontam para a página geral.

## Cuidados
- WeiDU: `SOURCE_SIZE` não acompanha `INSERT_BYTES` (usar `BUFFER_LENGTH`); regexp ignora maiúsculas (usar `CASE_SENSITIVE`); `$` é fim de linha; texto igual é reaproveitado, então
  `STRING_SET` num texto antigo muda também o novo de mesmo nome. `Leitor.ler` devolve vazio, não `None`, para arquivo que falta.
- O original sai só dos `.bif`: a pasta do BG1 tem 138 mods no override.
- Mesmo nome não é mesmo poder: o `SPCL212` do IWD1 é outro. O programa compara conteúdo.
- `rastro_mods.py JOGO ARQUIVO.EXT` diz quais mods tocaram qualquer arquivo, na ordem (lê as cópias de antes do WeiDU).
