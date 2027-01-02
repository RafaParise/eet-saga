#!/usr/bin/env python3
"""provar_corpo_fica.py - P112 e P119, numa COPIA: o corpo proprio da raca nova continua depois de cada coisa que o jogo faz com a pessoa.

A passagem do BG1 a Dragonspear devolvia as racas novas ao corpo de humano (24/12/2026). Aqui cada passo e feito sozinho, com um save depois, para dizer QUAL deles troca.
Uso: python3 ferramentas/provar_corpo_fica.py COPIA DESTINO --base SAVE --equipe SAVE_COM_RACAS_NOVAS [--so-comparar]   (~3 min)
Saida 0 = ninguem mudou de corpo; 1 = mudou (diz o passo e a pessoa); 2 = a partida nao acabou.
"""
import argparse
import shutil
import signal
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from devolve import devolve, lembra  # noqa: E402
import gerar_corpo_fica as gf  # noqa: E402
import provar_reforma as r  # noqa: E402
import provar_volta as v  # noqa: E402

TODOS, CLASSICO, MORREM = range(1, 7), 0x5600, (2, 3)


def magia(nome, quem=TODOS):
    return " ".join(r.eval_(f'ActionOverride(Player{p},ApplySpellRES("{nome}",Myself))') for p in quem)


# (nome do save, folga em ms, Lua)
CASOS = [
    ("inicio", 4000, ""),  # montado em casos(): cada pessoa recebe a marca do corpo que tem; a primeira, o classico do BG1
    ("limpar", 4000, magia("clearcld")),
    ("ressuscitar-vivo", 5000, magia("bdresurr", range(2, 7))),
    ("dissipar", 5000, magia("bddispel")),
    ("restaurar", 5000, magia("bdrejuve")),
    ("dez-dias", 5000, r.eval_("AdvanceTime(TEN_DAYS)")),
    ("morrer", 7000, " ".join(r.eval_(f"ActionOverride(Player{p},Kill(Myself))") for p in MORREM)),
    ("reviver", 25000, " ".join(r.eval_(f'ActionOverride(Player1,ReallyForceSpellRES("{m}",Player{p}))') for p, m in ((2, "sppr504"), (3, "sppr712")))),
    ("campanha", 25000, r.eval_('MoveToCampaign("C#STSD")')),
]


def marcar(pessoas):
    """Lua que da a marca a cada um: na partida de verdade quem da e a janela de aparencia, na criacao"""
    marca = gf.ler_marcas()
    alvo = [CLASSICO] + [corpo for _, corpo in pessoas[1:]]
    return " ".join(r.eval_(f'ActionOverride(Player{i},ApplySpellRES("UVB{marca[x]:03d}",Myself))') for i, x in enumerate(alvo, 1))


def fases(inicio=""):
    out = []
    for nome, ms, x in CASOS:
        x = inicio if nome == "inicio" else x
        out += [(ms, x), (7000, r.eval_("SaveGame(1)"))]
    return out + [(1000, "uvLog('fim')")]


def lua(inicio=""):
    return (r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() uvLog('faz {i}.') {x} end}},\n" for i, (ms, x) in enumerate(fases(inicio), 1)) + "}\n")


def passos():
    """sem contar os saves: o jogo gira poucas gravacoes rapidas, e esperar a quinta copiava um save de outra hora"""
    return (v.ABRE + "".join((f"pula:UVREF.faz.{2 * i + 2}[.] " if n == "campanha" else f"log:UVREF.faz.{2 * i + 2}[.] " * 2) + f"espera:2 saves:{n},0 foto:{n} " for i, (n, _, _) in enumerate(CASOS)) + "log:UVREF.fim").split()


def equipe(save):
    """[(raca, corpo, morto)] da equipe no save"""
    g = v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    fichas = [g[p:p + t] for p, t in (struct.unpack_from("<II", g, o + 0x160 * i + 4) for i in range(n))]
    return [(c[0x272], struct.unpack_from("<I", c, 0x28)[0], bool(struct.unpack_from("<I", c, 0x20)[0] & 0xFC0)) for c in fichas]


def corpos(save):
    return [x[:2] for x in equipe(save)]


def mortes(mortos):
    """a prova so vale se quem devia morrer morreu e voltou (24/12: o Kill nao pegava e o passo saia 0)"""
    quer = {"morrer": set(MORREM), "reviver": set()}
    return [f"SEM PROVA em {n}: mortos {sorted(mortos[n])}, esperava {sorted(q)}" for n, q in quer.items() if n in mortos and mortos[n] != q]


def comparar(lidos):
    """so diz a primeira vez que cada pessoa muda"""
    ruim, nomes = [], list(lidos)
    for antes, depois in zip(nomes, nomes[1:]):
        for i, (a, d) in enumerate(zip(lidos[antes], lidos[depois])):
            if a != d:
                ruim.append(f"{depois}: pessoa {i + 1} (raca {a[0]}) corpo {a[1]:#x} -> {d[1]:#x}")
        if len(lidos[antes]) != len(lidos[depois]):
            ruim.append(f"{depois}: {len(lidos[antes])} -> {len(lidos[depois])} na equipe")
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    onde = a.destino / "partida"
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        if alvo.exists():
            sys.exit("outra prova esta usando esta copia")
        shutil.rmtree(a.destino, ignore_errors=True)
        base = a.destino / "base"
        shutil.copytree(a.base, base)
        gam = v.gam_de(base)
        gam.write_bytes(v.montar(gam.read_bytes(), v.criados(v.gam_de(a.equipe).read_bytes()), marca=False))
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            alvo.write_text(lua(marcar(corpos(base))), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8")).encode("utf-8"))
            v.partida(a.copia, onde, base, "uvN=1", passos(), ["--sem-depuracao"])
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    lidos, mortos = {}, {}
    for nome, _, _ in CASOS:
        s = v.ultimo(onde / nome)
        if not s:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            break
        lidos[nome] = corpos(s)
        mortos[nome] = {i for i, x in enumerate(equipe(s), 1) if x[2]}
    ruim = comparar(lidos)
    if lidos.get("inicio", [(0, CLASSICO)])[0][1] != CLASSICO:
        ruim.append("a magia da marca nao deu o corpo a primeira pessoa")
    sem = mortes(mortos)
    print(*sem, *ruim or [f"{len(lidos)} paradas, ninguem mudou de corpo"], sep="\n")
    return 1 if ruim else 2 if sem or len(lidos) < len(CASOS) else 0


if __name__ == "__main__":
    sys.exit(main())
