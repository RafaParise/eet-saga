#!/usr/bin/env python3
"""provar_vagas.py - P390, numa COPIA com o 2870: quem tem varias escolhas a fazer, abre duas, desiste de uma e escolhe na outra, perde SO a escolha que usou.

Uma partida, quatro pessoas. As vagas (menus de escolha) e as portas saem do jogo: uvporta1, uvporta2... cada uma tira um menu. Em cada etapa a pessoa abre os menus da lista, na ordem, e escolhe no ultimo.
  MAGO          tem as vagas uvpm*; PATRULHEIRO as uvrn*; MISTO uma de cada; JUNTOS tem todas e so olha (ninguem mais pode mexer nas dele)
Noutra partida o JUNTOS escolhe pelos BOTOES: poderes especiais, a vaga, o circulo, a magia. Some uma vaga so; a foto clique/fim.png mostra o painel com o nome de cada passo uma vez.
O save de cada etapa diz que escolhas sobraram e o que a escolhida deixou na ficha. Uso: python3 ferramentas/provar_vagas.py COPIA DESTINO --base SAVE --equipe SAVE [--so-comparar]
Saida 0 = certo, 1 = errado, 2 = sem prova
"""
import argparse
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enxuga_pacotes as ep  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_classes as pc  # noqa: E402
import provar_progressao as g  # noqa: E402
import provar_volta as v  # noqa: E402
import saves_rapidos as sr  # noqa: E402
import ver_ficha_raca as ver  # noqa: E402
from lojas_itens import Leitor  # noqa: E402
from provar_reforma import eval_  # noqa: E402

MAGO, PATRULHEIRO = 1, 12


def efeitos(l, n):
    c = ep.corpo(l.ler(n, "spl"))
    return [(*ep.op_rec(e), e) for e in c[1]]


def vagas_do_jogo(l):
    """[vaga], na ordem das portas"""
    portas = sorted(n for n in l.nomes("spl") if re.fullmatch(rf"{ep.PORTA}\d", n))
    return [next(r for o, r, _ in efeitos(l, n) if o == 172) for n in portas]


def folhas(l, vaga):
    """os pacotes que a pessoa pode escolher nesta vaga, descendo pelos menus"""
    out, fila, vistos = [], [vaga], set()
    while fila:
        n = fila.pop(0)
        if n in vistos:
            continue
        vistos.add(n)
        efs = efeitos(l, n)
        menu = [r for o, r, _ in efs if o == 214]
        if menu:
            fila += [x.split()[1].lower() for x in l.ler(menu[0], "2da").decode("latin1").splitlines()[3:] if len(x.split()) > 1]
        elif any(o == 146 and r == ep.PORTAS for o, r, _ in efs):
            out.append(n)
    return out


def plano(l):
    """{pessoa: (classe, [vagas que tem], [([menus abertos, na ordem], pacote escolhido no ultimo)])}"""
    vs = vagas_do_jogo(l)
    m, r = [x for x in vs if x.startswith("uvpm")], [x for x in vs if x.startswith("uvrn")]
    if len(m) != 3 or len(r) != 4:
        raise SystemExit(f"SEM PROVA: esperava 3 vagas uvpm e 4 uvrn, o jogo tem {vs}")
    f = {x: folhas(l, x) for x in vs}
    usa = lambda abre, i: (abre, f[abre[-1]][i])  # noqa: E731
    return {"MAGO": (MAGO, m, [usa([m[0], m[1]], 0), usa([m[0], m[2]], 1), usa([m[0]], 2)]),
            "PATRULHEIRO": (PATRULHEIRO, r, [usa([r[0], r[3]], 0), usa([r[1], r[2], r[0]], 1), usa([r[2], r[1]], 2), usa([r[2]], 3)]),
            "MISTO": (PATRULHEIRO, [m[0], r[0]], [usa([r[0], m[0]], 3), usa([r[0]], 4)]),
            "JUNTOS": (MAGO, vs, [])}


def fases(pl):
    em = lambda i, acao: eval_(f'ActionOverride("{v.MARCA}{i}",{acao})')  # noqa: E731
    out = [(800, "uvLog('comeca')"), (2500, " ".join(em(i, f'AddSpecialAbility("{x}")') for i, (_, tem, _) in enumerate(pl.values()) for x in tem))]
    for k in range(max(len(x[2]) for x in pl.values())):
        da_vez = [(i, x[2][k]) for i, x in enumerate(pl.values()) if k < len(x[2])]
        fundo = max(len(abre) for _, (abre, _) in da_vez)
        for n in range(fundo):  # quem abre menos menus comeca depois: o ultimo aberto e sempre o da escolha
            abrem = [(i, abre[n - fundo + len(abre)]) for i, (abre, _) in da_vez if n >= fundo - len(abre)]
            out.append((700, " ".join(em(i, f'ApplySpellRES("{x}",Myself)') for i, x in abrem)))
        out += [(1500, " ".join(em(i, f'ApplySpellRES("{pacote}",Myself)') for i, (_, pacote) in da_vez)), (3500, eval_("SaveGame(1)"))]
    return [*out, (500, "uvLog('acabou')")]


