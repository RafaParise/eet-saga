#!/usr/bin/env python3
"""provar_tela_dupla.py - P68 e P69, numa COPIA: o manual antes da classe dupla e o resumo antes de confirmar, vistos na tela.

Tres humanos puros de nivel 8 (guerreiro > mago, guerreiro > ladrao, mago > clerigo) abrem a tela da mudanca de classe, escolhem, gastam as pericias e param na
confirmacao. Os dois primeiros confirmam; o terceiro CANCELA e tem de ficar igual. O texto de cada tela sai no jogo.log e a foto em DESTINO/partidaN.
Uso: python3 ferramentas/provar_tela_dupla.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~1,5 min, duas partidas ao mesmo tempo)
Saida 0 = as telas vieram inteiras, quem confirmou mudou e quem cancelou ficou igual; 1 = nao; 2 = a partida nao acabou.
"""
import argparse
import concurrent.futures
import re
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_pericias as q  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

MAGO, GUERREIRO, CLERIGO, LADRAO = 1, 2, 3, 4
CASOS = ((GUERREIRO, MAGO, True), (GUERREIRO, LADRAO, True), (MAGO, CLERIGO, False))  # (classe, classe nova, confirma)
PARTIDAS = ((0, 2), (1,))  # casos de cada partida
ESTRELAS = {GUERREIRO: {q.BASTARDA: (4, 0), q.ADAGA: (2, 0), q.DUAS_MAOS: (1, 0)}, MAGO: {q.ADAGA: (1, 0), q.CAJADO: (1, 0)}}
AJUDA = r"""
function uvPasso(t) uvLog(t .. ' passo ' .. tostring(createCharScreen:GetCurrentStep()) .. ' tela ' .. tostring(e:GetActiveEngine() == createCharScreen)) end
function uvEscolhe(id)
  for i, x in ipairs(chargen.class) do uvLog('oferece ' .. tostring(x.id)) if x.id == id then currentChargenClass = i end end
  createCharScreen:OnClassSelectButtonClick(id)
end
function uvAvanca()
  uvPasso('antes')
  if createCharScreen:GetCurrentStep() == const.STEP_DUALCLASS_DONE then return end
  if createCharScreen:GetCurrentStep() == const.STEP_DUALCLASS_PROFICIENCIES then createCharScreen:OnMenuButtonClick() end
  uvPasso('dentro')
  uvGasta()
  uvMagias()
end
function uvMagias()
  uvLog('magias ' .. tostring(chargen.extraSpells) .. ' de ' .. tostring(chargen.choose_spell and #chargen.choose_spell))
  if (chargen.extraSpells or 0) > 0 then autopickSpells() end
end
function uvPronto()
  if createCharScreen:GetCurrentStep() == const.STEP_DUALCLASS_DONE then return end
  uvLog('pronto? ' .. tostring(createCharScreen:IsDoneButtonClickable()))
  createCharScreen:OnDoneButtonClick()
  uvPasso('depois')
end
function uvDesiste()
  for i = 1, 6 do
    if e:GetActiveEngine() ~= createCharScreen then break end
    createCharScreen:OnCancelButtonClick()
    uvPasso('cancelou')
  end
end
function uvTexto(quando) if uvDuplaTexto then uvLog(quando .. ' <<' .. uvDuplaTexto():gsub('\n', '|') .. '>>') end end
"""
GASTA = d.GASTA[:d.GASTA.index("  uvAlto =")] + "end\n"  # sem a tela de poderes altos: na mudanca de classe ela trava a partida
VOLTAS = 2  # telas entre a escolha da classe e a confirmacao: pericias (com as habilidades de ladrao) e magias


def pura(ficha, classe):
    b = bytearray(q.com_pericias(d.caso(ficha, classe, 0, d.SEM_KIT, (8, 1), 125001 if classe == GUERREIRO else 90001), ESTRELAS[classe]))
    b[0x235] = 0
    b[0x238:0x23A] = b"\x12\x00"  # atributos 18 (forca sem %); a ordem no arquivo e For, %, Int, Sab, Des, Con, Car
    b[0x23A:0x23F] = b"\x12" * 5
    b[0x27B] = 0x22  # neutro puro: serve a qualquer classe
    return bytes(b)


