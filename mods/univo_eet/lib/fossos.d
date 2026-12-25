// P5 e P6: mais uma resposta ao Najim nos tres pontos em que ele oferece a saida. As originais (voltar ao menu) ficam como sao.
EXTEND_BOTTOM bpnajim 16 17 19
  IF ~~ THEN REPLY @885 DO ~SetGlobal("BLACK_PITS_VICTORY","GLOBAL",1) SaveGame(0) TextScreen("BPENDA") ClearAllActions() StartCutSceneMode() StartCutScene("UVBPBG1")~ EXIT
END
