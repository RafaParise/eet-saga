#!/usr/bin/env python3
"""provar_cancelar_dupla.py - P69, numa COPIA com o univo_eet 640: escolher a classe dupla e desistir nao pode mudar NADA na ficha.

O jogo original apaga todas as estrelas de pericia nesse caminho (escolher a classe e Cancelar), para sempre; o componente as devolve.
Quatro humanos de nivel 8: guerreiro e clerigo com magias (um cancela na tela das pericias, outro na confirmacao); mago com magias, que cancela; e guerreiro que escolhe
clerigo, volta (a tela fecha e devolve), abre de novo, escolhe ladrao e CONFIRMA (as estrelas antigas tem de continuar guardadas).
Uso: python3 ferramentas/provar_cancelar_dupla.py COPIA_DO_JOGO DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar] [--sem-depuracao]   (~1,5 min, duas partidas ao mesmo tempo)
Saida 0 = quem cancelou ficou igual e quem trocou de ideia guardou as estrelas; 1 = nao; 2 = a partida nao acabou.
"""
import argparse
import concurrent.futures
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
import provar_tela_dupla as t  # noqa: E402
import provar_volta as v  # noqa: E402

G, M, C, L = t.GUERREIRO, t.MAGO, t.CLERIGO, t.LADRAO
# (classe, o que escolhe, telas que avanca antes de cancelar, confirma)
CASOS = ((G, (M,), 0, False), (C, (M,), 2, False), (M, (G,), 1, False), (G, (C, L), 1, True))
PARTIDAS = ((0, 1), (2, 3))
t.ESTRELAS[C] = {97: (1, 0), q.CAJADO: (1, 0)}


def mago(ficha):
    """a ficha de um clerigo com as magias trocadas por 12 de mago, 4 na memoria"""
    b = bytearray(ficha)
    ko, _, io, _, mo, _ = struct.unpack_from("<6I", b, 0x2A0)
    for i in range(12):
        struct.pack_into("<8sHH", b, ko + 12 * i, f"SPWI1{i + 1:02d}".encode(), 0, 1)
    for i in range(17):
        nivel, _, _, tipo, _, _ = struct.unpack_from("<4H2I", b, io + 16 * i)
        n = 4 if (nivel, tipo) == (0, 1) else 0
        struct.pack_into("<HH", b, io + 16 * i + 2, n, n)
        struct.pack_into("<II", b, io + 16 * i + 8, 0, n)
    for i in range(4):
        struct.pack_into("<8sI", b, mo + 12 * i, f"SPWI1{i + 1:02d}".encode(), 1)
    struct.pack_into("<I", b, 0x2A4, 12)
    struct.pack_into("<I", b, 0x2B4, 4)
    return bytes(b)


def fases(casos):
    out = [(6000, r.eval_("SaveGame(1)"))]
    for i in casos:
        _, escolhas, telas, confirma = CASOS[i]
        out += [(1000, "e:SelectEngine(characterScreen)"), (1500, f"Infinity_OnPortraitLClick({i + 1})"),
                (1500, "uvGuarda() uvDuplaGuarda() characterScreen:OnDualClassButtonClick()")]
        for k, nova in enumerate(escolhas):
            if k:
                out += [(2500, "createCharScreen:OnCancelButtonClick() uvPasso('mudou de ideia')"),
                        (1500, "uvLog('fechou ' .. tostring(e:GetActiveEngine() ~= createCharScreen)) uvGuarda() uvDuplaGuarda() characterScreen:OnDualClassButtonClick()")]
            out += [(1000, "createCharScreen:OnMenuButtonClick()"), (1000, f"uvEscolhe({nova})"),
                    (1200, "Infinity_PopMenu() createCharScreen:OnDoneButtonClick() uvPasso('classe')")]
        out += [(1000, "uvAvanca()"), (1000, "uvPronto()")] * telas
        out.append((1500, "createCharScreen:OnDoneButtonClick() uvPasso('saiu')" if confirma else "uvDesiste()"))
        out += [(3000, "uvLog('ficha')"), (1500, "e:SelectEngine(worldScreen)")]
    return out + [(6000, r.eval_("SaveGame(1)")), (1000, "uvLog('fim')")]


