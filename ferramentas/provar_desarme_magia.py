#!/usr/bin/env python3
"""provar_desarme_magia.py - P275, em partida, numa COPIA com o componente 1800: a biblioteca desarme.so

Na Torre de Durlag (BG0514), com o clerigo da equipe (nivel 8, sem pericia de ladrao):
  (1) sem revelar, a tentativa nao acha nada e nada muda;
  (2) Achar Armadilhas revela o bau e da cinco tentativas; com pericia 34 e o dado em 90, falha no bau, sem experiencia;
  (3) na teia (magica) a tentativa nao mexe, e Dissipar Magia desfaz, sem experiencia;
  (4) na esmagadora (mecanica) Dissipar Magia nao mexe, e a tentativa com o dado em 10 desarma, com experiencia (uma vez so).
Uso: python3 provar_desarme_magia.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar]     ~3 min
Saida 0 = os quatro; 1 = algum nao; 2 = sem prova
"""
import argparse
import os
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path.home() / "Projetos/univo-core/entregas-eet"))
import convidados  # noqa: E402
import desarme  # noqa: E402
import provar_desarme as d  # noqa: E402

QUEM, VAGA = d.QUEM, d.VAGA
BAU, TEIA, ESMAGA = ("Chest02", (3016, 719)), ("webtrap1", (2008, 1251)), ("crushtrap2", None)
PARADAS = ("antes", "revelou", "falhou", "dissipou", "desarmou")


def fases(esmaga, perto):
    ev = d.r.eval_

    def vai(x, y):
        return (3000, True, ev(f'ActionOverride("{QUEM}",ClearActions(Myself))') + " " + ev(f'ActionOverride("{QUEM}",JumpToPoint([{x}.{y}]))') + " " + ev(f"MoveViewPoint([{x}.{y}],INSTANT)"))

    def lanca(spl, x, y, ms=7000):
        return (ms, True, ev(f'ActionOverride("{QUEM}",ReallyForceSpellPointRES("{spl}",[{x}.{y}]))'))
    acha = (9000, True, ev(f'ActionOverride("{QUEM}",ApplySpellRES("SPPR205",Myself))'))
    salva = (6000, True, ev("SaveGame(1)"))
    mata = " ".join([ev("Kill(NearestEnemyOf(Player1))"), ev(f'ActionOverride("{QUEM}",Kill(NearestEnemyOf(Myself)))')] * 10)
    imune = " ".join(ev(f'ActionOverride(Player{i},ApplySpellRES("{d.MINIMA}",Myself))') for i in range(1, 7))
    b, t = BAU[1], TEIA[1]
    return [(3000, True, imune), (12000, True, f"game:SelectAll() uvC:MoveToArea('{d.AREA}')"), (3000, True, mata), (9000, True, mata),
            vai(*b), lanca("UVDESAR", *b), salva,  # 7: antes
            acha, salva,  # 9: revelou
            lanca("UVDESAR", *b), salva,  # 11: falhou
            (vai(*t)[0], True, vai(*t)[2] + " " + mata), acha, lanca("UVDESAR", *t), *[lanca("SPPR303", *t, 5000)] * 5, salva,  # 20: dissipou
            vai(*perto), acha, lanca("SPPR303", *esmaga, 5000), *[lanca("UVDESAR", *esmaga)] * 3, salva, (1000, False, "uvLog('fim')")]  # 27: desarmou


def passos():
    out, n = d.v.ABRE + "log:UVREF.fase.2[.] ", 0
    fotos = {15: "recusou", 16: "dissipar1", 17: "dissipar2"}  # a fala aparece no texto do jogo
    for quantos, (fase, nome) in enumerate(zip((7, 9, 11, 20, 27), PARADAS), 1):
        for f in sorted({*range(n + 5 if n else 5, fase, 4), *(k for k in fotos if n < k < fase)}):
            out += f"log:UVREF.fase.{f}[.] " + (f"foto:{fotos[f]} " if f in fotos else "")
        out += f"log:UVREF.fase.{fase}[.] saves:{nome},{quantos} foto:{nome} "
        n = fase
    return out.split()


def tentativas(save):
    """quantas UVDESAR o clerigo tem memorizadas"""
    g = d.v.gam_de(save).read_bytes()
    o, n = struct.unpack_from("<II", g, 0x20)
    for q in range(o, o + 352 * n, 352):
        if struct.unpack_from("<H", g, q + 2)[0] == VAGA:
            c, t = struct.unpack_from("<II", g, q + 4)
            o2, n2 = struct.unpack_from("<II", g, c + 0x2B0)
            return sum(g[c + o2 + 12 * i:c + o2 + 12 * i + 8].split(b"\0")[0].upper() == b"UVDESAR" and struct.unpack_from("<I", g, c + o2 + 12 * i + 8)[0] & 1 for i in range(n2))
    return -1


