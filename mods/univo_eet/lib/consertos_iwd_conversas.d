// consertos_iwd_conversas.d - consertos de conversa do EE Fixpack que o conversor do Icewind Dale nao traz (P174; univo-core, 26/12/2026)
// Conferido estado por estado na saga (conversas_iwd.py). As areas ja estao com o nome da saga (ID9200, ID1100). O texto @174001 esta em consertos_iwd_conversas.tra. Instalar DEPOIS do iwd1_eet e das conversas dos companheiros, uma vez so.

// Baldemar (Bosque Desolado): olhava uma variavel que ninguem marca; as perguntas sobre o acampamento nunca apareciam
REPLACE_TRIGGER_TEXT dbaldemr ~"Know_Barb_Camp"~ ~"ID9200_revealed"~
ADD_TRANS_ACTION dbaldemr BEGIN 8 END BEGIN 1 END ~SetGlobal("Know_Threat","GLOBAL",2)~
ADD_TRANS_ACTION dbaldemr BEGIN 4 END BEGIN 0 1 END ~SetGlobal("cd_asked_baldemar_camp","GLOBAL",1)~
ALTER_TRANS dbaldemr BEGIN 7 END BEGIN 1 END BEGIN TRIGGER ~Global("cd_asked_baldemar_camp","GLOBAL",1)~ END
ALTER_TRANS dbaldemr BEGIN 8 END BEGIN 0 END BEGIN TRIGGER ~Global("cd_asked_baldemar_camp","GLOBAL",1)~ END
ADD_TRANS_ACTION dbaldemr BEGIN 9 END BEGIN 0 1 END ~SetGlobal("cd_asked_baldemar_camp","GLOBAL",2)~

// Edion e o Contato com Outro Plano: as perguntas sobre Hjollder e os barbaros sumiam um passo antes da hora
REPLACE_TRIGGER_TEXT dedion ~GlobalLT("Hjollder_Quest","GLOBAL",4)~ ~GlobalLT("Hjollder_Quest","GLOBAL",5)~
REPLACE_TRIGGER_TEXT dplanar ~GlobalLT("Hjollder_Quest","GLOBAL",4)~ ~GlobalLT("Hjollder_Quest","GLOBAL",5)~
// o espirito sumia no meio da resposta; e a pergunta do espelho so depois de chegar a Easthaven
ALTER_TRANS dplanar BEGIN 21 31 32 END BEGIN 0 END BEGIN ACTION ~~ END
ADD_TRANS_TRIGGER dplanar 57 ~Global("ID1100_Visited","GLOBAL",1)~ DO 7

// Pensamentos Vexatorios pede UM inocente, e a conversa exigia tres
REPLACE_TRIGGER_TEXT dvexing ~GlobalGT("Kill_Innocent","GLOBAL",2)~ ~GlobalGT("Kill_Innocent","GLOBAL",0)~

// Hjollder mostrava a Escuridao Fria no mapa tambem para quem recusa
ALTER_TRANS dhjollde BEGIN 53 END BEGIN 2 3 END BEGIN ACTION ~~ END

// Tarnelm: todas as saidas desta fala eram de vilao ou voltavam a conversa
EXTEND_BOTTOM dtarnelm 4 IF ~~ THEN REPLY @174001 EXIT END

// Ghereg: o paladino nao recebia a resposta dele
ALTER_TRANS dogre BEGIN 1 END BEGIN 4 END BEGIN TRIGGER ~OR(2) Class(LastTalkedToBy,RANGER_ALL) Class(LastTalkedToBy,PALADIN_ALL) !Kit(LastTalkedToBy,Blackguard)~ END
ALTER_TRANS dogre BEGIN 2 END BEGIN 2 END BEGIN TRIGGER ~OR(2) Class(LastTalkedToBy,RANGER_ALL) Class(LastTalkedToBy,PALADIN_ALL) !Kit(LastTalkedToBy,Blackguard)~ END

// Denaini: matar os sacerdotes antes de falar com ela encerrava a conversa sem o premio (SLINGED e a experiencia)
ALTER_TRANS ddenaini BEGIN 12 END BEGIN 2 END BEGIN EPILOGUE ~GOTO 19~ END

// Valesti: oferecer ajuda na segunda conversa nao abria a missao do arboreto
ADD_TRANS_ACTION dvalesti BEGIN 8 END BEGIN 1 END ~SetGlobal("ArborQuestGiveN","GLOBAL",1)~

// Davin: num dos tres caminhos Congelado valia a experiencia do nivel 10, e nos outros a do 12
REPLACE_ACTION_TEXT ddavin ~AddXP2DA("ID1EX10H")~ ~AddXP2DA("ID1EX12H")~

// Harald lembra que ja contou a historia dele
ADD_TRANS_ACTION dharald BEGIN 10 END BEGIN 0 END ~SetGlobal("Harald_Story","GLOBAL",1)~

// duas falas que outra, de peso maior, escondia
SET_WEIGHT dcapvil 20 #999
