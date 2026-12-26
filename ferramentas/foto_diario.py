#!/usr/bin/env python3
"""foto_diario.py - P232, numa COPIA: abre o diario do jogo num save e prova que a TELA tem tudo o que o save guarda, com foto das quatro abas, no capitulo aberto e no das anotacoes antigas

  python3 foto_diario.py COPIA DESTINO SAVE [--so-comparar]     ~1,5 min

SAVE = a pasta de um save, ou a de uma parada do provar_diario_saga.py (.../partida/trono): dela vale o ULTIMO save. O 000000007-Prova de la e o do comeco, antes da passagem (26/12). O diario abre pelo botao; as abas, por clique. O que a tela tem (missoes, anotacoes
soltas e notas do jogador) se compara com o BALDUR.gam, numero por numero, e o texto que o jogador escreveu tem de aparecer inteiro.
As abas so mostram o capitulo aberto (e do jogo original): a prova volta pela seta ate o capitulo com mais anotacoes e fotografa de novo (`antigas-*`).
Saida 0 = igual; 1 = a tela esconde ou inventa anotacao; 2 = sem prova.
"""
import argparse
import collections
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import diario_saga as d  # noqa: E402
import foto_jogo as f  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_diario_iwd as di  # noqa: E402
import provar_volta as v  # noqa: E402

GANCHOS = {**di.GANCHOS, "name 'JOURNAL'": "uvTick()"}
ABAS = (("andamento", "QUESTS_BUTTON"), ("concluidas", "DONE_QUESTS_BUTTON"), ("anotacoes", "JOURNAL_BUTTON"), ("jogador", "USER_BUTTON"))
LUA = """
function uvDiario()
  local t = {}
  for _, q in pairs(quests or {}) do for _, o in pairs(q.objectives) do for _, e in pairs(o.entries) do
    if e.stateType ~= nil and e.stateType ~= const.ENTRY_TYPE_NONE then table.insert(t, e.id) end
  end end end
  for _, e in pairs(looseEntries or {}) do table.insert(t, e.text) end
  for _, e in pairs(userNotes or {}) do
    table.insert(t, e.text)
    uvLog('escrito ' .. tostring(e.text) .. ' ' .. string.gsub(Infinity_FetchString(e.text) or '', '\\n', '|'))
  end
  for i = 1, #t, 15 do uvLog('refs ' .. table.concat(t, ',', i, math.min(i + 14, #t))) end
  uvLog('contei ' .. #t)
end
function uvVolta(alvo)  -- o que a seta da esquerda do diario faz, tantas vezes quantas o jogador apertaria
  for _ = 1, 40 do if chapter == alvo then break end incrChapter(chapter > alvo and -1 or 1) end
  uvLog('capitulo ' .. tostring(chapter))
end
"""
FOTOS = [n + a for n in ("", "antigas-") for a, _ in ABAS]


def capitulo(diario):
    """o capitulo com mais anotacoes: e la que a passagem poderia ter sumido com elas"""
    return collections.Counter(c for _, c, _ in diario.values()).most_common(1)[0][0]


def fases(alvo):
    return [(3000, "uvLog('abra')"), (15000, ""), (500, "uvDiario()"), (15000, f"uvVolta({alvo})"), (15000, "uvLog('fim')")]


def abas(antes=""):
    return "".join(f"clique:JOURNAL/{b} espera:2 foto:{antes}{n} " for n, b in ABAS)


PASSOS = f"log:UVREF.abra {f.DIARIO} espera:3 foto:abriu log:UVREF.contei {abas()}log:UVREF.capitulo {abas('antigas-')}log:UVREF.fim"


def julgar(linhas, diario):
    """(sem prova?, [defeito]); diario = {numero: (secao, capitulo, texto do jogador ou None)} do save"""
    if not any(x.startswith("contei ") for x in linhas):
        return True, ["a tela do diario nao abriu", *linhas[-5:]]
    if not diario:
        return True, ["o save nao tem anotacao nenhuma"]
    tela = [int(r) for x in linhas if (m := re.fullmatch(r"refs ([\d,]+)", x)) for r in m[1].split(",")]
    ruim = [x for x in linhas if x.startswith("ERRO")]
    foi = next((int(x.split()[1]) for x in linhas if x.startswith("capitulo ")), None)
    if foi is None:
        return True, ["a prova nao voltou ao capitulo das anotacoes antigas"]
    if foi != capitulo(diario):
        ruim.append(f"a seta parou no capitulo {foi}, e as anotacoes antigas estao no {capitulo(diario)}")
    if falta := sorted(set(diario) - set(tela)):
        ruim.append(f"{len(falta)} do save nao aparecem na tela: {falta[:8]}")
    if sobra := sorted(set(tela) - set(diario)):
        ruim.append(f"{len(sobra)} da tela nao estao no save: {sobra[:8]}")
    if len(tela) != len(set(tela)):
        ruim.append(f"{len(tela) - len(set(tela))} repetidas na tela")
    escrito = {int(m[1]): m[2] for x in linhas if (m := re.match(r"escrito (\d+) (.*)", x))}
    for ref, (_, _, t) in diario.items():
        if t is not None and ref in escrito and escrito[ref].strip() != t.replace("\n", "|").strip():
            ruim.append(f"texto do jogador {ref} aparece trocado: {escrito[ref][:60]!r}, era {t[:60]!r}")
    return False, ruim


def qual(pasta):
    """o save a abrir: a propria pasta, ou o ultimo gravado dentro dela"""
    if any(x.name.lower() == "baldur.gam" for x in pasta.iterdir()):
        return pasta
    return v.ultimo(pasta) or sys.exit(f"nao ha save em {pasta}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("save", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    o.save = qual(o.save)
    print("save:", o.save.name)
    log, s = o.destino / "diario.txt", d.ler(o.save)
    if not o.so_comparar:
        o.destino.mkdir(parents=True, exist_ok=True)
        r = p.rodar(o.copia, o.destino, {"diario": fases(capitulo(s["diario"]))}, {"diario": PASSOS}, base=o.save, ganchos=GANCHOS, extra=LUA, juntos=1, prazo=300)
        log.write_text("\n".join(r["diario"]), encoding="utf-8")
    sem, ruim = julgar(log.read_text(encoding="utf-8").splitlines(), s["diario"])
    fotos = [n for n in FOTOS if not (o.destino / "diario" / f"{n}.png").is_file()]
    if not sem and fotos:
        sem, ruim = True, ["faltou foto: " + ", ".join(fotos)]
    print("no save:", d.total(s))
    print("SEM PROVA" if sem else f"{len(ruim)} defeitos" if ruim else "a tela mostra tudo o que o save tem", *ruim[:12], sep="\n  ")
    return 2 if sem else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
