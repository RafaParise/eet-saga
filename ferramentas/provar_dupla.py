#!/usr/bin/env python3
"""provar_dupla.py - P65, numa COPIA: a marca de "classe original" e o que impede a classe antiga do humano de subir de novo? (docs/CLASSES.md)

Duas fichas do MESMO guerreiro/mago humano 7/7: UVT0 com a marca (classe dupla) e UVT1 sem a marca e com o XP em dobro (multipla). As duas ganham XP, sobem
de nivel pela ficha do jogo e o save diz quem subiu o que. Sem teclado: o motor uvTick() do provar_reforma.py.
--sem-kit: CASOS_SEM_KIT, o mesmo para quem tem duas classes e nenhum kit; confere tambem o PODER do nivel e o campo do kit (componente 760).
--conversor: as fichas nascem marcadas e quem tira a marca e o classe_dupla.py; cinco casos (CASOS), com kit, pericias, pontos de ladrao e poderes de nivel alto.
O save "depois" serve de --equipe para o provar_reforma.py (salvar, recarregar, sair e voltar).
Uso: python3 ferramentas/provar_dupla.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--conversor | --sem-kit] [--so-comparar]   (~2 a 3 min)
Saida 0 = sem a marca as DUAS classes subiram e com ela so a nova; 1 = outra coisa; 2 = a partida nao acabou.
"""
import argparse
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import classe_dupla as k  # noqa: E402
import comparar_personagem as c  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

MARCAS, GUERREIRO, HUMANO, GUERREIRO_MAGO = 0x1F8, 0x8, 1, 7
FICHAS = ((GUERREIRO, 64001, 65000), (0, 128002, 130000))  # (marca, XP, XP ganho): 129001 por classe = guerreiro 8 (125000) e mago 8 (90000), sem pericia nova
GANCHOS = {**r.GANCHOS, "name 'CHARGEN_PROFICIENCIES'": "uvTick()"}

KENSAI, FURIOSO, SEM_KIT, ILUSIONISTA = 0x40030000, 0x40010000, 0x40000000, 0x04000000
# (classe da ficha, marca, kit, niveis, XP da classe nova, XP por classe no fim, niveis no fim). O 1o fica SEM converter: e a comparacao.
CASOS = ((7, k.GUERREIRO, KENSAI, (8, 9), 135001, 250002, (8, 10)),
         (7, k.GUERREIRO, KENSAI, (8, 9), 135001, 250002, (9, 10)),
         (8, k.GUERREIRO, FURIOSO, (8, 9), 225001, 450001, (9, 10)),
         (7, k.MAGO, SEM_KIT, (9, 8), 250001, 375001, (9, 11)),
         (9, k.GUERREIRO, SEM_KIT, (19, 23), 2860001, 3080001, (20, 24)))
# --sem-kit: multiclasses criadas assim, sem kit, em que a classe da vez tem poder na tabela dela (urso das cavernas, encantar animal, armadilha). Aqui o XP ja e por classe
CASOS_SEM_KIT = ((16, 0, SEM_KIT, (8, 10), 130001, 210001, (8, 11)),
                 (18, 0, SEM_KIT, (9, 8), 290001, 310001, (9, 9)),
                 (9, 0, SEM_KIT, (8, 10), 170001, 230001, (8, 11)),
                 (9, 0, 0, (8, 10), 170001, 230001, (8, 11)),               # ficha antiga: campo do kit zerado
                 (13, 0, ILUSIONISTA, (9, 10), 170001, 230001, (9, 11)))    # a escola do mago tem de continuar
