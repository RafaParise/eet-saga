#!/usr/bin/env python3
"""provar_subida_racas.py - P318, numa COPIA: as pessoas de raca nova ja criadas pela tela sobem ao nivel 5 e ao 10 clicando em Subir de Nivel, e o save guarda a raca inteira.

Confere em cada parada: nivel pelo XP que a ficha tem (pela metade dele para quem paga o dobro), THAC0 e salvaguardas da tabela da classe, XP ganho e tudo o que a criacao conferiu (raca, CA, poderes, corpo).
Uso: python3 ferramentas/provar_subida_racas.py COPIA DESTINO --criadas PASTA --so pixie:ladrao:f ... [--base SAVE] [--so-comparar]   (uma partida, ~3 min; so classe pura; PASTA = a do provar_criacao_racas.py)
Saida 0 = tudo certo; 1 = diferenca; 2 = a partida nao acabou ou falta pessoa criada.
"""
import argparse
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import auditar_progressao as a  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_criacao_racas as cria  # noqa: E402
import provar_dupla as d  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_tela_dupla as t  # noqa: E402
import provar_volta as v  # noqa: E402
from provar_reforma import eval_  # noqa: E402

NIVEIS = (5, 10)
CLASSE = {"guerreiro": "FIGHTER", "patrulheiro": "RANGER", "clerigo": "CLERIC", "mago": "MAGE", "ladrao": "THIEF", "xama": "SHAMAN"}
METADE = ("pixie", "ogro mago")  # precisa do dobro da experiencia: a ficha guarda o total ganho e o motor calcula o nivel pela metade dele (efeito 104; medido em partida em 30/12: 20002 na ficha, nivel 5, e 20002 daria 6)


def classe_de(caso):
    return CLASSE[caso.split(":")[1]]


def dado(x, caso, q):
    """o XP que o roteiro entrega para chegar a parada q, contando a metade que nao vale para o nivel"""
    dobro = 2 if caso.split(":")[0] in METADE else 1
    lim = lambda n: g.limiar(x, classe_de(caso), n)  # noqa: E731
    return dobro * (lim(NIVEIS[q]) + 1 - (lim(NIVEIS[q - 1]) + 1 if q else 0))


def fases(x, casos):
    out = [(1000, "uvLog('comeca')")]
    for q in range(len(NIVEIS)):
        out += [(300, eval_(f'AddXPObject(Player{i + 2},{dado(x, c, q)})')) for i, c in enumerate(casos)] + [(500, "uvLog('xp')")]
        for i in range(len(casos)):
            out += [(600, f"uvVai({i + 1})"), (800, f"uvLog('sobe {i} ' .. tostring(characterScreen:IsLevelUpButtonClickable())) characterScreen:OnLevelUpButtonClick()"), (450, "uvAnda()")]
        out += [(1000, "e:SelectEngine(worldScreen)"), (3500, eval_("SaveGame(1)"))]
    return out + [(500, "uvLog('fim')")]


def conferir(x, caso, q, antes, f):
    """[o que nao bate] na parada q; antes = XP da ficha na parada anterior"""
    k, (xp,), out = classe_de(caso), struct.unpack_from("<I", f, 0x18), []
    quer = dado(x, caso, q)
    if xp - antes != quer:
        out.append(f"XP ganho {xp - antes}, o certo e {quer}")
    vale = xp // (2 if caso.split(":")[0] in METADE else 1)
    n = g.nivel_de(x, k, vale)
    if f[0x234] != n or n < NIVEIS[q]:
        out.append(f"nivel {f[0x234]}, o XP {vale} da {n} e a parada e {NIVEIS[q]}")
        return out
    tac = a.num(x.tab("THAC0").v(k, n - 1))
    if f[0x52] != tac:
        out.append(f"THAC0 {f[0x52]}, a tabela da {tac}")
    salva = tuple(a.num(x.tab(g.SALVA[k]).lin[s][1][n - 1]) for s in range(5))
    if tuple(f[0x54:0x59]) != salva:
        out.append(f"salvaguardas {tuple(f[0x54:0x59])}, a tabela da {salva}")
    return out + cria.conferir(caso, f)


def na_equipe(gam):
    """{0 para a Player2, 1 para a Player3...: ficha}"""
    return {struct.unpack_from("<H", reg, 2)[0] - 1: f for reg, f in v.criados(gam)}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--criadas", required=True)
    ap.add_argument("--so", nargs="+", required=True)
    ap.add_argument("--base", type=Path, default=Path.home() / ".cache/eet-prova-volta/base")
    ap.add_argument("--so-comparar", action="store_true")
    o = ap.parse_args(argv)
    gente = cria.achadas(o.criadas, o.so)
    if len(gente) != len(o.so) or len(gente) > 5 or any("/" in c for c in o.so):
        print(f"criadas {len(gente)} de {len(o.so)} pedidas (ate 5, so classe pura)")
        return 2
    x = a.Auditoria(o.copia)
    if not o.so_comparar:
        base = o.destino / "base"
        shutil.rmtree(base, ignore_errors=True)
        shutil.copytree(o.base, base)
        gam = v.gam_de(base)
        b = gam.read_bytes()
        eu = struct.unpack_from("<I", b, 0x20)[0]
        equipe = [(b[eu:eu + 0xC0] + c.split(":")[0].encode().ljust(32, b"\0") + b[eu + 0xE0:eu + 352], f) for c, f in gente]
        gam.write_bytes(v.montar(b, equipe, marca=False))  # o nome interno fica None: com outro nome o jogo os toma por recrutas e da os poderes do nivel 1 de novo (30/12)
        p.rodar(o.copia, o.destino, {"sobe": fases(x, o.so)}, {"sobe": "log:UVREF.fim " * 2 + f"foto:fim saves:save,{len(NIVEIS)}"}, base={"sobe": base},
                ganchos=g.GANCHOS, extra=d.GASTA + t.AJUDA + pc.AJUDA)
    saves = sorted((o.destino / "sobe/save").glob("000000001-*"), key=lambda q: struct.unpack_from("<I", v.gam_de(q).read_bytes(), 8)[0])
    if len(saves) != len(NIVEIS):
        print(f"SEM PROVA: {len(saves)} de {len(NIVEIS)} saves")
        return 2
    ruim, xp = 0, [struct.unpack_from("<I", f, 0x18)[0] for _, f in gente]
    for q, s in enumerate(saves):
        fs = na_equipe(v.gam_de(s).read_bytes())
        for i, caso in enumerate(o.so):
            f = fs.get(i)
            erros = conferir(x, caso, q, xp[i], f) if f else ["sumiu da equipe"]
            xp[i] = struct.unpack_from("<I", f, 0x18)[0] if f else 0
            ruim += len(erros)
            print(f"{caso} nivel {NIVEIS[q]}: " + ("; ".join(erros) or "certo"))
    return int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
