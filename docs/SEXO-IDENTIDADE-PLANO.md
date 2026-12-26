# Corpo, tratamento, origem e afinidade na criação de personagem: PLANO (26/12/2026)

**Estado: só leitura feita. Nada editado no jogo nem no mod. Espera o "sim" do Rafael (respostas às 3 perguntas do fim).** Pedido dele: adaptar as ideias aos livros e jogos oficiais, não copiar.

## O que a base tem (medido na `_prova-p198`)
- O motor guarda UM byte de sexo. Dele saem: o tlk (dialog ou dialogF: 8.516 de 306.239 textos diferem), as vozes, os retratos sugeridos, `Gender()` em conversas (103 arquivos perguntam o de Player1) e em 803 roteiros (a maioria do Stratagems), e o texto da ficha, que só conhece 1 e 2.
- GENDER.IDS tem 3 OTHER, 4 NIETHER, 5 BOTH: valor de criatura. Não usar no protagonista: conversa que só prevê homem ou mulher fica sem resposta.
- O corpo do boneco já é independente do sexo: `univo_aparencia/m_uvapar.lua` (`Polymorph`), com fila de entrega (`uvAparEntrega`, `uvAparTick`).
- Tela: `ferramentas/iwd2_criacao.py` genero(), gera `mods/iwd2_ui/menus/CHARGEN_GENDER.menu` (dois botões, `OnGenderSelectButtonClick(1|2)`).
- Efeito 71 (troca de sexo) no jogador: só o BELT05. O resto é SPIN661/SPIN662/SPIN916 (Edwin e o Feitiço de Nether) e SPWM107 (Esquilos, magia selvagem).
- 17 globais `*RomanceActive` (9 do BG2/ToB, 8 do SoD), todos com o valor 3 = encerrado, posto pelas próprias conversas. Faltam ler: mods de romance e quem reage ao 3 como rompimento.

## Fontes
- Sem sexo: cinturão do Dungeon Master's Guide do AD&D, 10% removem todo o sexo [Provável: transcrições, conferir no livro]. Corellon "ora homem, ora mulher, ambos ou nenhum": Deities & Demigods, 1980 [Provável: citado por terceiros].
- Mizhena (SoD, `bdmizhen` 51 a 54): nasceu tida por menino, é mulher, escolheu o nome [Certo: lido no jogo].
- Elminster vira Elmara por Mystra: romance "The Making of a Mage" [Provável].
- Elfo abençoado por Corellon muda ao fim do descanso longo: Mordenkainen's Tome of Foes, 5ª edição, 2018 [Provável]. Só elfo; meio-elfo sem fonte achada.
- Herança de Bhaal deixar sem sexo: NENHUMA fonte achada. Não usar.

## Desenho
1. Byte do motor = TRATAMENTO (masculino ou feminino). Corpo = boneco. Os três eixos ficam em variáveis nossas na ficha (LOCALS: `UVCORPO`, `UVTRATO`, `UVORIGEM`, `UVAFIN`); ausentes = jogo como hoje.
2. Tratamento neutro: a pessoa escolhe qual dos dois textos serve de base; frase nossa sai sem gênero. Reescrever 8.516 textos fica fora.
3. Afinidade só fecha romance (põe 3), nunca abre: a preferência de cada companheiro é da história.
4. Cinturão: enquanto o efeito 71 vale, o corpo guardado conta como trocado; ao tirar, volta.
5. Reconhecimento: Mizhena, quem trata do cinturão e um elfo de Corellon; uma resposta a mais em cada, nenhuma fala original muda.

## Arquivos
Mudam: `ferramentas/iwd2_criacao.py`, `mods/univo_aparencia/m_uvapar.lua`, `mods/univo_eet/univo_eet.tp2` (componente 1670), `mods/univo_eet/tra/pt_br/setup.tra`, `ferramentas/instalar_na_prova.sh`, `ferramentas/provar_final.sh`.
Novos: `mods/univo_eet/lib/identidade.tph`, `identidade.menu`, `m_uviden.lua`, `identidade.baf`, `identidade.d`; `ferramentas/identidade.py` (confere), `test_identidade.py`, `provar_identidade.py`.

## Perguntas a ele
(1) agora ou na versão 2 (P150)? (2) mutável só para elfo? (3) o plano está aprovado?
