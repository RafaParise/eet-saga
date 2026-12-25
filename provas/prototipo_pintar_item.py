#!/usr/bin/env python3
"""prototipo_pintar_item.py - P127: a pintura presa à PEÇA, provada em jogo na _prova-c (25/12/2026). Duas partidas, uns 2 min: pinta, troca, volta, grava, carrega. Só protótipo: as peças e a cor são fixas; o desenho está em PINTAR-O-ITEM.md."""
import sys,struct; from pathlib import Path
H=Path.home(); sys.path.insert(0,str(H/"Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas"))
import prova_rapida as p, provar_equipe as q, gerar_aparencias as ga
from provar_reforma import eval_
C=H/"Jogos/_prova-c"; D=H/"Jogos/_fotos-provas/prototipo-item"
def ef(op,p1,p2): return struct.pack("<HBBIIBBIBB8sIIiII",op,1,0,p1,p2,1,0,0,100,0,b"",0,0,0,0,0)
def magia(es):
    m=bytearray(ga.magia(2,1)); h=0x72+0x28; struct.pack_into("<H",m,0x72+0x1E,len(es)); return bytes(m[:h])+b"".join(es)
AZUL=122
sys.path.insert(0,str(H/"Projetos/univo-unificado/entregas-eet"))
import cobertura_bonecos as cob, cor_e_figura as cf
_j=cob.Jogo(C,H/"Projetos-locais/Enhanced Edition Trilogy (EET)/ferramentas")
ORIG={r:{k&15:v for k,v in cf.tintas(_j.pega(r,cob.ITM)).items() if k>>4==s} for r,s in (("HELM05",3),("HELM07",3),("SHLD27",2),("SHLD01",2),("SW1H01",1))}
SLOT={"HELM05":3,"HELM07":3,"SHLD27":2,"SHLD01":2,"SW1H01":1}
print("originais",ORIG)
SP={f"UVI{SLOT[r]}{k}{c:02X}":magia([ef(337,SLOT[r]<<4|k,7),ef(7,c,SLOT[r]<<4|k)]) for r,x in ORIG.items() for k,c in x.items()}
SP|={f"UVI{s}Z":magia([ef(337,s<<4|k,7) for k in range(7)]) for s in(1,2,3)}|{f"UVI{s}{k}{AZUL:02X}":magia([ef(337,s<<4|k,7),ef(7,AZUL,s<<4|k)]) for s in(1,2,3) for k in(0,1,2,4,5)}
LUA="uvItOrig = {"+",".join(f"{r}={{"+",".join(f"[{k}]={c}" for k,c in x.items())+"}" for r,x in ORIG.items())+"}\n"+r"""
uvItVisto = {}
function uvItLe(n) return Infinity_GetScriptVarInt(n) or 0 end
function uvItLugares()
  local t = {}
  for k, v in pairs(characters[id].equipment) do
    local r = v.item and v.item.res or ''
    if r ~= '' then
      if k == 'helmet' then t[3] = r elseif k == 'shield' then t[2] = r elseif string.sub(k, 1, 6) == 'weapon' and v.highlight == 3 then t[1] = r end
    end
  end
  return t
end
function uvItConfere(quem)
  if uvItLe('UVITEM') == 0 then return end
  local t = uvItLugares()
  local sig = (t[1] or '') .. '/' .. (t[2] or '') .. '/' .. (t[3] or '') .. '/' .. uvItLe('UVITEM')
  if uvItVisto[id] == sig then return end
  uvItVisto[id] = sig
  uvLog('muda ' .. sig)
  for s = 1, 3 do
    if t[s] and uvItLe('UVI_' .. t[s]) == 0 then
      for k, c in pairs(uvItOrig[t[s]] or {}) do C:Eval('ActionOverride(' .. quem .. ',ApplySpellRES("UVI' .. s .. k .. string.format('%02X', c) .. '",Myself))') end
      C:Eval('ActionOverride(' .. quem .. ',ApplySpellRES("UVI' .. s .. 'Z",Myself))')
    end
    if t[s] and uvItLe('UVI_' .. t[s]) > 0 then
      for _, k in ipairs({0, 1, 2, 4, 5}) do
        local cor = uvItLe('UVI_' .. t[s] .. '_' .. k)
        if cor > 0 then C:Eval('ActionOverride(' .. quem .. ',ApplySpellRES("UVI' .. s .. k .. string.format('%02X', cor - 1) .. '",Myself))') end
      end
    end
  end
end
"""
def a(x): return eval_(f"ActionOverride(Player1,{x})")
def veste(r,l): return (900,a(f'XEquipItem("{r}",Myself,{l},EQUIP)'))
CONF="Infinity_UpdateLuaStats() uvItConfere('Player1')"
VE="uvLog('le ' .. uvItLe('UVITEM') .. ' ' .. uvItLe('UVI_HELM07') .. ' ' .. uvItLe('UVI_HELM07_0'))"
def foto(n): return [(1500,CONF),(2200,f"uvLog('{n}')"),(1200,"")]
pinta=[(150,eval_(f'SetGlobal("{g}","GLOBAL",{v})')) for g,v in [("UVITEM",1)]+[(f"UVI_{r}",1) for r in("HELM07","SHLD01")]+[(f"UVI_{r}_{k}",AZUL+1) for r in("HELM07","SHLD01") for k in(0,1,2,4,5)]]
F1=[(800,"uvLog('comeca')")]+[(700,a(f'GiveItemCreate("{r}",Myself,1,0,0)')) for r in("HELM07","HELM05","SHLD01","SHLD27","SW1H01")]+[veste("SW1H01","SLOT_WEAPON"),veste("HELM07","SLOT_HELMET"),veste("SHLD01","SLOT_SHIELD"),(1200,"Infinity_OnPortraitLClick(0) Infinity_UpdateLuaStats()")]
F1+=foto("original")+pinta+[(500,VE)]+foto("pintado")+[veste("HELM05","SLOT_HELMET"),veste("SHLD27","SLOT_SHIELD")]+foto("outro")+[veste("HELM07","SLOT_HELMET"),veste("SHLD01","SLOT_SHIELD")]+foto("volta")+[veste("HELM05","SLOT_HELMET")]+foto("misto")+[(3500,eval_("SaveGame(1)")),(500,"uvLog('fim')")]
NOMES=("original","pintado","outro","volta","misto")
P=" ".join(f"log:UVREF.{n} espera:0.4 foto:{n} tecla:i espera:1 foto:{n}-inv tecla:i" for n in NOMES)+" "+p.FIM+" saves:save,1"
# cada foto precisa do inventario: folga maior
F1=[(4200,x) if any(x==f"uvLog('{n}')" for n in NOMES) else (ms,x) for ms,x in F1]
ps={C/f"override/{n.lower()}.spl":b for n,b in SP.items()}
try:
    for f,b in ps.items(): f.write_bytes(b)
    r=p.rodar(C,D,{"um":F1},{"um":P},base=H/".cache/eet-prova-volta/base",extra=LUA)
    sv=next(x.parent for x in (D/"um").rglob("BALDUR.gam") if "Grava" in str(x)); import shutil; b2=H/".cache/eet-prova-volta/base-p127"; shutil.rmtree(b2,ignore_errors=True); shutil.copytree(sv,b2)
    F2=[(800,"uvLog('comeca')"),(1200,"Infinity_OnPortraitLClick(0) Infinity_UpdateLuaStats()"),(500,VE),(3500,"uvLog('carregado')")]+[veste("HELM07","SLOT_HELMET"),(1500,CONF),(3500,"uvLog('revestido')"),(500,"uvLog('fim')")]
    r2=p.rodar(C,D,{"dois":F2},{"dois":"log:UVREF.carregado espera:0.4 foto:carregado tecla:i espera:1 foto:carregado-inv tecla:i log:UVREF.revestido espera:0.4 foto:revestido tecla:i espera:1 foto:revestido-inv tecla:i "+p.FIM},base=b2,extra=LUA)
    print("DOIS","\n".join(x[:300] for x in r2["dois"] if not x.startswith("fase ")))
    print("\n".join(x[:300] for x in r["um"] if not x.startswith("fase ")))
finally:
    for f in ps: f.unlink(missing_ok=True)
from PIL import Image
im=Image.new("RGB",(7*330,560))
for i,n in enumerate(NOMES+("carregado","revestido")):
    for j,(suf,corte) in enumerate((("",(500,250,720,430)),("-inv",(540,110,740,340)))):
        f=D/("um" if n in NOMES else "dois")/f"{n}{suf}.png"
        if f.is_file(): im.paste(Image.open(f).convert("RGB").crop(corte).resize((320,270)),(i*330,j*280))
im.save(D/"folha.png")
print("saves",[str(x) for x in (D/"um").rglob("*.gam")][:4], [str(x) for x in (D/"um").rglob("*.GAM")][:4])