BOTOES = """
function uvBotao(tipo, lugar)
  for i = 0, 11 do if tostring(buttonArray:GetButtonSequence(i)) == tipo then buttonArray:OnLButtonPressed(i) return end end
  buttonArray:OnLButtonPressed(lugar)
end
"""


def clique(pl):
    i = list(pl).index("JUNTOS")
    da = " ".join(eval_(f'ActionOverride("{v.MARCA}{i}",AddSpecialAbility("{x}"))') for x in pl["JUNTOS"][1])
    return [(800, "uvLog('comeca')"), (2500, da), (2000, f"Infinity_OnPortraitLClick({i + 1})"), (2500, "uvBotao('38', 11)"), *[(2500, "buttonArray:OnLButtonPressed(1)")] * 3, (3500, eval_("SaveGame(1)")), (500, "uvLog('acabou')")]


def julgar_clique(tem, sobrou):
    """a pessoa escolheu uma vez, pelos botoes"""
    return [] if sobrou < tem and len(tem - sobrou) == 1 else [f"pelos botoes: tinha {sorted(tem)} e sobraram {sorted(sobrou)}; o certo e sumir uma so"]


def deixa(l, n):
    """{(efeito, p1, p2, recurso)} que o pacote grava na ficha para sempre"""
    return {(o, *ep.struct.unpack_from("<ii", e, 4), r) for o, r, e in efeitos(l, n) if e[12] == 9}


def julgar(l, pl, etapas):
    """[o que nao bate]; etapas = [{pessoa: (escolhas que tem, {efeitos})}], uma depois de cada escolha. O comeco e o JUNTOS que mostra: o jogo so guarda quatro saves rapidos"""
    ruim = []
    for nome, (_, tem, escolhas) in pl.items():
        quer, efs = set(tem), set()
        for k, e in enumerate(etapas, 1):
            if k <= len(escolhas):
                abre, pacote = escolhas[k - 1]
                quer = quer - {abre[-1]}
                efs |= deixa(l, pacote)
            tinha, ficou = e[nome]
            if tinha != quer:
                ruim.append(f"{nome}, etapa {k}: sobraram as escolhas {sorted(tinha)}, o certo e {sorted(quer)}")
            if efs - ficou:
                ruim.append(f"{nome}, etapa {k}: o pacote escolhido nao deixou {sorted(efs - ficou)}")
    return ruim


def ler(save, nomes, vs):
    out = {}
    for nome, (_, b) in zip(nomes, list(ver.pessoas(v.gam_de(save).read_bytes()))[1:], strict=True):
        r = ver.resumo(b)
        out[nome] = ({x.lower() for x in r["inatas"]} & set(vs), {(*e[:3], e[3].lower()) for e in r["efeitos"]})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--base", type=Path)
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--so-comparar", action="store_true")
    a, erros = ap.parse_args(argv), []
    l = Leitor(a.copia.resolve())
    pl = plano(l)
    quantas = max(len(x[2]) for x in pl.values())
    if not a.so_comparar:
        reg, molde = next(z for z in v.criados(v.gam_de(a.equipe).read_bytes()) if z[1][0x273] == 2)
        fichas = []
        for classe, *_ in pl.values():
            b = bytearray(pc.nua(molde, classe, 0, (9, 1)))
            g.sem_memorizadas(b)
            fichas.append((reg, bytes(b)))
        pasta = a.destino / "base"
        shutil.rmtree(pasta, ignore_errors=True)
        shutil.copytree(a.base, pasta)
        gam = v.gam_de(pasta)
        gam.write_bytes(v.montar(gam.read_bytes(), fichas))
        for linhas in p.rodar(a.copia, a.destino, {"vagas": fases(pl), "clique": clique(pl)},
                             {"vagas": f"log:UVREF.acabou foto:fim saves:save,{quantas}", "clique": "log:UVREF.acabou foto:fim saves:save,1"}, base=pasta, extra=BOTOES, juntos=2).values():
            erros += [x for x in linhas if x.startswith("ERRO")]
    ps = sr.em_ordem((a.destino / "vagas/save").glob("000000001-*"))
    if len(ps) != quantas:
        print(f"SEM PROVA: {len(ps)} save(s), o certo e {quantas}", *erros, sep="\n")
        return 2
    vs = vagas_do_jogo(l)
    ruim = julgar(l, pl, [ler(x, pl, vs) for x in ps])
    if not (c := sr.em_ordem((a.destino / "clique/save").glob("000000001-*"))):
        print("SEM PROVA: a partida dos botoes nao salvou", *erros, sep="\n")
        return 2
    ruim += julgar_clique(set(pl["JUNTOS"][1]), ler(c[-1], pl, vs)["JUNTOS"][0])
    print(*erros, *ruim, sep="\n")
    usadas = {e[0][-1] for x in pl.values() for e in x[2]}
    print(f"vagas usadas {len(usadas)} de {len(vs)}; etapas {quantas}; erradas {len(ruim)}")
    return int(bool(ruim or erros or usadas != set(vs)))


if __name__ == "__main__":
    sys.exit(main())
