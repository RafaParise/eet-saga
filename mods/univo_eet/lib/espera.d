// GERADO por ferramentas/gerar_espera.py: nao editar. A fala nao muda; quem se despedia para sempre espera na estalagem.

// Ajantis
REPLACE_TRANS_ACTION ~AJANTJ~ BEGIN 7 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1224,630,S)~

// Coran
REPLACE_TRANS_ACTION ~CORANJ~ BEGIN 5 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1272,666,S)~
REPLACE_TRANS_ACTION ~CORANZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1272,666,S)~

// Edwin (BG1)
REPLACE_TRANS_ACTION ~EDWINJ~ BEGIN 231 235 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1288,618,S)~
REPLACE_TRANS_ACTION ~EDWINZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1288,618,S)~

// Eldoth
REPLACE_TRANS_ACTION ~ELDOTJ~ BEGIN 1 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1176,594,S)~
REPLACE_TRANS_ACTION ~ELDOTJ~ BEGIN 6 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobalTimer("RescueSkie","GLOBAL",7200000) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1176,594,S)~
REPLACE_TRANS_ACTION ~ELDOTJ~ BEGIN 9 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1176,594,S)~
REPLACE_TRANS_ACTION ~ELDOTJ~ BEGIN 9 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",920,642,S))~
REPLACE_TRANS_ACTION ~ELDOTZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1176,594,S)~
REPLACE_TRANS_ACTION ~ELDOTZ~ BEGIN 0 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",920,642,S))~

// Kagain
REPLACE_TRANS_ACTION ~KAGAIJ~ BEGIN 5 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1240,582,S)~
REPLACE_TRANS_ACTION ~KAGAIZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1240,582,S)~

// Kivan
REPLACE_TRANS_ACTION ~KIVANJ~ BEGIN 5 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobalTimer("Kivan","GLOBAL",7200000) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1144,690,S)~
REPLACE_TRANS_ACTION ~KIVANZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1144,690,S)~

// Safana
REPLACE_TRANS_ACTION ~SAFANJ~ BEGIN 3 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobalTimer("SafanaBook","GLOBAL",7200000) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1336,654,S)~
REPLACE_TRANS_ACTION ~SAFANJ~ BEGIN 5 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1336,654,S)~
REPLACE_TRANS_ACTION ~SAFANZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1336,654,S)~

// Yeslick
REPLACE_TRANS_ACTION ~YESLIJ~ BEGIN 3 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1192,726,S)~

// Alora
REPLACE_TRANS_ACTION ~ALORAZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1320,702,S)~

// Branwen
REPLACE_TRANS_ACTION ~BRANWZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1192,546,S)~

// Dynaheir
REPLACE_TRANS_ACTION ~DYNAHE~ BEGIN 28 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1080,642,S)~
REPLACE_TRANS_ACTION ~DYNAHE~ BEGIN 28 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",1080,522,S))~
REPLACE_TRANS_ACTION ~DYNAHZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1080,642,S)~
REPLACE_TRANS_ACTION ~DYNAHZ~ BEGIN 0 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",1080,522,S))~

// Faldorn
REPLACE_TRANS_ACTION ~FALDOZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1128,558,S)~

// Garrick
REPLACE_TRANS_ACTION ~GARRIZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1128,738,S)~

// Imoen (BG1)
REPLACE_TRANS_ACTION ~IMOENZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1384,714,S)~

// Jaheira (BG1)
REPLACE_TRANS_ACTION ~JAHEIZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1144,510,S)~
REPLACE_TRANS_ACTION ~JAHEIZ~ BEGIN 0 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",1064,738,S))~

// Khalid
REPLACE_TRANS_ACTION ~KHALIZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1064,738,S)~
REPLACE_TRANS_ACTION ~KHALIZ~ BEGIN 0 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",1144,510,S))~

// Minsc (BG1)
REPLACE_TRANS_ACTION ~MINSCJ~ BEGIN 287 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1080,522,S)~
REPLACE_TRANS_ACTION ~MINSCJ~ BEGIN 287 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",1080,642,S))~
REPLACE_TRANS_ACTION ~MINSCZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1080,522,S)~
REPLACE_TRANS_ACTION ~MINSCZ~ BEGIN 0 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",1080,642,S))~

// Montaron
REPLACE_TRANS_ACTION ~MONTAJ~ BEGIN 4 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1288,798,S)~
REPLACE_TRANS_ACTION ~MONTAJ~ BEGIN 4 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",888,762,S))~
REPLACE_TRANS_ACTION ~MONTAJ~ BEGIN 6 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobalTimer("Montaron","GLOBAL",7200000) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1288,798,S)~
REPLACE_TRANS_ACTION ~MONTAJ~ BEGIN 6 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",888,762,S))~
REPLACE_TRANS_ACTION ~MONTAZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1288,798,S)~
REPLACE_TRANS_ACTION ~MONTAZ~ BEGIN 0 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",888,762,S))~

// Neera (BG1)
REPLACE_TRANS_ACTION ~NEERAZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1000,582,S)~

// Quayle
REPLACE_TRANS_ACTION ~QUAYLZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1000,714,S)~

// Rasaad (BG1)
REPLACE_TRANS_ACTION ~RASAADZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",1032,486,S)~

