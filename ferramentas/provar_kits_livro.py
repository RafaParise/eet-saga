#!/usr/bin/env python3
"""provar_kits_livro.py - P199, numa COPIA com o componente 1370: os dez kits do Icewind Dale 2 sobem de nivel em jogo e ganham so o que a tabela instalada da?

Dez fichas nuas, uma por kit, comecam no nivel 0, ganham XP e sobem pela tela do jogo em tres paradas (nivel 1; 5, ou 3 no paladino; 20, ou 17 no paladino), salvam e recarregam (motor do provar_classes.py).
Em cada save a ficha tem de ter todo poder GA_ da tabela ate o nivel dela, os efeitos dos AP_ do kit na conta exata, e NADA do que o 1370 tirou (lido do backup dele, sem lista a mao).
Uso: python3 ferramentas/provar_kits_livro.py COPIA DESTINO --base SAVE_DO_EET --equipe SAVE [--so-comparar] [--sem-depuracao] [--partidas 0] [--juntas 1]   (~4 min)
Saida 0 = tudo como na tabela; 1 = diferenca; 2 = a partida nao acabou.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparar_personagem as c  # noqa: E402
import provar_classes as pc  # noqa: E402
from fontes_classes import poderes  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

CLERIGO, PALADINO, MONGE = 3, 6, 20
XP = {CLERIGO: (1, 13001, 2700001), MONGE: (1, 13001, 2700001), PALADINO: (1, 600001, 2700001)}
NIVEIS = {CLERIGO: (1, 5, 20), MONGE: (1, 5, 20), PALADINO: (1, 10, 17)}
KITS = (("ohbane", CLERIGO, 0x402D), ("ohilmate", CLERIGO, 0x402A), ("ohmask", CLERIGO, 0x402E), ("ohoghma", CLERIGO, 0x402C), ("ohselune", CLERIGO, 0x402B),
        ("ohplilm", PALADINO, 0x402F), ("ohplhelm", PALADINO, 0x4030), ("ohplmyst", PALADINO, 0x4031), ("oholdord", MONGE, 0x4032), ("ohbrkone", MONGE, 0x4033))
INSTANTANEOS = {23, 139, 161, 187, 240}  # moral, texto na tela, curar medo, variavel, tirar icone: agem e nao ficam na ficha
DO_KIT = ("AP_OH",)  # os AP_ proprios dos kits; os da classe o provar_classes.py ja mede


def duram(spl):
    """quantos efeitos permanentes a magia deixa na ficha; None = varias formas, nao se conta"""
    formas, n, efeitos = struct.unpack_from("<IHI", spl, 0x64)
    if n != 1:
        return None
    quantos, primeiro = struct.unpack_from("<HH", spl, formas + 0x1E)
    return sum(spl[efeitos + 48 * k + 12] in (1, 2, 9) and struct.unpack_from("<H", spl, efeitos + 48 * k)[0] not in INSTANTANEOS for k in range(primeiro, primeiro + quantos))


def erros(ficha, nivel, tabela, saidos, efeitos_de):
    """[diferenca] entre a ficha do save e a tabela do kit; efeitos_de = {AP: efeitos por vez}"""
    x, out = c.ler_cre(ficha), []
    maos = x["sabe"] + x["memo"]
    por_magia, de_passagem = {}, {rec for _, _, rec in x["passageiros"]}  # os de 6 s do Dreadmaster so aparecem no save do nivel 1
    for (_, _, rec), n in x["efeitos"].items():
        por_magia[rec] = por_magia.get(rec, 0) + n
    for p, niveis in tabela.items():
        vezes = sum(n <= nivel for n in niveis)
        if p.startswith("GA_") and bool(maos[p[3:]]) != bool(vezes):
            out.append(f"{p}: {'falta' if vezes else 'veio antes da hora'}")
        if p.startswith(DO_KIT) and efeitos_de.get(p) is not None and por_magia.get(p[3:], 0) != vezes * efeitos_de[p]:
            out.append(f"{p}: {por_magia.get(p[3:], 0)} efeitos, esperava {vezes * efeitos_de[p]}")
    return out + [f"{p}: o 1370 tirou e a ficha tem" for p in saidos if maos[p[3:]] or por_magia.get(p[3:]) or p[3:] in de_passagem]


def dados(copia):
    """{kit: (tabela, poderes que o 1370 tirou, efeitos por AP)}"""
    l, out = Leitor(copia), {}
    antes = {f.name.lower(): f for f in (copia / "univo_eet/backup/1370").iterdir()}
    for kit, _, _ in KITS:
        agora = poderes(l.ler(kit, "2da").decode("latin-1"))
        velha = poderes(antes[f"{kit}.2da"].read_text(encoding="latin-1"))
        ap = {p: duram(b) for p in agora if p.startswith(DO_KIT) and (b := l.ler(p[3:].lower(), "spl"))}
        out[kit] = agora, sorted(set(velha) - set(agora)), ap
    return out


def main(argv=None):
    a = argv or sys.argv[1:]
    if not a or a[0].startswith("-"):
        sys.exit(__doc__)
    d = dados(Path(a[0]).resolve())
    pc.CASOS = tuple((kit, classe, cod << 16, (0, 1), XP[classe], tuple(((n,),) for n in NIVEIS[classe])) for kit, classe, cod in KITS)
    pc.PARTIDAS = ((0, 1, 2, 3, 4), (5, 6, 7, 8, 9))
    pc.CERTO = "os dez kits sobem em jogo so com o que a tabela da; nada do que o 1370 tirou aparece"

    def conferir(i, p, _med, ficha):
        kit, nivel = pc.CASOS[i][0], pc.CASOS[i][5][min(p, 2)][0][0]
        ruim = [] if ficha[0x234] == nivel else [f"nivel {ficha[0x234]}, esperava {nivel}"]
        return [f"{kit}, {pc.PARADAS[p]}: {x}" for x in ruim + erros(ficha, nivel, *d[kit])]
    pc.conferir = conferir
    return pc.main(a)


if __name__ == "__main__":
    sys.exit(main())