# (poder, quantos a tabela da classe manda ter no nivel final): a ficha nasce sem nenhum, e refazer a tabela da todos
PODERES_SEM_KIT = (("CDIDRFE", 1), ("SPCL311", 5), ("SPCL412", 3), ("SPCL412", 3), ("SPCL412", 3))
# como o botao do jogo: guarda (760), tira o reforco das pericias e abre a tela (630). Depois, no mundo e sem pausa, o script do 760 entrega o poder de kit
SOBE = "if uvKitGuarda then uvKitGuarda() end uvPericias()"
MUNDO = "e:SelectEngine(worldScreen) if worldScreen:CheckIfPaused() then worldScreen:TogglePauseGame(true) end"
GASTA = r"""
function uvGasta()
  for i, p in pairs(chargen.proficiency) do
    while plusButtonClickable(i) do
      local n = chargen.extraProficiencySlots
      createCharScreen:OnProficiencyPlusMinusButtonClick(p.id, true)
      if n == chargen.extraProficiencySlots then break end
    end
  end
  for _, p in pairs(chargen.thief_skill) do
    while createCharScreen:IsThiefSkillPlusMinusButtonClickable() do
      local n = chargen.extraSkillPoints
      createCharScreen:OnThiefSkillPlusMinusButtonClick(p.id, true)
      if n == chargen.extraSkillPoints then break end
    end
  end
  uvLog('sobram pericias ' .. tostring(chargen.extraProficiencySlots) .. ' ladrao ' .. tostring(chargen.extraSkillPoints))
  uvAlto = createCharScreen:IsHighLevelAbilitiesButtonClickable()
  if uvAlto then createCharScreen:OnHighLevelAbilitiesButtonClick() end
end
function uvPoder()
  if not uvAlto then return end
  uvLog('poderes na tabela ' .. #chargen.HLAs)
  for i = 1, #chargen.HLAs do
    while chargen.HLAs[i].canAdd do
      createCharScreen:OnHLAButtonClick(i, 1)
      uvLog('poder ' .. Infinity_FetchString(chargen.HLAs[i].name))
      if createCharScreen:IsDoneButtonClickable() then break end
    end
    if createCharScreen:IsDoneButtonClickable() then break end
  end
  createCharScreen:OnDoneButtonClick()
end
"""


def com_a_xp_do_humano(casos):
    """os casos com a XP que a ficha tem de guardar para o nivel ver a da lista: o humano sobe com 110% (2460). Sem isto 230001 valiam 253001 e a pessoa passava do
    nivel esperado (02/01/2027)"""
    import provar_classes as pc  # aqui dentro: ela le este arquivo ao carregar
    return tuple((*q[:4], pc.a_dar(q[4]), pc.a_dar(q[5]), q[6]) for q in casos)


def caso(ficha, classe, marca, kit, niveis, xp):
    b = bytearray(dupla(ficha, marca, xp))
    struct.pack_into("<I", b, 0x244, kit)
    b[0x234:0x236], b[0x273] = bytes(niveis), classe
    return bytes(b)


def dupla(ficha, marca, xp):
    b = bytearray(ficha)
    struct.pack_into("<I", b, 0x10, struct.unpack_from("<I", b, 0x10)[0] & ~MARCAS | marca)
    struct.pack_into("<I", b, 0x18, xp)
    struct.pack_into("<I", b, 0x244, 0)  # sem kit
    b[0x234:0x237] = bytes((7, 7, 0))
    b[0x272], b[0x273] = HUMANO, GUERREIRO_MAGO
    return bytes(b)


def ganhos(conversor):
    if not conversor:
        return [g for _, _, g in FICHAS]
    return [(fim - xp) * (2 if i or not marca else 1) for i, (_, marca, _, _, xp, fim, _) in enumerate(CASOS)]


def fases(conversor=False):
    salva = r.eval_("SaveGame(1)")
    out = [(6000, salva)] + [(1500, r.eval_(f'AddXPObject("{v.MARCA}{i}",{g})')) for i, g in enumerate(ganhos(conversor))]
    for i in range(len(ganhos(conversor))):
        if conversor:
            out += [(2000, "e:SelectEngine(characterScreen)"), (2000, f"Infinity_OnPortraitLClick({i + 1})"),
                    (2500, "uvLog('sobe ' .. tostring(characterScreen:IsLevelUpButtonClickable())) " + SOBE),
                    (2000, "uvGasta()"), (2000, "uvPoder()"), (2500, "createCharScreen:OnDoneButtonClick()"),
                    (2500, "uvLog('aberta ' .. tostring(e:GetActiveEngine() == createCharScreen)) " + MUNDO)]
            continue
        out += [(2500, "e:SelectEngine(characterScreen)"), (2500, f"Infinity_OnPortraitLClick({i + 1})"),
                (3500, "uvLog('sobe ' .. tostring(characterScreen:IsLevelUpButtonClickable())) characterScreen:OnLevelUpButtonClick()"),
                (3000, "uvLog('pronto ' .. tostring(e:GetActiveEngine() == createCharScreen)) createCharScreen:OnDoneButtonClick()"),
                (3000, "e:SelectEngine(worldScreen)")]
    if conversor:  # o botao do jogo volta a ficha, e e nela que o 760 age; a prova pula direto para o mundo, entao a ultima pessoa precisa desta visita
        out += [(2500, "e:SelectEngine(characterScreen)"), (3000, MUNDO)]
    return out + [(6000, salva), (1000, "uvLog('fim')")]


def lua(conversor=False):
    return r.MOTOR + GASTA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases(conversor)) + "}\n"


