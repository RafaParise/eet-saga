#!/usr/bin/env python3
"""provar_classes_do_livro.py - P319 e P322, numa COPIA com o componente 2190: cada classe e kit sobe em jogo e ganha os poderes da ficha, na conta certa e sem dobrar?

Uma ficha nua por classe ou kit da lista (poderes_do_livro.py), mais um guerreiro/mago de controle, sobe pela tela do jogo em tres paradas (niveis 9, 20 e 30), salva e recarrega (motor do provar_classes.py).
Em cada save: todo poder nato com o numero de usos do nivel; todo poder que vale sempre com os efeitos do degrau certo, uma vez so; e o guerreiro/mago sem nenhum dos poderes do guerreiro puro.
Uso: python3 ferramentas/provar_classes_do_livro.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar] [--partidas 0] [--juntas 1]   (~2 min por partida, 5 fichas cada)
Saida 0 = tudo como na lista; 1 = diferenca; 2 = a partida nao acabou.
"""
import collections
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import comparar_personagem as c  # noqa: E402
import poderes_do_livro as pl  # noqa: E402
import provar_classes as pc  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

NIVEIS = (9, 20, 30)
NOME = {1: "MAGE", 2: "FIGHTER", 3: "CLERIC", 4: "THIEF", 5: "BARD", 6: "PALADIN", 11: "DRUID", 12: "RANGER", 19: "SORCERER", 20: "MONK", 21: "SHAMAN"}
CONTROLE = "guerreiro/mago"


def quem(l):
    """[(kit, classe, codigo do kit como a ficha grava)]"""
    k = {x.split()[1]: x.split() for x in l.ler("kitlist", "2da").decode("latin1").splitlines()[3:] if len(x.split()) > 9}
    out = []
    for kit in dict.fromkeys(p.kit for p in pl.PODERES):
        if kit in cl.PURAS:
            out.append((kit, cl.PURAS[kit][1], 0))
        elif kit in cl.SEM_KIT:
            out.append((kit, next(n for n, x in NOME.items() if x == kit), 0))
        else:
            v = int(k[kit][9], 0)
            out.append((kit, int(k[kit][8]), (v & 0xFFFF) << 16 | v >> 16))
    return out


def experiencia(l):
    t = {x.split()[0]: x.split()[1:] for x in l.ler("xplevel", "2da").decode("latin1").splitlines()[3:] if x.split()}
    return {k: tuple(int(t[n][i - 1]) + 1 for i in NIVEIS) for k, n in NOME.items()}


VIDA_DO_D8 = {9: 80, 20: 102, 30: 122}  # o maximo gravado na ficha do druida, de mesmo dado de vida, na partida de 29/12; a tela soma os 18 da Constituicao
NA_HORA = {9, 18, 146, 240, 337}  # agem uma vez e nao ficam na ficha, mesmo com tempo permanente (visto na Acao Livre e, a vida maxima, no clerigo, 29/12)


def do_jogo(l, tabela, magia, nivel):
    """usos de um poder do proprio jogo, na tabela instalada, ate este nivel"""
    return sum(w[1 + n].upper() == "GA_" + magia for w in (x.split() for x in l.ler(tabela, "2da").decode("latin1").splitlines()[3:]) for n in range(nivel) if len(w) > 1 + n)


def esperado(m, kit, nivel):
    """({poder nato: usos}, {feitico que vale sempre: efeitos na ficha}) deste kit neste nivel"""
    nato, sempre = collections.Counter(), {}
    for li in m.linhas[kit]:
        for n, cel in li.items():
            if n > nivel:
                continue
            nome = m.portas.get(cel[3:].lower(), cel[3:].lower())  # a porta so pergunta quem e
            efs = cl.so_efeitos(m.spl[nome][0]) if cel.startswith("AP_") else None
            if efs is None and nome not in m.spl:  # mais usos de um poder do jogo: vale a conta da tabela toda
                nato[nome.upper()] = do_jogo(m.l, cl.tabelas(m.l)[kit][0], nome.upper(), nivel)
            elif efs is None:
                nato[nome.upper()] += 1
            elif efs[0][:2] == b"\xab\0":  # 171: da um poder nato
                nato[efs[0][20:28].rstrip(b"\0").decode()] += 1
            elif n == nivel:
                sempre[nome.upper()] = sum(e[12] == 9 and e[0] | e[1] << 8 not in NA_HORA for e in efs)
    return nato, sempre


