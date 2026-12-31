#!/usr/bin/env python3
"""provar_fossos_da_equipe.py - P379 e P380, numa COPIA com o 880 e o 2660: os itens proprios dos seis do fim dos Fossos Negros ao comeco do Baldur's Gate.

Pega a gravacao do fim dos Fossos (a mesma do provar_fossos.py, so a copia dela), veste cada um dos seis com o que e dele e joga a passagem de verdade. Quem compara
equipe, niveis, XP, abates, ouro, itens e bolsas e o provar_fossos.py; aqui se confere, alem disso, que cada item proprio chegou no mesmo lugar do corpo e uma vez so.
Uso: python3 provar_fossos_da_equipe.py COPIA DESTINO [--so-ler]     (~2 min; usar o eet-vaga.sh)
Saida 0 = tudo igual e no lugar; 1 = perdeu, dobrou ou mudou; 2 = a partida nao acabou. As fotos de DESTINO/partida tem de ser olhadas.
"""
import collections
import shutil
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_padrao as q  # noqa: E402
import gerar_itens_da_equipe as g  # noqa: E402
import objetos_das_biografias as o  # noqa: E402
import provar_fossos as f  # noqa: E402
import provar_itens_da_equipe as pi  # noqa: E402
import provar_passagem as pas  # noqa: E402
import provar_volta as v  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

PESSOA = 0x160
ESCONDE = {20, 65, 119}  # invisivel, borrado e imagens: ele acabou os Fossos assim, e a foto nao mostrava ninguem


def equipe(gam):
    """[(nome, CRE)] na ordem da equipe"""
    ini, n = struct.unpack_from("<II", gam, 0x20)
    gente = []
    for i in range(n):
        p = ini + PESSOA * i
        a, t = struct.unpack_from("<II", gam, p + 4)
        gente.append((gam[p + 0xC0:p + 0xE0].split(b"\0")[0].decode("latin-1"), gam[a:a + t]))
    return gente


def trocar_fichas(gam, fichas):
    """o save com estas CRE no lugar das da equipe; as novas vao para o fim e nada do que existe anda"""
    d = bytearray(gam)
    ini, n = struct.unpack_from("<II", d, 0x20)
    assert n == len(fichas), f"{n} pessoas no save, {len(fichas)} fichas"
    for i, cre in enumerate(fichas):
        struct.pack_into("<II", d, ini + PESSOA * i + 4, len(d), len(cre))
        d += cre
    return bytes(d)


def a_vista(cre):
    """a CRE sem as magias que escondem o corpo na foto"""
    ficha = q.Ficha(cre)
    ficha.efeitos = [e for e in ficha.efeitos if struct.unpack_from("<I", e, 8)[0] not in ESCONDE]
    return ficha.bytes()


def vestidos(jogo, itens, gam):
    """(save vestido, [{lugar: item} de cada um])"""
    gente = equipe(gam)
    prontos = [pi.vestir(jogo, itens, dono, a_vista(cre)) for dono, (_, cre) in zip(g.NUM, gente)]
    return trocar_fichas(gam, [c for c, _ in prontos]), [onde for _, onde in prontos]


def fora_do_lugar(certo, gam):
    """[o que nao esta onde devia, ou nao esta uma vez so]"""
    gente, ruim, conta = equipe(gam), [], collections.Counter()
    for onde, (nome, cre) in zip(certo, gente):
        tem = pi.no_corpo(cre)
        conta.update(tem.values())
        ruim += [f"{nome}: {item} devia estar no lugar {lugar}, que tem {tem.get(lugar)}" for lugar, item in onde.items() if tem.get(lugar) != item]
    return ruim + [f"{item}: {conta[item]} vezes na equipe" for onde in certo for item in onde.values() if conta[item] != 1]


def main(argv=None):
    a = argv or sys.argv[1:]
    copia, destino = map(Path, a[:2])
    save = f.achar_save()
    if not save:
        sys.exit("sem a gravacao do fim dos Fossos")
    novo, certo = vestidos(Leitor(copia), o.ler()[4], pas.arquivo(save, "baldur.gam").read_bytes())
    if "--so-ler" in a:
        saida = f.main([str(copia), str(destino), "--so-comparar"])
    else:
        with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
            base = Path(t) / save.name
            shutil.copytree(save, base)
            pas.arquivo(base, "baldur.gam").write_bytes(novo)
            saida = f.main([str(copia), str(destino), "--save", str(base)])
    ruim = []
    for nome, _ in f.PARADAS:
        s = v.ultimo(destino / "partida" / nome)
        if not s:
            return 2
        x = fora_do_lugar(certo, v.gam_de(s).read_bytes())
        print(f"{nome}: {sum(map(len, certo))} itens proprios, {len(x)} fora do lugar ou dobrados", *x, sep="\n  ")
        ruim += x
    return saida or int(bool(ruim))


if __name__ == "__main__":
    sys.exit(main())