def passos(n, conversor=False):
    def fase(i):
        return f"log:UVREF.fase.{i}[.] "
    if conversor:
        t = v.ABRE + fase(1) + "saves:antes,1 "
        for q in range(len(CASOS)):
            i = 1 + len(CASOS) + 7 * q
            t += fase(i + 3) + f"foto:sobe{q} " + fase(i + 5) + f"foto:poder{q} " + fase(i + 7)
        return (t + fase(n - 1) + "saves:depois,2 foto:fim").split()
    t = v.ABRE + fase(1) + "saves:antes,1 " + fase(3)
    for k in range(len(FICHAS)):
        i = 3 + 5 * k
        t += fase(i + 2) + f"espera:1 foto:ficha{k} " + fase(i + 3) + f"espera:2 foto:sobe{k} " + fase(i + 4) + f"espera:1 foto:pronto{k} " + fase(i + 5)
    return (t + fase(n - 1) + "saves:depois,2 foto:fim").split()


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--conversor", action="store_true")
    ap.add_argument("--sem-kit", action="store_true")
    a = ap.parse_args(argv)
    if a.sem_kit:
        global CASOS
        import provar_classes as pc
        pc.PCT_XP = pc.pct_xp(pc.Leitor(a.copia.resolve()).ler("uvhumano", "spl"))
        CASOS, a.conversor = com_a_xp_do_humano(CASOS_SEM_KIT), True
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(a.base, a.destino / "base")
        gam = v.gam_de(a.destino / "base")
        puros = [x for x in v.criados(v.gam_de(a.equipe).read_bytes()) if x[1][0x273] == 2]  # guerreiros puros
        if a.conversor:
            reg, ficha = next(x for x in puros if struct.unpack_from("<I", x[1], 0x244)[0] == KENSAI)
            novas = [caso(ficha, *q[:5]) for q in CASOS]
            if a.sem_kit:
                novas = [caso(ficha, *q[:4], 2 * q[4]) for q in CASOS]
            else:
                novas = [novas[0]] + [k.converter(x) for x in novas[1:] if k.situacao(x)]
        else:
            reg, ficha = puros[0]
            novas = [dupla(ficha, m, xp) for m, xp, _ in FICHAS]
        gam.write_bytes(v.montar(gam.read_bytes(), [(reg, x) for x in novas]))
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            alvo.write_text(lua(a.conversor), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), GANCHOS).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.destino / "base", "uvN=1", passos(len(fases(a.conversor)), a.conversor))
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    niveis, memo, kits = {}, {}, {}
    for quando in ("antes", "depois"):
        s = v.ultimo(a.destino / "partida" / quando)
        if not s:
            print("SEM PROVA: a partida nao chegou ao fim")
            return 2
        g = v.gam_de(s).read_bytes()
        o, n = struct.unpack_from("<II", g, 0x20)
        for p in range(o, o + 352 * n, 352):
            co, ct = struct.unpack_from("<II", g, p + 4)
            x = c.ler_cre(g[co:co + ct])
            if x["interno"].startswith(v.MARCA):
                niveis[quando, x["interno"]] = x["niveis"][:2]
                memo[quando, x["interno"]] = x["memo"]
                kits[quando, x["interno"]] = struct.unpack_from("<I", g, co + 0x244)[0]
                print(quando, x["interno"], "marcas", hex(struct.unpack_from("<I", g, co + 0x10)[0] & MARCAS), "xp", x["xp"], "niveis", x["niveis"], "vida", x["vida max"])
    if a.conversor:
        ruim = 0
        for i, q in enumerate(CASOS):
            nome = f"{v.MARCA}{i}"
            certo = niveis.get(("depois", nome)) == q[6]
            if a.sem_kit:
                poder, quantos = PODERES_SEM_KIT[i]
                tem = sum(n for r_, n in memo.get(("depois", nome), {}).items() if str(r_).upper() == poder)
                kit = kits.get(("depois", nome))
                certo = certo and tem == quantos and kit == (q[2] or SEM_KIT)
                print(nome, f"{poder}: {tem} de {quantos}; kit {q[2]:#x} -> {kit or 0:#x}")
            ruim |= not certo
            print(nome, "certo" if certo else f"ERRADO, esperava {q[6]}", "| ganhou:",
                  dict(memo.get(("depois", nome), c.collections.Counter()) - memo.get(("antes", nome), c.collections.Counter())))
        return int(ruim)
    return int((niveis.get(("depois", "UVT0")), niveis.get(("depois", "UVT1"))) != ((7, 8), (8, 8)))


if __name__ == "__main__":
    sys.exit(main())
