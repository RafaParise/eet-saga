#!/usr/bin/env python3
"""provar_racas.py - P70, numa COPIA com o componente 680 do univo_eet: a tela de criacao aceita as racas que o jogo original proibia?

Na tela de criacao, para cada caso (CASOS): genero, raca, classe, escola, tendencia, atributos, pericias e magias, ate a etapa da aparencia; foto do resumo,
e volta ao comeco. Usa as funcoes dos proprios botoes, pelo motor uvTick() do provar_reforma.py, e confere no log que o jogo OFERECEU a classe e a escola.
Uso: python3 ferramentas/provar_racas.py COPIA_DO_JOGO DESTINO [--so-comparar] [--sem-depuracao]   (~1,5 min)
Saida 0 = todos criados; 1 = o jogo recusou algum; 2 = a partida nao acabou. Fotos: caso0.png a casoN.png.
"""
import argparse
import re
import shutil
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import foto_jogo as f  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_reforma as r  # noqa: E402

ELFO, ANAO, HALFLING, GNOMO, MEIO_ORC = 2, 4, 5, 6, 7
MAGO, BARDO, PALADINO, FEITICEIRO, MONGE = 1, 5, 6, 19, 20
# (nome, raca, classe, kit que tem de ser oferecido ou None). Os dois primeiros sao da equipe do Rafael.
CASOS = (("elfo bardo", ELFO, BARDO, None), ("halfling feiticeira", HALFLING, FEITICEIRO, None), ("gnomo transmutador", GNOMO, MAGO, 29),
         ("anao paladino", ANAO, PALADINO, None), ("meio-orc monge", MEIO_ORC, MONGE, None))
APARENCIA = 15  # etapa da tela em que raca, classe, pericias e magias ja foram aceitas
AJUDA = r"""
uvVez = 0
-- x.uv: raca nova do univo_aparencia, que usa o numero do humano
function uvTem(lista, id)
  local ids, onde = '', nil
  for i, x in ipairs(lista or {}) do ids = ids .. ' ' .. tostring(x.id) if x.id == id and not x.uv then onde = i end end
  return onde, ids
end
function uvFecha() Infinity_PopMenu() createCharScreen:OnDoneButtonClick() end
-- um passo por vez ate a aparencia; devolver a fase (uvN - 1) repete
function uvCria(n, raca, classe, kit)
  local p = createCharScreen:GetCurrentStep()
  if p == 15 then uvLog('CRIADO ' .. n .. ' <<' .. tostring(chargen.information):gsub('[\r\n]+', '|') .. '>>') uvVez = 0 return end
  uvVez = uvVez + 1
  uvLog('caso ' .. n .. ' etapa ' .. tostring(p) .. ' pronto ' .. tostring(createCharScreen:IsDoneButtonClickable()))
  if uvVez > 40 then uvLog('PRESO ' .. n) uvN = 9999 return end
  uvN = uvN - 1
  if Infinity_IsMenuOnStack('CHARACTER_PORTRAIT') then uvFecha() return end  -- o genero abre direto a lista de retratos
  if Infinity_IsMenuOnStack('CHARGEN_GENDER') then  -- a interface do IWD2 espera a escolha e o Pronto
    gender, ui2Genero = 1, 1
    createCharScreen:OnGenderSelectButtonClick(1) uvFecha() return
  end
  if Infinity_IsMenuOnStack('CHARGEN_RACE') then
    currentChargenRace = uvTem(chargen.races, raca)
    createCharScreen:OnRaceSelectButtonClick(raca) uvFecha() return
  end
  if Infinity_IsMenuOnStack('CHARGEN_CLASS') then
    local i, ids = uvTem(chargen.class, classe)
    uvLog('OFERECE ' .. n .. ' classe ' .. classe .. ' ' .. (i and 'sim' or 'nao') .. ':' .. ids)
    currentChargenClass = i
    createCharScreen:OnClassSelectButtonClick(classe) uvFecha() return
  end
  if Infinity_IsMenuOnStack('CHARGEN_KIT') then
    local i, ids = uvTem(chargen.kit, kit)
    uvLog('OFERECE ' .. n .. ' kit ' .. kit .. ' ' .. (i and 'sim' or 'nao') .. ':' .. ids)
    currentChargenKit = i or 1
    createCharScreen:OnKitSelectButtonClick(chargen.kit[currentChargenKit].id) uvFecha() return
  end
  if Infinity_IsMenuOnStack('CHARGEN_ALIGNMENT') then
    currentChargenAlignment = 1
    createCharScreen:OnAlignmentSelectButtonClick(chargen.alignment[1].id) uvFecha() return
  end
  for _, m in ipairs({'CHARGEN_ABILITIES', 'CHARGEN_PROFICIENCIES', 'CHARGEN_CHOOSE_SPELLS', 'CHARGEN_MEMORIZE_MAGE', 'CHARGEN_MEMORIZE_PRIEST', 'CHARGEN_HATEDRACE'}) do
    if Infinity_IsMenuOnStack(m) then
      if createCharScreen:IsDoneButtonClickable() then createCharScreen:OnDoneButtonClick() return end
      if m == 'CHARGEN_PROFICIENCIES' then uvGasta() end
      if m == 'CHARGEN_CHOOSE_SPELLS' then autopickSpells() end
      if m == 'CHARGEN_MEMORIZE_MAGE' then createCharScreen:OnMemorizeMageSpellButtonClick(1 + uvVez % #chargen.choose_spell, 1) end
      if m == 'CHARGEN_MEMORIZE_PRIEST' then createCharScreen:OnMemorizePriestSpellButtonClick(1, 1) end
      return
    end
  end
  createCharScreen:OnMenuButtonClick()
end
function uvVolta()
  if createCharScreen:GetCurrentStep() == 0 then return end
  uvN = uvN - 1
  createCharScreen:OnMainBackButtonClick()
end
"""


