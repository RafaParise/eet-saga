#!/usr/bin/env python3
"""provar_itens_da_equipe.py - P379, P380 e P382, numa COPIA com o componente 2660: os seis com os itens proprios no corpo, no mapa e no inventario, com foto.

Monta um save com as seis fichas prontas, cada uma vestindo o que e dela (as armas nos lugares de arma, lembrancas na mochila), abre o inventario de cada um e grava. O save do motor diz se tudo continuou vestido.
Uso: python3 provar_itens_da_equipe.py COPIA DESTINO     (~1,5 min; usar o eet-vaga.sh)
Saida 0 = os 41 itens no save, nos mesmos lugares; 1 = algum caiu ou sumiu; 2 = sem save. As fotos (mapa e inv1 a inv6) tem de ser olhadas.
"""
import struct
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_padrao as q  # noqa: E402
import gerar_itens_da_equipe as g  # noqa: E402
import objetos_das_biografias as o  # noqa: E402
import prova_rapida as p  # noqa: E402
import provar_monte as pm  # noqa: E402
import provar_monte_da_equipe as pe  # noqa: E402
from lojas_itens import Leitor  # noqa: E402

LUGAR = {7: 0, 12: 2, 6: 3, 1: 6, 4: 8}  # categoria do item -> lugar no corpo
ARMAS, MUNICAO, MOCHILA, OUTRA_MAO = 9, 13, 21, "mangual_rafael"
TIROS = {15: "arow01", 18: "bull01"}


def vestir(jogo, itens, dono, cre):
    """(CRE vestido, {lugar: item nosso})"""
    f = q.Ficha(cre)
    pos = list(struct.unpack("<40H", f.posicoes))
    onde, arma, tiro, bolsa = {}, ARMAS, MUNICAO, MOCHILA
    armadura = [f.itens[pos[1]]] if pos[1] < len(f.itens) else []
    f.itens, pos[:38] = list(armadura), [0xFFFF] * 38
    if armadura:
        pos[1] = 0

    def por(lugar, item, carga=0):
        pos[lugar] = len(f.itens)
        f.itens.append(q.nome8(item) + struct.pack("<4HI", 0, carga, 0, 0, 1))

    for k, x in itens.items():
        if x["dono"] != dono:
            continue
        n = g.arquivo(k, x)
        d = jogo.ler(n, "itm")
        cat = struct.unpack_from("<H", d, 0x1C)[0]
        if k == OUTRA_MAO:
            lugar = 2
        elif x["tipo"] == "arma":
            lugar, arma = arma, arma + 1
            if cat in TIROS:
                por(tiro, TIROS[cat], 20)
                tiro += 1
        elif x["tipo"] != "lembrança" and cat in LUGAR:
            lugar = LUGAR[cat]
        else:
            lugar, bolsa = bolsa, bolsa + 1
        por(lugar, n)
        onde[lugar] = n
    pos[38], pos[39] = 0, 0
    f.posicoes = struct.pack("<40H", *pos)
    return f.bytes(), onde


def no_corpo(cre):
    f = q.Ficha(cre) if cre[0x33] == 1 else None
    pos = struct.unpack("<40H", f.posicoes)
    return {i: f.itens[k][:8].split(b"\0")[0].decode("latin-1").lower() for i, k in enumerate(pos[:38]) if k < len(f.itens)}


def main(argv=None):
    copia, destino = map(Path, (argv or sys.argv[1:])[:2])
    jogo, itens, e = Leitor(copia), o.ler()[4], pm.E
    gente, certo = [], []
    for n in g.NUM:
        nome, cre = pe.ficha(copia, n)
        cre, onde = vestir(jogo, itens, n, cre)
        gente.append((nome, cre))
        certo.append(onde)
    fases = [(3000, e("EndCutSceneMode()")), (6000, "uvLog('pronto')"), (1000, "uvLog('mapa')"), (1000, e("SaveGame(1)")), (2000, "uvLog('gravou')"), (500, "uvLog('fim')")]
    fotos = " ".join(f"clique:{792 + 55 * i},555 espera:1.5 foto:inv{i + 1}" for i in range(6))
    passos = f"log:UVREF.pronto foto:mapa {p.FIM} saves:save,1 tecla:i espera:3 {fotos}"
    with tempfile.TemporaryDirectory(dir=Path.home() / ".cache") as t:
        base = Path(t) / "000000007-Prova"
        base.mkdir()
        for f in p.BASE.iterdir():
            (base / f.name).write_bytes(pe.com_equipe(f.read_bytes(), gente) if f.name.lower() == "baldur.gam" else f.read_bytes())
        r = p.rodar(copia, destino, {"vestidos": fases}, {"vestidos": passos}, base=base, juntos=1)
    gam = next(iter(sorted((destino / "vestidos/save").glob("000000001-*/BALDUR.gam"))), None)
    print(*(z for z in r["vestidos"] if z.startswith(("ERRO", "nao"))), sep="\n")
    if not gam:
        print("SEM SAVE")
        return 2
    d, ruim = gam.read_bytes(), []
    ini, n = struct.unpack_from("<II", d, 0x20)
    for i, (onde, dono) in enumerate(zip(certo, g.NUM)):
        a, tam = struct.unpack_from("<II", d, ini + 0x160 * i + 4)
        tem = no_corpo(d[a:a + tam])
        ruim += [f"{o.QUEM[dono]}: {item} devia estar no lugar {lugar}, que tem {tem.get(lugar)}" for lugar, item in onde.items() if tem.get(lugar) != item]
    print(*ruim, f"{n} na equipe, {sum(map(len, certo))} itens; {len(ruim)} fora do lugar", sep="\n")
    return int(bool(ruim) or n != 6)


if __name__ == "__main__":
    sys.exit(main())
