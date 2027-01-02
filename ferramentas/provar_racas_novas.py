#!/usr/bin/env python3
"""provar_racas_novas.py - P111, P112, numa COPIA: o que cada raca nova recebe em jogo, contra docs/racas-jogaveis.json: raca, vida, CA, efeitos, poderes por nivel, sol e sombra.

Tres partidas ao mesmo tempo, cinco pessoas cada; o save e lido depois. Saida 0 = tudo igual ao livro.
Uso: python3 ferramentas/provar_racas_novas.py COPIA DESTINO --base SAVE --equipe SAVE [--so d] [--so-comparar]
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import enxuga_pacotes as ep  # noqa: E402
import gerar_racas as gr  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_volta as v  # noqa: E402
import ver_ficha_raca as ver  # noqa: E402
from provar_reforma import eval_  # noqa: E402
import saves_rapidos as sr  # noqa: E402

CASOS = {"a": [("orc", 1), ("goblin", 1), ("hobgoblin", 1), ("kobold", 1), ("gnoll", 1)],
         "b": [("bugbear", 1), ("meio-ogro", 1), ("ogro", 1), ("ogro mago", 5), ("humano", 5)],
         "c": [("ogro mago", n) for n in (1, 2, 3, 4)] + [("humano", 1)],
         "d": [("pixie", 1), ("homem-lagarto", 1), ("minotauro", 1), ("humano", 1)]}
USA = {"ogro mago": "UVOINV", "pixie": "UVPINV", **{n: x[0] + "S" for n, x in gr.NATURAL.items()}}  # o poder que cada uma lanca em si na prova
VIDA = 40


def fases(gente, tracos=None):
    """tracos = ep.partes(copia): desde o 2870 a magia da raca e so a casca, e cada traco (vida, CA, visao, poder) se aplica a parte (02/01/2027)"""
    cada = lambda acao: [(200, eval_(f'ActionOverride("{v.MARCA}{i}",{acao(*x)})')) for i, x in enumerate(gente)]  # noqa: E731
    da = [(200, eval_(f'ActionOverride("{v.MARCA}{i}",{acao})')) for i, (n, _) in enumerate(gente) if n != "humano"
          for acao in ep.com_tracos([f'ApplySpellRES("UVR{gr.RACAS[n][0]}",Myself)'], tracos or {})]
    usa = [z for z, (n, k) in zip(cada(lambda n, _: f'SpellRES("{USA.get(n)}",Myself)'), gente) if n in USA and (n != "ogro mago" or k > 1)]
    return ([(800, "uvLog('comeca')")] + da + [(200, eval_("DayNight(NOON)")), (9000, "uvLog('dia')"), (3500, eval_("SaveGame(1)"))] + usa + [(9000, "uvLog('usou')")]
            + [(200, eval_("DayNight(MIDNIGHT)")), (15000, "uvLog('noite')"), (3500, eval_("SaveGame(1)")), (500, "uvLog('acabou')")])


def conferir(nome, nivel, dia, noite):
    """[o que nao bate]; dia e noite = ver.resumo() da mesma pessoa"""
    folego = [x["prontas"].count("UVFI01") for x in (dia, noite)]
    dia, noite = ({**x, "prontas": cl.sem_os_da_classe(x["prontas"], nivel)} for x in (dia, noite))
    if nome == "humano":  # o controle: raca 1, nada de raca, e nenhum poder de classe acima do nivel
        return [f"humano mudou: {x}" for x in (dia, noite) if x["raca"] != 1 or x["prontas"] or any(e[0] in (98, 171, 178) or e[0] == 278 and (nivel < 5 or e[1] < 0) for e in x["efeitos"])] + (
            [f"os tres Retomar o folego do guerreiro: {folego}"] if folego != [3, 3] else [])
    r, out = gr.dados()[nome], []
    ops = lambda x, op: [e for e in x["efeitos"] if e[0] == op]  # noqa: E731
    def exige(o_que, tem, quer):
        if tem != quer:
            out.append(f"{o_que}: {tem}, o certo e {quer}")
    exige("raca", dia["raca"], gr.RACAS[nome][1])
    exige("vida a mais", dia["vida"][1] - VIDA, r["vida_nivel_1"])  # o motor soma no maximo da ficha, nao deixa efeito
    exige("CA natural", [e[1:3] for e in ops(dia, 0)], ([(r["ca"], 16)] if r["ca"] < 10 else []) + ([(-1, 0)] if gr.grande(r) else [(1, 0)] if nome == "kobold" else []))
    exige("infravisao", len(ops(dia, 63)), int(any("infravisao" in x for x in r["outros"])))
    exige("experiencia", [e[1:3] for e in ops(dia, 104)], [(50, 2)] if nome in ("ogro mago", "pixie") else [])
    tamanho = [-1] if gr.grande(r) else []  # 2540: o preco do tamanho vale de dia e de noite
    exige("sol de dia", [e[1] for e in ops(dia, 278) if e[1] < 0], tamanho + ([-1] if nome in gr.SOL else []))
    exige("sol de noite", [e[1] for e in ops(noite, 278) if e[1] < 0], tamanho)
    exige("contra gnomo e anao", sorted(e[1:3] for e in ops(dia, 178)), [(4, 4), (6, 4)] if nome in ("ogro", "meio-ogro") else [])
    if nome == "pixie":
        exige("poderes", sorted(dia["prontas"]), gr.natos(nome))
        exige("poderes depois de gastar a invisibilidade", sorted(noite["prontas"]), [x for x in gr.natos(nome) if x != "UVPINV"])
        exige("invisivel", bool(ops(noite, 20)), True)
    if nome in gr.NATURAL:
        cod = gr.NATURAL[nome][0]
        exige("botao do ataque natural", sorted(dia["prontas"]), gr.natos(nome))
        exige("botao de recolher depois de usar", sorted(noite["prontas"]), sorted([cod + "R", *gr.pr.ao_nascer(nome)]))
        exige("arma natural na mao", (cod + "S" in dia["itens"], cod + "S" in noite["itens"]), (False, True))
    if nome not in gr.NATURAL and nome not in ("pixie", "ogro mago"):
        exige("poder da raca", sorted(dia["prontas"]), gr.natos(nome))  # P374
    if nome == "orc":
        exige("vigor incansavel", [e[1] for e in ops(dia, 208)], [1])
    if nome == "minotauro":
        exige("imune a labirinto", [e[2] for e in ops(dia, 101)], [213])
    if nome == "ogro mago":
        quer = sorted(m for n, ps in gr.PODERES.items() if n <= nivel for m, _, _ in ps)
        exige("poderes", sorted(dia["prontas"]), quer)
        exige("poderes depois de usar a invisibilidade", sorted(noite["prontas"]), quer)
        exige("regeneracao", [e[1:3] for e in ops(dia, 98)], [(6, 3)] if nivel >= 3 else [])
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--so", nargs="+", choices=sorted(CASOS), default=sorted(CASOS), help="so estes casos")
    a, ruins = ap.parse_args(argv), 0  # erro de Lua tambem reprova
    casos = {c: CASOS[c] for c in a.so}
    if not a.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        bases, tracos = {}, ep.partes(a.copia)
        for caso, gente in casos.items():
            fichas = []
            for _, nivel in gente:
                b = bytearray(pc.nua(molde, 2, 0, (nivel, 1)))
                g.sem_memorizadas(b)
                struct.pack_into("<HH", b, 0x24, VIDA, VIDA)
                struct.pack_into("<I", b, 0x18, (0, 2000, 4000, 8000, 16000)[nivel - 1])
                fichas.append((reg, bytes(b)))
            pasta = a.destino / f"base-{caso}"
            shutil.rmtree(pasta, ignore_errors=True)
            shutil.copytree(a.base, pasta)
            gam = v.gam_de(pasta)
            gam.write_bytes(v.montar(gam.read_bytes(), fichas))
            bases[caso] = pasta
        for caso, linhas in p.rodar(a.copia, a.destino, {c: fases(x, tracos) for c, x in casos.items()}, dict.fromkeys(casos, "log:UVREF.usou foto:dia log:UVREF.acabou foto:noite saves:save,2"), base=bases).items():
            erros = [f"{caso}: {x}" for x in linhas if x.startswith("ERRO")]
            ruins += len(erros)
            print(*erros, sep="\n")
    for caso, gente in casos.items():
        ps = sr.em_ordem((a.destino / caso / "save").glob("000000001-*"))
        if len(ps) < 2:
            print(f"{caso}: {len(ps)} save(s), faltou")
            ruins += 1
            continue
        dia, noite = ([ver.resumo(b) for _, b in list(ver.pessoas(v.gam_de(q).read_bytes()))[1:]] for q in (ps[0], ps[-1]))
        for (nome, nivel), x, y in zip(gente, dia, noite, strict=True):
            f = conferir(nome, nivel, x, y)
            ruins += bool(f)
            print(f"{nome} nivel {nivel}: " + ("; ".join(f) or "igual ao livro"))
    return int(bool(ruins))


if __name__ == "__main__":
    sys.exit(main())
