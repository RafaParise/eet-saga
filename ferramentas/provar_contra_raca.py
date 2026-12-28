#!/usr/bin/env python3
"""provar_contra_raca.py - P308, dado contra criaturas grandes, em partida, numa COPIA: o efeito 179 (dano por tipo de criatura) posto na arma vale no golpe? E vaza para a segunda mao?

Seis pessoas batem num ogro que nao morre, cada uma com uma arma marcada na hora (CASOS). A conta sai do registro que o motor escreve de cada golpe.
Ja medido em 28/12 (20h39): o bonus sai no campo "Special Bonus"; GENERAL, RACE e CLASS servem de alvo; outra raca fica em 0; dois iguais nao somam; e o da mao direita entra tambem no golpe da esquerda.
Agora: com dois que servem ao mesmo alvo, qual vale? (se for o primeiro, uma classe com 0 antes da raca tira a excecao, como o ogrillon entre os ogros)
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/provar_contra_raca.py COPIA DESTINO [--ms 90000] [--so-comparar]
Saida 0 = vale o primeiro da lista e o controle fica limpo; 1 = diferente (as linhas dizem o que); 2 = sem golpes bastantes.
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path.home() / "Projetos/univo-core/entregas-eet"))

import provar_dado_arma as pd  # noqa: E402

GERAL, RACA, CLASSE = 3, 4, 5  # numero do arquivo IDS no efeito 179
OUTRA = 142  # GIANT: o alvo e ogro


def casos(raca, classe):
    """[(arma, marcas [(valor, ids, mais)], bonus esperado {mao direita, esquerda}, o que se pergunta)], na ordem de GENTE. Armas +1: a comum quebra no primeiro jogo"""
    return [("blun05", [(classe, CLASSE, 0), (raca, RACA, 10)], (0,), "classe com 0 antes da raca com 10"),
            ("dagg02", [(OUTRA, RACA, 10)], (0,), "controle: outra raca"),
            ("staf02", [(raca, RACA, 10), (classe, CLASSE, 0)], (10,), "raca com 10 antes da classe com 0"),
            ("sw1h02", [(raca, RACA, 10)], (10, 10), "10 na direita e 3 na esquerda"),
            ("sper02", [(raca, RACA, 3), (raca, RACA, 10)], (3,), "3 antes de 10"),
            ("sw2h02", [(raca, RACA, 10), (raca, RACA, 3)], (10,), "10 antes de 3")]


def marcar(b, marcas):
    """o .itm com um efeito 179 por marca, valendo enquanto a arma esta na mao"""
    b = bytearray(b)
    oe, ini, q = struct.unpack_from("<IHH", b, 0x6A)
    fx = b"".join(struct.pack("<HBBiIBBIBB8sIIiII", 179, 1, 0, valor, ids, 2, 0, 0, 100, 0, b"", 0, 0, 0, 0, mais) for valor, ids, mais in marcas)
    p = oe + 0x30 * (ini + q)
    b[p:p] = fx
    struct.pack_into("<H", b, 0x70, q + len(marcas))
    n, o = struct.unpack_from("<H", b, 0x68)[0], struct.unpack_from("<I", b, 0x64)[0]
    for i in range(n):  # os golpes guardam o numero do primeiro efeito deles
        k = o + 0x38 * i + 0x20
        if (v := struct.unpack_from("<H", b, k)[0]) >= ini + q:
            struct.pack_into("<H", b, k, v + len(marcas))
    if o > p:
        struct.pack_into("<I", b, 0x64, o + len(fx))
    return bytes(b)


def julgar(golpes, cs, quem):
    """(linhas, falhas, faltas); golpes = [(classe, mao, bonus)], mao D ou E"""
    linhas, ruim, falta = [], [], []
    for classe, (arma, _, espera, pergunta) in zip(quem, cs):
        for mao, certo in zip("DE", espera):
            x = [b for c, m, b in golpes if c == classe and m == mao]
            linhas.append(f"{pergunta} ({arma}, {classe}, mao {mao}): {len(x)} golpes, bonus {sorted(set(x))}, certo {certo}")
            if len(x) < 3:
                falta.append(f"SEM PROVA: {pergunta}, mao {mao}")
            elif set(x) != {certo}:
                ruim.append(f"DIFERENTE: {pergunta}, mao {mao}")
    return linhas, ruim, falta


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("destino", type=Path)
    ap.add_argument("--ms", type=int, default=90000)
    ap.add_argument("--so-comparar", action="store_true")
    a = ap.parse_args(argv)
    import gerar_magias_iwd2 as gm  # noqa: PLC0415
    import medir_regras_combate as mc  # noqa: PLC0415
    from provar_corpos import livre  # noqa: PLC0415
    a.copia = a.copia.resolve()
    l = gm.Leitor(a.copia)
    ogro = l.ler("ogre01", "cre")
    cs = casos(*ogro[0x272:0x274])
    print("ogro: GENERAL, RACE, CLASS =", *ogro[0x271:0x274])
    itens = {arma: livre(l.ler(arma, "itm")) for arma, *_ in cs}
    novos = {arma: marcar(itens[arma], marcas) for arma, marcas, *_ in cs}
    novos["dagg03"] = marcar(livre(l.ler("dagg03", "itm")), [(ogro[0x272], RACA, 3)])
    if not a.so_comparar:
        if not a.copia.name.startswith("_prova"):
            sys.exit("so numa copia _prova-*: mexe no override")
        ov = {f.name.lower(): f for f in (a.copia / "override").iterdir()}
        postos = {ov.get(f"{i}.itm", a.copia / f"override/{i}.itm"): b for i, b in novos.items()}
        velho = {f: f.read_bytes() if f.exists() else None for f in postos}
        lua, passos = pd.roteiro(mc, [[c[0] for c in cs]], a.ms)
        # o guerreiro (UVT3) leva a adaga na segunda mao, no mesmo passo em que pega a espada
        antes = 'XEquipItem("sw1h02",Myself,SLOT_WEAPON0,EQUIP)'
        eq = mc.r.eval_(f'ActionOverride("UVT3",{antes})')
        assert lua.count(eq) == 1, "o roteiro mudou de forma"
        lua = lua.replace(eq, " ".join([mc.r.eval_('ActionOverride("UVT3",CreateItem("dagg03",1,0,0))'), eq,
                                        mc.r.eval_('ActionOverride("UVT3",XEquipItem("dagg03",Myself,SLOT_SHIELD,EQUIP))')]))
        try:
            for f, b in postos.items():
                f.write_bytes(b)
            m = mc.magias()
            if not mc.mv.jogar(a, {n: m[n] for n in ("UVRVIVE", "UVRABRE")}, lua, passos):
                return 2
        finally:
            for f, b in velho.items():
                f.write_bytes(b) if b is not None else f.unlink(missing_ok=True)
    arq = a.destino / "partida/jogo.log"
    if not arq.is_file():
        print("SEM PROVA: nao ha partida")
        return 2
    nomes = mc.nomes(mc.v.gam_de(mc.ida.equipe()).read_bytes())
    log = pd.ate_quebrar(arq.read_text(encoding="utf-8", errors="replace"))
    golpes = [(classe, "E" if "Left" in c else "D", d["Special Bonus"]) for etapa, classe, c, _a, d in mc.registro(log, nomes) if d and etapa == "g0"]
    linhas, ruim, falta = julgar(golpes, cs, [g[1] for g in mc.GENTE])
    print(*linhas, *ruim, *falta, sep="\n")
    return 1 if ruim else 2 if falta else 0


if __name__ == "__main__":
    sys.exit(main())