def fases(casos):
    out = [(6000, r.eval_("SaveGame(1)"))]
    for i in casos:
        _, nova, confirma = CASOS[i]
        out += [(1000, "e:SelectEngine(characterScreen)"), (1200, f"Infinity_OnPortraitLClick({i + 1})"),
                (1000, "uvLog('ficha ' .. characters[currentID].class)"),
                (2500, "uvLog('pode ' .. tostring(characterScreen:IsDualClassButtonClickable())) uvGuarda() uvDuplaGuarda() characterScreen:OnDualClassButtonClick()"),
                (1800, "uvPasso('abriu') uvTexto('manual')"), (1000, "createCharScreen:OnMenuButtonClick()"), (1200, f"uvEscolhe({nova})"),
                (1200, "Infinity_PopMenu() createCharScreen:OnDoneButtonClick() uvPasso('classe')")]
        out += [(1200, "uvAvanca()"), (1200, "uvPronto()")] * VOLTAS
        out += [(11000, "uvPasso('fim') uvTexto('resumo')"),
                (1200, "createCharScreen:OnDoneButtonClick() uvPasso('saiu')" if confirma else "uvDesiste()"), (1200, "e:SelectEngine(worldScreen)")]
    return out + [(6000, r.eval_("SaveGame(1)")), (1000, "uvLog('fim')")]


FOLHAS, DESCE = 5, 2  # fotos do resumo e cliques na seta da barra entre uma e outra
POR_CASO = 8 + 2 * VOLTAS + 3


def passos(casos):
    def fase(i, vezes=1):
        return f"log:UVREF.fase.{i}[.] " * vezes
    n = len(fases(casos))
    t = v.ABRE + fase(1) + "saves:antes,1 "
    for j, i in enumerate(casos):
        b = 1 + POR_CASO * j
        t += fase(b + 5) + f"espera:0.5 foto:manual{i} " + fase(b + 7) + f"espera:0.3 foto:classe{i} "
        for k in range(VOLTAS):
            t += fase(b + 9 + 2 * k) + f"espera:0.3 foto:tela{i}{k} "
        t += fase(b + POR_CASO - 2) + "espera:0.7 " + "".join(f"foto:resumo{i}{k} " + "clique:1000,586 " * DESCE for k in range(FOLHAS)) + fase(b + POR_CASO)
    return (t + fase(n - 1) + "saves:depois,2 foto:fim").split()


def lua():
    """as duas partidas leem o mesmo arquivo; cada uma acha a sua lista pelo que o foto_jogo.py pos no perfil dela"""
    listas = "".join(f"p{i} = {{\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases(casos)) + "},\n" for i, casos in enumerate(PARTIDAS))
    return r.MOTOR.replace("function uvTick()", "function uvTick()\n  uvP = uvP or uvT[Infinity_GetINIString('Lua Edit', 'String0', '')]\n  if not uvP then return '' end") \
        + GASTA + AJUDA + "uvT = {\n" + listas + "}\n"


def fichas(pasta):
    s = v.ultimo(pasta)
    return [c for _, c in v.criados(v.gam_de(s).read_bytes())] if s else []


COMBINA = {(GUERREIRO, MAGO): 7, (GUERREIRO, LADRAO): 9, (MAGO, CLERIGO): 14}


