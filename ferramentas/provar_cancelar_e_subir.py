#!/usr/bin/env python3
"""provar_cancelar_e_subir.py - P69, numa COPIA com o univo_eet 640: a estrela comprada DEPOIS de cancelar a classe dupla fica (suspeita SB1 do Duet, 27/12/2026).

O 640 devolve as estrelas que o jogo apaga com um efeito permanente por pericia. Se o ponto novo fosse parar num efeito antes dele, sumiria.
Dois guerreiros 8 iguais: UVT0 escolhe mago e cancela, UVT1 nao abre a tela. Os dois sobem ao 9 e poem o ponto na adaga, que ja tinha 2.
Uso: python3 ferramentas/provar_cancelar_e_subir.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]   (~1,5 min)
Saida 0 = os dois acabam com 3 na adaga e o resto igual; 1 = nao; 2 = a partida nao acabou ou ninguem ganhou ponto.
"""
import argparse
import shutil
import signal
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_pericias as q  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_tela_dupla as t  # noqa: E402
import provar_volta as v  # noqa: E402

XP = 130000  # 125001 + isto passa de 250000: guerreiro 9, que ganha um ponto
GASTA = f"""
function uvAdaga()
  local n = chargen.extraProficiencySlots
  for i, p in pairs(chargen.proficiency) do
    if p.id == {q.ADAGA} and n > 0 then createCharScreen:OnProficiencyPlusMinusButtonClick(p.id, true) end
  end
  uvLog('adaga: vagas ' .. tostring(n) .. ' -> ' .. tostring(chargen.extraProficiencySlots))
end
"""


def fases():
    salva = r.eval_("SaveGame(1)")
    out = [(6000, salva), (1000, "e:SelectEngine(characterScreen)"), (1500, "Infinity_OnPortraitLClick(1)"),
           (1500, "uvGuarda() uvDuplaGuarda() characterScreen:OnDualClassButtonClick()"), (1000, "createCharScreen:OnMenuButtonClick()"), (1000, f"uvEscolhe({t.MAGO})"),
           (1200, "Infinity_PopMenu() createCharScreen:OnDoneButtonClick() uvPasso('classe')"), (1500, "uvDesiste()"), (3000, "uvLog('desistiu')"),
           (1500, "e:SelectEngine(worldScreen)"), (4000, salva)]
    out += [(1500, r.eval_(f'AddXPObject("{v.MARCA}{i}",{XP})')) for i in range(2)]
    for i in range(2):
        out += [(2000, "e:SelectEngine(characterScreen)"), (2000, f"Infinity_OnPortraitLClick({i + 1})"), (2500, "uvPericias()"),
                (2500, "if uvSemVaga() then return end uvAdaga()"), (2500, "createCharScreen:OnDoneButtonClick()"), (2500, "e:SelectEngine(worldScreen)")]
    anda = "if worldScreen:CheckIfPaused() then worldScreen:TogglePauseGame(true) end"
    return out + [(4000, anda), (8000, salva), (1000, "uvLog('fim')")]


def passos():
    n = len(fases())
    return (v.ABRE + "log:UVREF.fase.1[.] saves:antes,1 log:UVREF.fase.11[.] espera:4 saves:meio,2 "
            f"log:UVREF.fase.{n - 1}[.] espera:4 saves:depois,3 foto:fim").split()


def julgar(antes, meio, depois):
    """cada lado = [({pericia: (atual, antiga)}, nivel)] de UVT0 e UVT1"""
    if any(n != 9 for _, n in depois):
        return None
    ruim = [f"UVT{i}: ao cancelar, {a[0]} -> {m[0]}" for i, (a, m) in enumerate(zip(antes, meio)) if a[0] != m[0]]
    for i, (a, x) in enumerate(zip(antes, depois)):
        quer = {**{p: s[0] for p, s in a[0].items()}, q.ADAGA: a[0][q.ADAGA][0] + 1}
        tem = {p: s[0] for p, s in x[0].items() if s[0]}
        if tem != quer:
            ruim.append(f"UVT{i} ({'cancelou' if not i else 'controle'}): devia ter {quer}, tem {tem}")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(a.base, a.destino / "base")
        gam = v.gam_de(a.destino / "base")
        reg, ficha = next(x for x in v.criados(v.gam_de(a.equipe).read_bytes()) if x[1][0x273] == t.GUERREIRO)
        gam.write_bytes(v.montar(gam.read_bytes(), [(reg, t.pura(ficha, t.GUERREIRO))] * 2))
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            alvo.write_text(r.MOTOR + d.GASTA + t.AJUDA + q.ESPERA + GASTA + "uvP = {\n" + "".join(f"  {{{ms}, function() {x} end}},\n" for ms, x in fases()) + "}\n", encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), {**d.GANCHOS, "name 'CHARGEN_DUALCLASS'": "uvTick()"}).encode("utf-8"))
            v.partida(a.copia, a.destino / "partida", a.destino / "base", "uvN=1", passos(), [])
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    lados = [[(q.ler_pericias(c)[0], c[0x234]) for c in t.fichas(a.destino / "partida" / x)] for x in ("antes", "meio", "depois")]
    if any(len(x) != 2 for x in lados):
        print(f"SEM PROVA: faltam saves em {a.destino / 'partida'}")
        return 2
    for nome, x in zip(("antes", "cancelou", "subiu"), lados):
        print(nome, x)
    ruim = julgar(*lados)
    if ruim is None:
        print("SEM PROVA: alguem nao chegou ao nivel 9")
        return 2
    print(*ruim or ["a estrela posta depois de cancelar a classe dupla fica, igual a de quem nao cancelou"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