def fases():
    out = []
    for i, (_, raca, classe, kit) in enumerate(CASOS):
        out += [(500, f"uvCria({i}, {raca}, {classe}, {kit or 0})"), (3000, f"uvLog('foto {i}')"), (300, "uvVolta()")]
    return out + [(500, "uvLog('fim')")]


def lua():
    gasta = d.GASTA[:d.GASTA.index("  uvAlto =")] + "end\n"  # sem poderes de nivel alto
    return r.MOTOR + gasta + AJUDA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases()) + "}\n"


def passos():
    # ate a tela de criacao, saindo da lista de importar
    texto = f"{f.MENU} clique:390,315 espera:2 clique:390,315 espera:2.5 foto:abriu "
    for i in range(len(CASOS)):
        quando = f"log:UVREF.(foto.{i}|PRESO) "
        texto += f"{quando * 2}espera:1 foto:caso{i} "
    return (texto + "log:UVREF.(fim|PRESO) foto:fim").split()


def conferir(log):
    """[(nome, erro ou None)] pelo que o jogo ofereceu e pelo resumo do personagem criado"""
    out = []
    for i, (nome, _, classe, kit) in enumerate(CASOS):
        pedidos = [("classe", classe)] + ([("kit", kit)] if kit else [])
        recusou = [f"{q} {n}" for q, n in pedidos if not re.search(rf"UVREF OFERECE {i} {q} {n} sim:", log)]
        criado = re.search(rf"UVREF CRIADO {i} <<", log)
        out.append((nome, "nao ofereceu " + ", ".join(recusou) if recusou else None if criado else "nao chegou ao fim da criacao"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--sem-depuracao", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), {"name 'CHARGEN'": "uvTick()"}).encode("utf-8"))
            f.main([str(a.copia), str(a.destino), *passos(), *(["--sem-depuracao"] if a.sem_depuracao else [])])
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    registro = a.destino / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    log = (a.destino / "jogo.log").read_text(encoding="utf-8", errors="replace")
    if "UVREF fim" not in log:
        print("SEM PROVA: a partida nao chegou ao fim")
        return 2
    casos = conferir(log)
    for nome, erro in casos:
        print(nome, "->", erro or "criado")
    return int(any(e for _, e in casos))


if __name__ == "__main__":
    sys.exit(main())