def conferir(caso, x, y, manual, texto):
    """defeitos: o que o resumo prometeu contra o que o save mostra"""
    ruim = []
    if "ADORMECE" not in manual:
        ruim.append("o manual nao apareceu antes da escolha")
    if "CAI NO CHÃO" not in manual or "cai no chão" not in texto:
        ruim.append("falta o aviso da mochila cheia")
    for p in ("SUAS PERÍCIAS", "ARMAS, A PARTIR DE AGORA", "ARMAS, QUANDO", "ARMADURAS", "HABILIDADES ACRESCENTADAS", "Vida:", "THAC0", "Proteções"):
        if p not in texto:
            ruim.append(f"falta {p} no resumo")
    if ruim:
        return ruim
    if not caso[2]:
        if x[0x10:0x260] != y[0x10:0x260] or x[0x273] != y[0x273] or q.ler_pericias(x)[0] != q.ler_pericias(y)[0]:
            ruim.append(f"cancelou e a ficha mudou: {q.ler_pericias(x)[0]} -> {q.ler_pericias(y)[0]}")
        return ruim
    if (y[0x273], tuple(y[0x234:0x236])) != (COMBINA[caso[:2]], (8, 1)):
        ruim.append(f"nao virou classe dupla: {y[0x273]} {tuple(y[0x234:0x236])}")
    prot = re.search(r"morte (\d+), varinhas (\d+), petrificação (\d+), sopro (\d+), magias (\d+)", texto)
    if not prot or tuple(map(int, prot.groups())) != tuple(y[0x54:0x59]):
        ruim.append(f"protecoes do resumo {prot and prot.groups()} e do save {tuple(y[0x54:0x59])}")
    thac0 = re.search(r"THAC0 base: (\d+) vira (\d+)", texto)
    if not thac0 or tuple(map(int, thac0.groups())) != (x[0x52], y[0x52]):
        ruim.append(f"THAC0 do resumo {thac0 and thac0.groups()} e do save {x[0x52], y[0x52]}")
    if x[0x24:0x28] != y[0x24:0x28]:
        ruim.append("a vida mudou")
    # x: pericias antes; y: depois. Cada estrela do save tem de estar no texto, pelo total
    lidas = q.ler_pericias(y)[0]
    escritas = sum(len(m) for m in re.findall(r" (\++)", texto[texto.index("SUAS PERÍCIAS"):texto.index("ARMAS, A PARTIR")]))
    if escritas != sum(max(v_) for v_ in lidas.values()):
        ruim.append(f"o resumo mostra {escritas} estrelas e o save tem {lidas}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--ver", action="store_true", help="mostra o texto de cada resumo")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(a.base, a.destino / "base")
        gam = v.gam_de(a.destino / "base")
        reg, ficha = next(x for x in v.criados(v.gam_de(a.equipe).read_bytes()) if x[1][0x273] == GUERREIRO)
        gam.write_bytes(v.montar(gam.read_bytes(), [(reg, pura(ficha, c)) for c, _, _ in CASOS]))
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            alvo.write_text(lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), {**d.GANCHOS, "name 'CHARGEN_DUALCLASS'": "uvTick()"}).encode("utf-8"))
            with concurrent.futures.ThreadPoolExecutor(2) as x:
                list(x.map(lambda i: v.partida(a.copia, a.destino / f"partida{i}", a.destino / "base", f"p{i}", passos(PARTIDAS[i])), range(len(PARTIDAS))))
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    ruim = []
    for i, casos in enumerate(PARTIDAS):
        antes, depois = (fichas(a.destino / f"partida{i}" / x) for x in ("antes", "depois"))
        if len(depois) < len(CASOS):
            print(f"SEM PROVA: a partida {i} nao chegou ao fim")
            return 2
        log = (a.destino / f"partida{i}" / "jogo.log").read_text(errors="replace")
        manuais, resumos = (re.findall(q_ + r" <<(.*?)>>", log) for q_ in ("manual", "resumo"))
        if len(manuais) != len(casos) or len(resumos) != len(casos):
            print(f"partida {i}: {len(manuais)} manuais e {len(resumos)} resumos, deviam ser {len(casos)} de cada")
            return 1
        for j, manual, texto in zip(casos, manuais, resumos):
            ruim += [f"caso {j}: {x}" for x in conferir(CASOS[j], antes[j], depois[j], manual, texto)]
            print(texto.replace("|", "\n") if a.ver else "")
            for quando, c in (("antes", antes[j]), ("depois", depois[j])):
                print(quando, v.c.txt(c[0x280:0x2A0]), "classe", c[0x273], "niveis", tuple(c[0x234:0x236]), "marca", hex(struct.unpack_from("<I", c, 0x10)[0] & d.MARCAS),
                      "xp", struct.unpack_from("<I", c, 0x18)[0], "vida", struct.unpack_from("<HH", c, 0x24), "THAC0", c[0x52], "protecoes", tuple(c[0x54:0x59]), q.ler_pericias(c)[0])
    print(*ruim or ["as telas vieram inteiras; quem confirmou mudou, quem cancelou ficou igual"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