def pela_cor(m):
    """feiticos que so valem conforme a cor do dragao: a ficha nua nao escolheu nenhuma, e a conta deles e de outra prova"""
    return {n.upper() for i, p in enumerate((q for q in pl.PODERES if q.kit == "DRAGON_DISCIPLE"), 1) if p.nome in ("Sopro", "Resistência da cor", "Afinidade elemental") for n in m.spl if n.startswith(f"uvds{i:02d}")}


def com_os_nomes_de_hoje(conta, troca):
    """a conta com os nomes que ficaram depois de o 2750 juntar os feiticos iguais; dois que viraram um so se somam"""
    out = collections.Counter()
    for k, n in conta.items():
        out[troca.get(k.lower(), k).upper()] += n
    return out


def erros(ficha, m, kit, nivel, troca=None):
    x, out, troca = c.ler_cre(ficha), [], troca or {}
    por = collections.Counter()
    for (op, _, rec), n in x["efeitos"].items():
        if op not in (318, 324):  # a marca de quem esta fora de uma aura (o proprio dono) fica gravada, e nao faz nada
            por[rec.upper()] += n
    memo = collections.Counter({k.upper(): n for k, n in x["memo"].items()})
    nossos = {n.upper() for n in m.spl} - pela_cor(m) - {cl.RECRUTAS.upper()}  # a marca de quem entrou na equipe ja no nivel
    nossos |= {v.upper() for k, v in troca.items() if k.upper() in nossos and v.lower().startswith("uv")}
    if kit == CONTROLE:
        return [f"o {CONTROLE} ficou com {k}" for k in sorted((set(por) | set(memo)) & nossos)]
    nato, sempre = (com_os_nomes_de_hoje(q, troca) for q in esperado(m, kit, nivel))
    out += [f"{k}: {memo[k]} usos, esperava {nato[k]}" for k in sorted((set(memo) & nossos) | set(nato)) if memo[k] != nato[k]]
    return out + [f"{k}: {por[k]} efeitos, esperava {sempre.get(k, 0)}" for k in sorted((set(por) | set(sempre)) & nossos) if por[k] != sempre.get(k, 0)]


def main(argv=None):
    a = argv or sys.argv[1:]
    if not a or a[0].startswith("-"):
        sys.exit(__doc__)
    l = Leitor(Path(a[0]).resolve())
    m, xp = cl.montar(l), experiencia(l)
    troca = cl.DepoisDoEnxuga(Path(a[0]).resolve()).troca  # a Sugestao da Mascara virou a de outro kit: 31/12, no 2750
    pc.CASOS = tuple((kit, classe, cod, (0, 1), xp[classe], tuple(((n,),) for n in NIVEIS)) for kit, classe, cod in quem(l))
    pc.CASOS += ((CONTROLE, 7, 0, (1, 1), tuple(2 * max(x, y) for x, y in zip(xp[1], xp[2])), tuple(((n,),) for n in NIVEIS)),)
    pc.PARTIDAS = tuple(tuple(range(i, min(i + 5, len(pc.CASOS)))) for i in range(0, len(pc.CASOS), 5))
    pc.CERTO = f"{len(pc.CASOS) - 1} classes e kits sobem em jogo com os poderes das fichas, na conta certa; o {CONTROLE} nao leva os do guerreiro puro"

    def conferir(i, p, _med, ficha):
        kit, nivel = pc.CASOS[i][0], pc.CASOS[i][5][min(p, 2)][0][0]
        ruim = [f"nivel {ficha[0x234]}, esperava {nivel}"] if kit != CONTROLE and ficha[0x234] != nivel else []
        maximo = int.from_bytes(ficha[0x26:0x28], "little")
        if kit == "CLERIC" and maximo != VIDA_DO_D8[nivel] + 9:  # +1 por nivel ate o 9, uma vez so
            ruim.append(f"vida {maximo}, esperava {VIDA_DO_D8[nivel] + 9}")
        return [f"{kit}, {pc.PARADAS[p]}: {x}" for x in ruim + erros(ficha, m, kit, ficha[0x234], troca)]
    pc.conferir = conferir
    return pc.main(a)


if __name__ == "__main__":
    sys.exit(main())
