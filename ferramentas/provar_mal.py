#!/usr/bin/env python3
"""provar_mal.py - P336, componente 2290, em partida: a Detectar o Mal (spwi202 e sppr104) que dura e diz o grau.

Uma cena, cinco saves. O grau se le na ficha: o texto vem junto da trava de um turno (206), posta por uvdmal1 a 4. A foto mostra o texto.
  antes      ninguem tem grau
  lancou     cada maligno com o grau do nivel (4 fraco, 5 moderado, 15 forte, 16 esmagador), o neutro na luta tambem, e ele segue neutro na luta; bom, neutro, invisivel e os da equipe, sem grau
  chegou     o maligno criado depois do lancamento recebe o dele (nivel 10, forte): e o pulso
  acabou     nivel 1 = 30 s: quem chega depois nao recebe, nem quando um INIMIGO lanca a magia
  fim        prazos: mago 9 (lancada duas vezes, uma so valendo), sacerdote 9 e a do saber do bardo (um turno a mais); a do inimigo nao dura
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_mal.py COPIA DESTINO [--so-comparar]     ~1,5 min; COPIA ja com o 2290
Saida 0 = tudo como a regra; 1 = algo diferente; 2 = falta prova.
"""
import argparse
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import conferir_magias_que_valem as c  # noqa: E402
import provar_detectar as d  # noqa: E402
import provar_resistencias as q  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

E = q.E
MAU, BOM, NEUTRO = {0x27B: 0x33}, {0x27B: 0x11}, {0x27B: 0x22}
EQUIPE, NEM_AI, INIMIGO = {0x270: 2}, {0x270: 128}, {0x270: 255}
CLASSE = lambda k, n: {0x273: k, 0x234: n}  # noqa: E731  1 mago, 2 guerreiro, 3 clerigo, 5 bardo
SOME = ((20, 0, 0),)
#       bicho: (ficha, efeitos permanentes)
GENTE = {"uvqa": (EQUIPE | MAU | CLASSE(1, 1), ()), "uvqr": (EQUIPE | MAU | CLASSE(1, 9), ()), "uvqs": (EQUIPE | BOM | CLASSE(3, 9), ()), "uvqb": (EQUIPE | BOM | CLASSE(5, 9), ()),
         "uvqh": (INIMIGO | BOM | CLASSE(1, 9), ()), "uvqe1": (INIMIGO | MAU | CLASSE(2, 4), ()), "uvqe2": (INIMIGO | MAU | CLASSE(2, 5), ()), "uvqe3": (INIMIGO | MAU | CLASSE(2, 15), ()),
         "uvqe4": (INIMIGO | MAU | CLASSE(2, 16), ()), "uvqe5": (NEM_AI | MAU | CLASSE(2, 1), ()), "uvqg": (INIMIGO | BOM | CLASSE(2, 10), ()), "uvqn": (INIMIGO | NEUTRO | CLASSE(2, 10), ()),
         "uvqi": (INIMIGO | MAU | CLASSE(2, 10), SOME), "uvqe6": (INIMIGO | MAU | CLASSE(2, 10), ()), "uvqe7": (INIMIGO | MAU | CLASSE(2, 10), ())}
COMECO = tuple(n for n in GENTE if n not in ("uvqe6", "uvqe7"))
SAVES = ("antes", "lancou", "chegou", "acabou", "fim")
TODOS = {"uvqa": 0, "uvqr": 0, "uvqe1": 1, "uvqe2": 2, "uvqe3": 3, "uvqe4": 4, "uvqe5": 1, "uvqg": 0, "uvqn": 0, "uvqi": 0}
#        save: {bicho: grau}
GRAU = {"antes": dict.fromkeys(TODOS, 0), "lancou": TODOS, "chegou": {"uvqe6": 3, "uvqi": 0, "uvqr": 0}, "acabou": {"uvqe7": 0}, "fim": {"uvqi": 0, "uvqr": 0, "uvqg": 0}}
PRAZO = {"lancou": {"uvqa": 30}, "acabou": {"uvqa": 0, "uvqh": 0}, "fim": {"uvqr": 270, "uvqs": 330, "uvqb": 330, "uvqh": 0}}


def montar(molde):
    return {f"{n}.cre": bytes(q.bicho(molde, n, ficha, efs, None)) for n, (ficha, efs) in GENTE.items()}