def passos(casos):
    n, t_ = len(fases(casos)), v.ABRE + "log:UVREF.fase.1[.] saves:antes,1 "
    return (t_ + "".join(f"log:UVREF.fase.{k}[.] " for k in range(6, n - 1, 6)) + f"log:UVREF.fase.{n - 1}[.] saves:depois,2 foto:fim").split()


def conferir(caso, x, y):
    ruim = []
    if caso[3]:
        antigas = {p: a for p, (a, _) in q.ler_pericias(x)[0].items()}
        depois = q.ler_pericias(y)[0]
        return [f"trocou de ideia e perdeu a pericia {p}: {a} -> {depois.get(p)}" for p, a in antigas.items() if max(depois.get(p, (0, 0))) < a]
    a, b = v.c.ler_cre(x), v.c.ler_cre(y)
    ruim += [f"{k}: sumiu {dict(a[k] - b[k])}, sobrou {dict(b[k] - a[k])}" for k in ("sabe", "memo") if a[k] != b[k]]
    ruim += [f"{k}: {a[k]} -> {b[k]}" for k in ("niveis", "atributos", "xp", "vida", "vida max") if a[k] != b[k]]
    pa, pb = (q.ler_pericias(z)[0] for z in (x, y))
    if pa != pb:
        ruim.append(f"pericias {pa} -> {pb}")
    if x[0x10:0x260] != y[0x10:0x260] or x[0x273] != y[0x273]:
        ruim.append("numeros da ficha mudaram: " + ", ".join(hex(i) for i in range(0x10, 0x260) if x[i] != y[i]))
    return ruim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--sem-depuracao", action="store_true", help="partida normal, sem o modo de depuracao")
    a = ap.parse_args(argv)
    extras = ["--sem-depuracao"] if a.sem_depuracao else []
    if not a.so_comparar:
        if not a.copia.resolve().name.startswith("_prova"):
            sys.exit("so roda numa copia chamada _prova-*: mexe no override")
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(a.base, a.destino / "base")
        gam = v.gam_de(a.destino / "base")
        equipe = v.criados(v.gam_de(a.equipe).read_bytes())
        guerreiro, clerigo = (next(x for x in equipe if x[1][0x273] == k) for k in (G, C))
        molde = {G: guerreiro[1], C: clerigo[1], M: mago(clerigo[1])}
        gam.write_bytes(v.montar(gam.read_bytes(), [(guerreiro[0], t.pura(molde[k[0]], k[0])) for k in CASOS]))
        menu, alvo = a.copia / "override" / "ui.menu", a.copia / "override" / r.LUA
        original = lembra(menu)
        from uma_saida import uma_saida
        signal.signal(signal.SIGTERM, uma_saida)
        try:
            t.PARTIDAS, t.fases = PARTIDAS, fases
            alvo.write_text(t.lua(), encoding="utf-8")
            menu.write_bytes(r.gancho(original.decode("utf-8"), {**d.GANCHOS, "name 'CHARGEN_DUALCLASS'": "uvTick()"}).encode("utf-8"))
            with concurrent.futures.ThreadPoolExecutor(2) as x:
                list(x.map(lambda i: v.partida(a.copia, a.destino / f"partida{i}", a.destino / "base", f"p{i}", passos(PARTIDAS[i]), extras), range(len(PARTIDAS))))
        finally:
            devolve(menu, original)
            alvo.unlink(missing_ok=True)
    ruim = []
    for i, casos in enumerate(PARTIDAS):
        antes, depois = (t.fichas(a.destino / f"partida{i}" / x) for x in ("antes", "depois"))
        if len(depois) < len(CASOS):
            print(f"SEM PROVA: a partida {i} nao chegou ao fim")
            return 2
        for j in casos:
            defeitos = conferir(CASOS[j], antes[j], depois[j])
            sabe = v.c.ler_cre(antes[j])
            print(f"caso {j} {CASOS[j]}: sabe {sum(sabe['sabe'].values())} magias, {sum(sabe['memo'].values())} na memoria;", q.ler_pericias(antes[j])[0], "->", q.ler_pericias(depois[j])[0])
            ruim += [f"caso {j}: {x}" for x in defeitos]
    print(*ruim or ["quem cancelou ficou igual; quem trocou de ideia guardou as estrelas"], sep="\n")
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
