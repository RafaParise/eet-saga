// P33: convite, conversa e dispensa da Neera convidada (convidado.tpa)

EXTEND_BOTTOM ~NEERA_~ 8 11
  IF ~NumInPartyGT(5)~ THEN REPLY @781 GOTO uvconvida
END

EXTEND_BOTTOM ~NEERAP_~ 1
  IF ~NumInPartyGT(5) !Global("PARTY_IN_ICEWIND_DALE","GLOBAL",1) GlobalLT("CHAPTER","GLOBAL",8)~ THEN REPLY @781 GOTO uvconvida
END

APPEND ~NEERA_~
  IF ~~ THEN BEGIN uvconvida
    SAY #227748 // a mesma fala, com a voz, de quando ela entra na equipe
    IF ~~ THEN DO ~SetGlobalTimer("NEERATIMER","GLOBAL",ONE_DAY) AddJournalEntry(231609,INFO) SetGlobal("NEERAPARTY","GLOBAL",1) SetGlobal("UVCONVNEERA","GLOBAL",1)
      SetDialogue("NEERAJ") MakeGlobalOverride() ChangeEnemyAlly(Myself,FAMILIAR) AddFamiliar()~ EXIT
  END
END

APPEND ~NEERAP_~
  IF ~~ THEN BEGIN uvconvida
    SAY #228131
    IF ~GlobalGT("NEERA_PLOT","GLOBAL",0)~ THEN DO ~SetGlobal("KickedOut","LOCALS",0) SetGlobal("NEERAPARTY","GLOBAL",1) SetGlobal("UVCONVNEERA","GLOBAL",1)
      ChangeAIScript("NEERA_",OVERRIDE) SetDialogue("NEERAJ") MakeGlobalOverride() ChangeEnemyAlly(Myself,FAMILIAR) AddFamiliar()~ EXIT
    IF ~Global("NEERA_PLOT","GLOBAL",0)~ THEN DO ~SetGlobal("KickedOut","LOCALS",0) SetGlobal("NEERAPARTY","GLOBAL",1) SetGlobal("UVCONVNEERA","GLOBAL",1)
      SetGlobalTimer("NEERATIMER","GLOBAL",ONE_DAY)
      ChangeAIScript("NEERA_",OVERRIDE) SetDialogue("NEERAJ") MakeGlobalOverride() ChangeEnemyAlly(Myself,FAMILIAR) AddFamiliar()~ EXIT
  END
END

// as duas conversas que levam a missao adiante
REPLACE_TRIGGER_TEXT ~NEERAJ~ ~InParty(Myself)\([^A-Za-z]+GlobalTimerExpired("NEERATIMER2?","GLOBAL")\)~ ~OR(2) InParty(Myself) Global("UVCONVNEERA","GLOBAL",1)\1~

APPEND ~NEERAJ~
  IF ~Global("UVCONVNEERA","GLOBAL",1) !InParty(Myself)~ THEN BEGIN uvconversa
    SAY @782
    IF ~NumInPartyLT(6)~ THEN REPLY @783 DO ~SetGlobal("UVCONVNEERA","GLOBAL",0) RemoveFamiliar() ChangeEnemyAlly(Myself,NEUTRAL) JoinParty()~ EXIT
    IF ~~ THEN REPLY @784 DO ~SetGlobal("UVCONVNEERA","GLOBAL",0) SetGlobal("NEERAPARTY","GLOBAL",0) SetGlobal("KickedOut","LOCALS",1)
      RemoveFamiliar() ChangeEnemyAlly(Myself,NEUTRAL) SetDialogue("NEERAP_")~ EXIT
    IF ~Global("EnteredArmInn","GLOBAL",1) !AreaCheck("BG2301") !Global("IslandTravel","GLOBAL",1) !Global("teth","GLOBAL",1) !Global("teth","GLOBAL",2)~ THEN REPLY @785
      DO ~SetGlobal("UVCONVNEERA","GLOBAL",0) SetGlobal("NEERAPARTY","GLOBAL",0) SetGlobal("KickedOut","LOCALS",1)
      RemoveFamiliar() ChangeEnemyAlly(Myself,NEUTRAL) SetDialogue("NEERAP_") EscapeAreaMove("BG2301",750,400,SW)~ EXIT
    IF ~~ THEN REPLY @786 EXIT
  END
END

// as conversas da missao que perguntam por ela (primeiro as positivas: a troca delas nao pode pegar as negadas)
REPLACE_TRIGGER_TEXT ~NEMAGREB~ ~\(^\|[^!]\)InParty("NEERA")~ ~\1OR(2) InParty("NEERA") Global("UVCONVNEERA","GLOBAL",1)~
REPLACE_TRIGGER_TEXT ~NEMAGREB~ ~!InParty("NEERA")~ ~!InParty("NEERA") !Global("UVCONVNEERA","GLOBAL",1)~
REPLACE_TRIGGER_TEXT ~NEMEKLIN~ ~IsValidForPartyDialogue("neera")~ ~OR(2) IsValidForPartyDialogue("NEERA") Global("UVCONVNEERA","GLOBAL",1) OR(2) IsValidForPartyDialogue("NEERA") !StateCheck("NEERA",CD_STATE_NOTVALID)~
REPLACE_TRIGGER_TEXT ~NEADOY~ ~\(^\|[^!]\)IsValidForPartyDialogue("Neera")~ ~\1OR(2) IsValidForPartyDialogue("NEERA") Global("UVCONVNEERA","GLOBAL",1) OR(2) IsValidForPartyDialogue("NEERA") !StateCheck("NEERA",CD_STATE_NOTVALID)~
REPLACE_TRIGGER_TEXT ~NEADOY~ ~!IsValidForPartyDialogue("Neera")~ ~!IsValidForPartyDialogue("NEERA") OR(2) !Global("UVCONVNEERA","GLOBAL",1) StateCheck("NEERA",CD_STATE_NOTVALID)~
