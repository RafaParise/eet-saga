// GERADO por ferramentas/gerar_espera.py --inicial: nao editar. Nenhuma fala muda.

// Dynaheir
REPLACE_TRANS_ACTION ~DYNAHE~ BEGIN 4 23 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1080,642,S)~
REPLACE_TRANS_ACTION ~DYNAHE~ BEGIN 4 23 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1080,642,S)~
REPLACE_TRANS_ACTION ~DYNAHE~ BEGIN 4 23 END BEGIN END ~ActionOverride(\("Minsc"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",1080,522,S))~

// Xan
REPLACE_TRANS_ACTION ~XAN~ BEGIN 3 4 6 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",856,618,S)~
REPLACE_TRANS_ACTION ~XAN~ BEGIN 3 4 6 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",856,618,S)~

// Yeslick
REPLACE_TRANS_ACTION ~YESLIC~ BEGIN 2 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1192,726,S)~
REPLACE_TRANS_ACTION ~YESLIC~ BEGIN 2 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1192,726,S)~

// Viconia (BG1)
REPLACE_TRANS_ACTION ~VICONI_~ BEGIN 2 7 8 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",984,438,S)~
REPLACE_TRANS_ACTION ~VICONI_~ BEGIN 2 7 8 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",984,438,S)~

// Shar-Teel
REPLACE_TRANS_ACTION ~SHARTE~ BEGIN 6 7 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",952,546,S)~
REPLACE_TRANS_ACTION ~SHARTE~ BEGIN 6 7 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",952,546,S)~

// Garrick
REPLACE_TRANS_ACTION ~GARRIC~ BEGIN 3 6 7 12 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1128,738,S)~
REPLACE_TRANS_ACTION ~GARRIC~ BEGIN 3 6 7 12 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1128,738,S)~

// Alora
REPLACE_TRANS_ACTION ~ALORA~ BEGIN 2 5 8 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1320,702,S)~
REPLACE_TRANS_ACTION ~ALORA~ BEGIN 2 5 8 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1320,702,S)~

// Neera (BG1)
REPLACE_TRANS_ACTION ~NEERA_~ BEGIN 15 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1000,582,S)~
REPLACE_TRANS_ACTION ~NEERA_~ BEGIN 15 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1000,582,S)~

// Haer'Dalis
REPLACE_TRANS_ACTION ~HAERDA~ BEGIN 222 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1480,1866,S)~
REPLACE_TRANS_ACTION ~HAERDA~ BEGIN 222 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1480,1866,S)~

// Edwin (BG2)
REPLACE_TRANS_ACTION ~EDWIN~ BEGIN 73 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1416,1962,S)~
REPLACE_TRANS_ACTION ~EDWIN~ BEGIN 73 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1416,1962,S)~

// Jaheira
REPLACE_TRANS_ACTION ~JAHEIRA~ BEGIN 28 29 31 37 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1544,1866,S)~
REPLACE_TRANS_ACTION ~JAHEIRA~ BEGIN 28 29 31 37 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1544,1866,S)~

// Jan
REPLACE_TRANS_ACTION ~JAN~ BEGIN 20 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1336,1830,S)~
REPLACE_TRANS_ACTION ~JAN~ BEGIN 20 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1336,1830,S)~

// Mazzy
REPLACE_TRANS_ACTION ~MAZZY~ BEGIN 52 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1352,1938,S)~
REPLACE_TRANS_ACTION ~MAZZY~ BEGIN 52 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1352,1938,S)~

// Wilson
REPLACE_TRANS_ACTION ~WILSON~ BEGIN 16 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1592,1806,S)~
REPLACE_TRANS_ACTION ~WILSON~ BEGIN 16 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1592,1806,S)~

// moram na estalagem: ficam
REPLACE_TRANS_ACTION ~AJANTI~ BEGIN 3 8 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT)~
REPLACE_TRANS_ACTION ~AJANTI~ BEGIN 3 8 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT)~
REPLACE_TRANS_ACTION ~MINSC~ BEGIN 9 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT)~
REPLACE_TRANS_ACTION ~MINSC~ BEGIN 9 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT)~
REPLACE_TRANS_ACTION ~EDWIN_~ BEGIN 5 6 7 12 23 29 30 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT)~
REPLACE_TRANS_ACTION ~EDWIN_~ BEGIN 5 6 7 12 23 29 30 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT)~
REPLACE_TRANS_ACTION ~CORAN~ BEGIN 17 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT)~
REPLACE_TRANS_ACTION ~CORAN~ BEGIN 17 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT)~
REPLACE_TRANS_ACTION ~ELDOTH~ BEGIN 9 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT)~
REPLACE_TRANS_ACTION ~ELDOTH~ BEGIN 9 END BEGIN END ~^EscapeArea()~ ~SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT)~

// Branwen
REPLACE_TRANS_ACTION ~BRANWE~ BEGIN 1 END BEGIN END ~AddJournalEntry(226889,INFO)~ ~AddJournalEntry(226889,INFO) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1192,546,S)~
