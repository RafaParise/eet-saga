#!/usr/bin/env python3
"""provar_racas_livro.py - P191 e P304, numa COPIA com o 2460 de 31/12/2026: so o humano sem sub-raca ganha 110% da experiencia, e perde o bonus quem deixa de ser humano.

Uma partida, cinco pessoas que nascem de nivel 1 e sem experiencia: humano, aasimar, elfo, goblin e kobold. As racas novas e o aasimar sao humanos para o motor ate a magia deles chegar.
Primeiro save: antes da magia. Segundo: depois dela e de 6000 pontos para a equipe de seis. O efeito 104 age sobre o TOTAL que a ficha mostra e que faz subir de nivel; o numero gravado nao muda: por isso compara os dois. Uso: python3 ferramentas/provar_racas_livro.py COPIA DESTINO --base SAVE --equipe SAVE [--so-comparar]    Saida 0 = todos certos
"""
import argparse
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enxuga_pacotes as ep  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_volta as v  # noqa: E402
import ver_ficha_raca as ver  # noqa: E402
from provar_reforma import eval_  # noqa: E402
import saves_rapidos as sr  # noqa: E402

# nome: (raca com que nasce, o que recebe, bonus no comeco, % do gravado que a ficha mostra no fim, efeitos de experiencia no fim)
GENTE = {"humano": (1, (), 110, 110, [110]), "aasimar": (1, ('SetGlobal("SUBRACE","LOCALS",1)', 'ApplySpellRES("SR_AASIM",Myself)'), 110, 95, [95]), "elfo": (2, (), None, 100, []),
         "goblin": (1, ('ApplySpellRES("UVRGOB",Myself)',), 110, 100, []), "kobold": (1, ('ApplySpellRES("UVRKOB",Myself)',), 110, 100, [])}


def fases(jogo):
    da = [(200, eval_(f'ActionOverride("{v.MARCA}{i}",{acao})')) for i, x in enumerate(GENTE.values()) for acao in ep.com_tracos(x[1], ep.partes(jogo))]
    le = [x for i in range(1, len(GENTE) + 1) for x in ((800, "e:SelectEngine(characterScreen)"), (1000, f"Infinity_OnPortraitLClick({i})"),
          (1600, f"uvLog('ficha {i} ' .. string.gsub(characters[currentID].classlevel.first.details, '\\n', ' '))"), (500, "e:SelectEngine(worldScreen)"))]
    return [(800, "uvLog('comeca')"), (6000, "uvLog('humanos')"), (3500, eval_("SaveGame(1)")), *da, (8000, "uvLog('racas')"), (200, eval_("AddexperienceParty(6000)")), (3000, "uvLog('pontos')"),
            (3500, eval_("SaveGame(1)")), *le, (500, "uvLog('acabou')")]


def julgar(nome, antes, depois, parte):
    """[o que nao bate]; antes e depois = ver.resumo() da pessoa nos dois saves"""
    _, _, comeco, quer, fim = GENTE[nome]
    exp = lambda x: [e[1] for e in x["efeitos"] if e[0] == 104]  # noqa: E731
    out = [] if exp(antes) == ([comeco] if comeco else []) else [f"no comeco, experiencia {exp(antes)}, o certo e {comeco}"]
    out += [] if exp(depois) == fim else [f"no fim, experiencia {exp(depois)}, o certo e {fim}"]
    out += [] if parte == quer else [f"a ficha mostra {parte}% do gravado, o certo e {quer}%"]
    if nome == "kobold" and [e[1:3] for e in depois["efeitos"] if e[0] == 0] != [(1, 0)]:
        out.append("sem o +1 de armadura")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a, ruins = ap.parse_args(argv), 0
    if not a.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        fichas = []
        for raca, *_ in GENTE.values():
            b = bytearray(pc.nua(molde, 2, 0, (1, 1)))
            g.sem_memorizadas(b)
            b[0x272] = raca
            struct.pack_into("<I", b, 0x18, 0)
            fichas.append((reg, bytes(b)))
        pasta = a.destino / "base"
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(a.base, pasta)
        gam = v.gam_de(pasta)
        gam.write_bytes(v.montar(gam.read_bytes(), fichas))
        for linhas in p.rodar(a.copia, a.destino, {"xp": fases(a.copia)}, {"xp": "log:UVREF.pontos foto:fim log:UVREF.acabou saves:save,2"}, base=pasta).values():
            # a ficha aberta por comando, sem o clique, desenha um quadro antes de o motor escolher a pessoa; com o clique (provar_subraca.py) o log sai limpo
            erros = [x for x in linhas if x.startswith("ERRO") and "attributeItems" not in x and "argument #1 to 'ipairs'" not in x]
            ruins += len(erros)
            print(*erros, sep="\n", end="")
    ps = sr.em_ordem((a.destino / "xp/save").glob("000000001-*"))
    if len(ps) < 2:
        print(f"{len(ps)} save(s), faltou")
        return 2
    log = (a.destino / "xp/jogo.log").read_text(errors="replace")
    antes, depois = ([b for _, b in list(ver.pessoas(v.gam_de(q).read_bytes()))[1:]] for q in (ps[0], ps[-1]))
    for nome, x, y in zip(GENTE, antes, depois, strict=True):
        tem, m = struct.unpack_from("<I", y, 0x18)[0], re.search(rf"ficha {list(GENTE).index(nome) + 1} .*?Experi\S+: (\d+)", log)
        parte = round(100 * int(m[1]) / tem) if m and tem else None
        f = julgar(nome, ver.resumo(x), ver.resumo(y), parte)
        ruins += bool(f)
        print(f"{nome}: " + ("; ".join(f) or f"certo, {parte}% de {tem}"))
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