def comparar(s, log):
    """[defeito]; s = {parada: {xp, vida, armada, revelada, mortos, tem}}"""
    ruim, bau, teia, esm = [], BAU[0], TEIA[0], ESMAGA[0]
    if any(x["mortos"] for x in s.values()) or any(s["antes"]["armada"].get(q) != 1 for q in (bau, teia, esm)):
        return [f"SEM PROVA: morto na equipe ou armadilha ja desarmada: { {q: s['antes']['armada'].get(q) for q in (bau, teia, esm)} }"]
    if not log or not log[0].startswith("entrou"):
        return ["SEM PROVA: a biblioteca nao entrou no jogo"]
    xp = {n: x["xp"][VAGA] for n, x in s.items()}

    def tem(padrao):
        return any(re.match(padrao, x, re.I) for x in log)
    for certo, texto in ((not s["antes"]["revelada"][bau] and tem("nada - "), "sem revelar, a tentativa devia dizer que nao ha nada"),
                         (s["revelou"]["revelada"][bau] and s["revelou"]["tem"] == desarme.TENTATIVAS, f"Achar Armadilhas: revelada {s['revelou']['revelada'][bau]}, tentativas {s['revelou']['tem']}"),
                         (tem(rf"erra {bau} 34 90") and tem(rf"fim {bau} ") and xp["falhou"] == xp["revelou"], f"bau: devia tentar com 34, tirar 90 e falhar sem experiencia ({xp['revelou']} -> {xp['falhou']})"),
                         (tem(rf"nada {teia} "), "a teia, magica, devia recusar a tentativa"),
                         (tem(rf"desfez {teia} ") and not s["dissipou"]["armada"][teia], "Dissipar Magia nao desfez a teia"),
                         (s["dissipou"]["armada"][esm] == 1 and not tem(rf"(desfez|resistiu) {esm} "), "Dissipar Magia mexeu na mecanica"),
                         (tem(rf"acerta {esm} 34 10") and not s["desarmou"]["armada"][esm], "a tentativa com 10 no dado nao desarmou a esmagadora"),
                         (xp["desarmou"] > xp["dissipou"], f"desarmar nao deu experiencia ({xp['dissipou']} -> {xp['desarmou']})")):
        if not certo:
            ruim.append(texto)
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    anot = a.destino.parent / (a.destino.name + "-biblioteca.txt")
    if not a.so_comparar:
        from lojas_itens import Leitor
        are = Leitor(a.copia).ler(d.AREA.lower(), "are")
        o, n = struct.unpack_from("<I", are, 0x5C)[0], struct.unpack_from("<H", are, 0x5A)[0]
        caixa = next(struct.unpack_from("<4h", are, p + 0x22) for p in range(o, o + 0xC4 * n, 0xC4) if are[p:p + 32].split(b"\0")[0].decode("latin-1").lower() == ESMAGA[0])
        lanca = next(struct.unpack_from("<2H", are, p + 0x70) for p in range(o, o + 0xC4 * n, 0xC4) if are[p:p + 32].split(b"\0")[0].decode("latin-1").lower() == ESMAGA[0])
        meio = ((caixa[0] + caixa[2]) // 2, (caixa[1] + caixa[3]) // 2)
        perto = (meio[0], caixa[3] + 40)
        print("esmagadora", caixa, "meio", meio, "parado em", perto, "lanca de", lanca)
        spls = {a.copia / "override" / f"{d.MINIMA}.SPL": d.magia(208, 1)}
        if any(x.exists() for x in spls) or not a.copia.resolve().name.startswith("_prova"):
            print("SEM PROVA: so numa copia _prova-*, e sem outra prova destas em curso")
            return 2
        anot.unlink(missing_ok=True)
        os.environ["UVABRIU_SO"] = f"{convidados.compilar()} {desarme.compilar()}"
        os.environ.update(UVDESARME_LOG=str(anot), UVDESARME_DADO="90 10")
        fs = fases(meio, perto)
        lua = d.r.MOTOR + "uvP = {\n" + "".join(f"  {{{ms}, function() {d.p.PRONTO if mundo else ''}{x} end}},\n" for ms, mundo, x in fs) + "}\n"
        try:
            for x, b in spls.items():
                x.write_bytes(b)
            d.p.jogar(a, lua, passos(), 5)
        finally:
            for x in spls:
                x.unlink(missing_ok=True)
    registro = a.destino / "partida" / "jogo.log"
    if not registro.is_file():
        print(f"SEM PROVA: não há jogo.log em {registro.parent}")
        return 2
    print(*re.findall(r"UVREF ERRO.*", (a.destino / "partida" / "jogo.log").read_text(encoding="utf-8", errors="replace")), sep="\n")
    log = anot.read_text(encoding="utf-8", errors="replace").splitlines() if anot.is_file() else []
    print("biblioteca:", *log, sep="\n  ")
    s = {}
    for nome in PARADAS:
        x = d.v.ultimo(a.destino / "partida" / nome)
        if not x:
            print(f"SEM PROVA: a partida nao chegou a {nome}")
            return 2
        s[nome] = {**d.ler(x), "tem": tentativas(x)}
        print(nome, "xp", s[nome]["xp"][VAGA], "vida", s[nome]["vida"][VAGA], "tentativas", s[nome]["tem"], {q: (s[nome]["armada"].get(q), s[nome]["revelada"].get(q)) for q in (BAU[0], TEIA[0], ESMAGA[0])})
    ruim = comparar(s, log)
    print(*ruim or ["quem revela tenta a mecanica, Dissipar Magia desfaz a magica, e cada uma so a sua"], sep="\n")
    return 2 if any(x.startswith("SEM PROVA") for x in ruim) else int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