// Shar-Teel
REPLACE_TRANS_ACTION ~SHARTZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",952,546,S)~

// Skie
REPLACE_TRANS_ACTION ~SKIEZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",920,642,S)~
REPLACE_TRANS_ACTION ~SKIEZ~ BEGIN 0 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",1176,594,S))~

// Tiax
REPLACE_TRANS_ACTION ~TIAXZ~ BEGIN 0 1 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",952,750,S)~

// Viconia (BG1)
REPLACE_TRANS_ACTION ~VICONZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",984,438,S)~

// Xan
REPLACE_TRANS_ACTION ~XANZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",856,618,S)~

// Xzar
REPLACE_TRANS_ACTION ~XZARZ~ BEGIN 0 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("BG2301",888,762,S)~
REPLACE_TRANS_ACTION ~XZARZ~ BEGIN 0 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("BG2301",1288,798,S))~

// Aerie
REPLACE_TRANS_ACTION ~AERIEJ~ BEGIN 271 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1480,1914,S)~
REPLACE_TRANS_ACTION ~BAERIE~ BEGIN 235 382 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1IncrementGlobal("LoveTalk","LOCALS",1) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1480,1914,S)~
REPLACE_TRANS_ACTION ~BAERIE~ BEGIN 291 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1ActionOverride("HaerDalis",IncrementGlobal("LoveTalk","LOCALS",1)) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1480,1914,S)~
REPLACE_TRANS_ACTION ~BAERIE~ BEGIN 291 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("AR0406",1480,1866,S))~

// Anomen
REPLACE_TRANS_ACTION ~ANOMENJ~ BEGIN 27 31 33 34 256 329 335 392 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1416,1914,S)~
REPLACE_TRANS_ACTION ~ANOMENJ~ BEGIN 325 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("OHD_sexreactions","GLOBAL",2) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1416,1914,S)~
REPLACE_TRANS_ACTION ~BANOMEN~ BEGIN 399 471 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1IncrementGlobal("LoveTalk","LOCALS",1) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1416,1914,S)~
REPLACE_TRANS_ACTION ~BANOMEN~ BEGIN 602 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1416,1914,S)~
REPLACE_TRANS_ACTION ~BANOMEN~ BEGIN 603 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1416,1914,S)~
REPLACE_TRANS_ACTION ~BANOMEN~ BEGIN 603 END BEGIN END ~ActionOverride(\("[^"]+"\),EscapeArea())~ ~ActionOverride(\1,SetGlobal("KickedOut","LOCALS",1)) ActionOverride(\1,SetLeavePartyDialogueFile()) ActionOverride(\1,ChangeAIScript("",DEFAULT)) ActionOverride(\1,EscapeAreaMove("AR0406",1416,1914,S))~

// Haer'Dalis
REPLACE_TRANS_ACTION ~BHAERDA~ BEGIN 120 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1IncrementGlobal("LoveTalk","LOCALS",1) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1480,1866,S)~

// Viconia
REPLACE_TRANS_ACTION ~VICONIJ~ BEGIN 329 468 473 475 495 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1480,1962,S)~
REPLACE_TRANS_ACTION ~BVICONI~ BEGIN 369 476 500 501 506 516 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1IncrementGlobal("LoveTalk","LOCALS",1) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1480,1962,S)~

// Cernd
REPLACE_TRANS_ACTION ~CERNDJ~ BEGIN 111 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1544,1914,S)~

// Dorn
REPLACE_TRANS_ACTION ~DORNJ~ BEGIN 98 339 344 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1416,1866,S)~

// Edwin (BG2)
REPLACE_TRANS_ACTION ~EDWINJ~ BEGIN 43 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1416,1962,S)~

// Jaheira
REPLACE_TRANS_ACTION ~JAHEIRAJ~ BEGIN 592 598 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1544,1866,S)~

// Keldorn
REPLACE_TRANS_ACTION ~KELDORJ~ BEGIN 108 155 308 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1464,2010,S)~

// Korgan
REPLACE_TRANS_ACTION ~KORGANJ~ BEGIN 5 206 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1608,1902,S)~
REPLACE_TRANS_ACTION ~KORGANJ~ BEGIN 192 194 196 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobalTimer("KorganBook","GLOBAL",7200000) SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1608,1902,S)~

// Mazzy
REPLACE_TRANS_ACTION ~MAZZYJ~ BEGIN 150 223 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1352,1938,S)~

// Nalia
REPLACE_TRANS_ACTION ~NALIAJ~ BEGIN 192 193 197 280 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1528,1818,S)~

// Neera
REPLACE_TRANS_ACTION ~NEERAJ~ BEGIN 324 344 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1400,2010,S)~

// Rasaad
REPLACE_TRANS_ACTION ~RASAADJ~ BEGIN 26 231 232 234 530 737 739 752 781 782 783 784 796 893 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1608,1854,S)~

// Valygar
REPLACE_TRANS_ACTION ~VALYGARJ~ BEGIN 62 116 END BEGIN END ~\([^,]\)EscapeArea()~ ~\1SetGlobal("KickedOut","LOCALS",1) SetLeavePartyDialogueFile() ChangeAIScript("",DEFAULT) EscapeAreaMove("AR0406",1336,1986,S)~