def fases():
    onde = d.lugares(GENTE)
    nasce = lambda *ns: " ".join(E(f'ActionOverride(Player1,CreateCreature("{n}",[{onde[n][0]}.{onde[n][1]}],0))') for n in ns)  # noqa: E731
    lanca = lambda n, m: E(f'ActionOverride("{n}",ReallyForceSpellRES("{m}",Myself))')  # noqa: E731
    s = lambda: E("SaveGame(1)")  # noqa: E731
    # (folga DEPOIS, acao)
    return [(800, "uvLog('comeca')"), (3000, nasce(*COMECO)), (300, "uvLog('criados')"), (2000, s()),
            (1200, lanca("uvqa", "spwi202")), (1200, "uvLog('texto')"), (2000, s()), (8000, nasce("uvqe6")), (1500, s()),  # 14 s
            (19000, "uvLog('meio')"), (1000, nasce("uvqe7")), (7500, lanca("uvqh", "spwi202")), (2000, s()),  # nasce aos 33 s: venceu aos 30
            (7000, " ".join([lanca("uvqr", "spwi202"), lanca("uvqs", "sppr104"), lanca("uvqb", "uvba051")])), (1500, lanca("uvqr", "spwi202")),
            (100, "uvLog('lancado')"), (2500, s()), (800, "uvLog('salvo.')"), (400, "uvLog('fim')")]


def julgar(saves):
    """[(certo?, texto)]"""
    out = []
    for (t, vivos), nome in zip(saves, SAVES):
        for n, quer in GRAU[nome].items():
            tem = [k for k in range(1, 5) if d.marcado(vivos[n], f"uvdmal{k}")] if n in vivos else None
            out.append((None if tem is None else tem == [quer] * bool(quer), f"{nome}: {n} {'sumiu' if tem is None else 'com grau ' + str(tem)}; a regra da {quer or 'nenhum'}"))
        for n, quer in PRAZO.get(nome, {}).items():
            ps = [round(p / 15 - t) for _, p in d.efeitos(vivos[n], 272)] if n in vivos else []
            out.append((None if n not in vivos else len(ps) == bool(quer) and all(quer - 22 <= p <= quer for p in ps), f"{nome}: {n} com {len(ps)} pulso(s), faltando {ps} s de {quer}"))
        if nome == "lancou":
            lado = vivos["uvqe5"][0x270] if "uvqe5" in vivos else None
            out.append((None if lado is None else lado == 128, f"{nome}: o que nao era inimigo esta com lado {lado}; a regra da 128"))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    a.copia = a.copia.resolve()
    if not a.copia.name.startswith("_prova") or a.copia.name == "_prova-congelada":
        ap.error("so em copia _prova-*, nunca na congelada")
    if not a.so_comparar:
        if fs := c.mal(Leitor(a.copia)):
            print(f"a copia nao tem a Detectar o Mal do 2290: {fs[0]}")
            return 2
        base, over = a.destino / "base", a.copia / "override"
        shutil.rmtree(a.destino, ignore_errors=True)
        shutil.copytree(q.p.BASE, base)
        gam = q.v.gam_de(base)
        gam.write_bytes(q.mm.forte(gam.read_bytes()))
        arq = montar(q.mm.alvo(q.mm.gm.Leitor(a.copia), "a"))
        ha = {x.name.lower() for x in over.iterdir()}
        if ruim := [n for n in arq if n.lower() in ha]:
            sys.exit(f"outra prova esta usando esta copia: {ruim[:3]}")
        try:
            for n, b in arq.items():
                (over / n).write_bytes(b)
            vigia = "log:UVREF.texto foto:texto log:UVREF.meio saves:s1,3 log:UVREF.lancado log:UVREF.lancado log:UVREF.salvo[.] saves:s0,0 log:UVREF.fim"
            for y in q.p.rodar(a.copia, a.destino, {"det": fases()}, {"det": vigia}, base=base, juntos=1)["det"]:
                if y.startswith(("ERRO", "nao")):
                    print(y)
        finally:
            for n in arq:
                (over / n).unlink(missing_ok=True)
    ss = d.ler_saves(a.destino / "det")
    print("saves aos", [t - ss[0][0] for t, _ in ss], "s")
    if len(ss) != len(SAVES):
        print(f"SEM PROVA: {len(ss)} saves de {len(SAVES)}")
        return 2
    fim = julgar(ss)
    for ok, texto in fim:
        print(f"{'SEM PROVA' if ok is None else 'certo' if ok else 'ERRADO':9} {texto}")
    print(f"{sum(ok is True for ok, _ in fim)} certas, {sum(ok is False for ok, _ in fim)} erradas, {sum(ok is None for ok, _ in fim)} sem prova")
    return 2 if any(ok is None for ok, _ in fim) else int(any(ok is False for ok, _ in fim))


if __name__ == "__main__":
    sys.exit(main())
