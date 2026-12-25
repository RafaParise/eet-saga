// P4: o feitico de distancia vira feitico de tempo por causa do personagem. Maladernoth, o lugar e o bau continuam os do mod.
// Estados do FCIWDELM usados: 17 e 23 perguntam "prontos?" na Barba de Ulgoth, 18 parte; 37 e 38 em Athkatla, 39 parte; 24>25 e 40>41 sao as voltas.
ADD_TRANS_TRIGGER FCIWDELM 17 ~False()~ DO 0
ADD_TRANS_TRIGGER FCIWDELM 23 ~False()~ DO 0
ADD_TRANS_TRIGGER FCIWDELM 37 ~False()~ DO 0
ADD_TRANS_TRIGGER FCIWDELM 38 ~False()~ DO 0
ADD_TRANS_TRIGGER FCIWDELM 24 ~Global("UVTEMPO","GLOBAL",0)~
ADD_TRANS_TRIGGER FCIWDELM 40 ~!GlobalGT("UVTEMPO","GLOBAL",1)~

EXTEND_TOP FCIWDELM 17 23
  IF ~~ THEN REPLY @830 GOTO uvt_ida1
END
EXTEND_TOP FCIWDELM 37 38
  IF ~Global("UVTEMPO","GLOBAL",0)~ THEN REPLY @830 GOTO uvt_ida1
  IF ~GlobalGT("UVTEMPO","GLOBAL",0)~ THEN REPLY @830 GOTO uvt_eco1
END
EXTEND_BOTTOM FCIWDELM 24
  IF ~GlobalGT("UVTEMPO","GLOBAL",0)~ THEN GOTO uvt_volta1
END
EXTEND_BOTTOM FCIWDELM 40
  IF ~GlobalGT("UVTEMPO","GLOBAL",1)~ THEN GOTO uvt_fim1
END

APPEND FCIWDELM
  IF ~~ THEN BEGIN uvt_ida1
    SAY @831
    IF ~~ THEN REPLY @832 GOTO uvt_ida2
    IF ~~ THEN REPLY @833 GOTO uvt_ida2
  END
  IF ~~ THEN BEGIN uvt_ida2
    SAY @834
    = @835
    IF ~~ THEN REPLY @836 GOTO uvt_ida3
    IF ~~ THEN REPLY @837 GOTO uvt_ida3
  END
  IF ~~ THEN BEGIN uvt_ida3
    SAY @838
    IF ~AreaCheck("BG1001")~ THEN DO ~SetGlobal("UVTEMPO","GLOBAL",1) AddJournalEntry(@850,INFO)~ GOTO 18
    IF ~!AreaCheck("BG1001")~ THEN DO ~SetGlobal("UVTEMPO","GLOBAL",2) AddJournalEntry(@850,INFO)~ GOTO 39
  END
  IF ~~ THEN BEGIN uvt_eco1
    SAY @839
    IF ~~ THEN REPLY @840 GOTO uvt_eco2
    IF ~~ THEN REPLY @841 GOTO uvt_eco2
  END
  IF ~~ THEN BEGIN uvt_eco2
    SAY @842
    IF ~~ THEN DO ~SetGlobal("UVTEMPO","GLOBAL",2) AddJournalEntry(@852,INFO)~ GOTO 39
  END
  IF ~~ THEN BEGIN uvt_volta1
    SAY @843
    = @844
    IF ~~ THEN REPLY @845 DO ~AddJournalEntry(@853,INFO)~ GOTO uvt_volta2
    IF ~~ THEN REPLY @846 DO ~AddJournalEntry(@853,INFO)~ GOTO uvt_volta2
  END
  IF ~~ THEN BEGIN uvt_volta2
    SAY @847
    IF ~~ THEN GOTO 25
  END
  IF ~~ THEN BEGIN uvt_fim1
    SAY @848
    IF ~~ THEN REPLY @849 DO ~AddJournalEntry(@854,INFO)~ GOTO 41
  END
END
