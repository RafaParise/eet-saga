#!/usr/bin/env python3
"""toques_conta.py - conta de equilibrio dos toques dos companheiros (componente 2730, P385 a P388), na regua do equipe_de_seis.py (so le, ~10 s).

PEQUENOS: o que o toque muda na forca de luta de quem o tem; o limite e FOLGA (5%). Os que so mexem em pericia de ladrao ou em duas salvaguardas que se compensam nao entram na conta de luta.
MONTARON, Guerreiro e Assassino:
Mesma experiencia para todos, na soma das classes; a multiclasse divide ao meio. Forca = raiz(dano por rodada x vida que aguenta), media dos cenarios. Compara:
  hoje       guerreiro e ladrao sem kit (o que ele e no jogo)
  original   com o kit Assassino como o jogo original o fez, que e o que o texto aprovado pelo Rafael diz: +1 para acertar e no dano, Envenenar arma; sem os poderes do 2190
  inteiro    com o kit como esta instalado (2190: ataque furtivo, sangue frio, esquiva instintiva, ataque mortal, invisivel)
  e as classes unicas de guerreiro, ladrao e Assassino.
O 2190 da os poderes de KIT tambem a multiclasse (classes_do_livro.LUGAR) e os da classe sem kit so a classe unica: por isso o guerreiro e ladrao de hoje nao tem ataque furtivo e o Guerreiro e Assassino teria.
LIMITES: os mesmos do equipe_de_seis.py; a ficha de quem joga, nao a do Montaron: a diferenca entre as colunas e a mesma.
Uso: python3 ferramentas/toques_conta.py JOGO      saida 0 = todo toque pequeno dentro de 5% e o Montaron "original" nunca acima do guerreiro puro
"""
import argparse
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import equipe_de_seis as es  # noqa: E402
import medir_classes as mc  # noqa: E402

XP = 32000, 161000, 500000, 1500000, 3000000, 5000000, 8000000  # comeco do BG1, teto do BG1, Dragonspear, BG2, fim do BG2, Trono, teto da saga
SO_CLASSE_UNICA = "UVLBAC", "UVLBAT"  # reforcos do 670: efeito 177 so para a classe 4

HOMEM, MULHER = 2272 / 4259, 383 / 4259  # parte dos inimigos (EA >= 200) com cada sexo na ficha, contada nas 4259 fichas do jogo montado em 31/12/2026; o resto e bicho, sem sexo
PEQUENOS = {  # quem: (classe da conta, o que muda: thac0 para menos e melhor, ca somada, dano)
    "khalid": (("FIGHTER", 2, "clabfi01"), {"ca": 1, "thac0": 1}),
    "sharteel": (("FIGHTER", 2, "clabfi01"), {"dano": HOMEM - MULHER}),
    "alora": (("THIEF", 4, "clabth01"), {"thac0": 1}),
}


def nivel_de(tab, xp):
    """o nivel que esta experiencia da nesta linha da xplevel.2da"""
    return max([1] + [int(n) for n, v in tab.items() if n.isdigit() and int(v) <= xp and int(n) <= 40])


def sem_linhas(tab, fora):
    """a tabela de niveis sem as linhas que comecam assim"""
    return {k: v for k, v in tab.items() if not k.upper().startswith(tuple(fora))}


def multi(j, clab, kit, nf, nl, cenario):
    """guerreiro e ladrao: TAC0, estrelas (2) e ataques do guerreiro, vida media das duas, golpe pelas costas e poderes da metade de ladrao"""
    g = es.ler(j, ("FIGHTER", 2, "clabfi01"), nf, cenario)
    l = es.ler(j, (kit, 4, clab), nl, cenario)
    cru, _, _ = j.poderes(clab, nl, 4, kit)
    esp = j.tab("wspecial")["2"]
    wa = j.tab("wspatck")["2"]
    ca_alvo, mais = mc.referencia(max(nf, nl))
    apr = 1 + mc.ataques_por_estrela(int(wa["LEVEL1" if nf == 1 else str(nf)]))
    hp = (mc.vida(j.tab(j.linha("hpclass", "FIGHTER", 2)["TABLE"]), nf) + mc.vida(j.tab(j.linha("hpclass", kit, 4)["TABLE"]), nl)) / 2
    melhores = {p: min(int(r.get(str(n), r[max(r, key=int)])) for r, n in ((j.tab(mc.SAVE[2])[p], nf), (j.tab(mc.SAVE[4])[p], nl))) for p in j.tab(mc.SAVE[2]) if p in j.tab(mc.SAVE[4])}
    r = {**l["r"], "kit": kit, "classe": "FIGHTER", "vida": hp, "thac0": int(j.tab("thac0")["FIGHTER"][str(nf)]) - mais - int(esp["HIT"]) - cru.get("hit", 0), "apr": min(apr + cru.get("apr", 0), 5),
         "dano": 4.5 + mais + int(esp["DAMAGE"]) + cru.get("dano", 0), "prot": sum(melhores.values()) / len(melhores) - cru.get("prot", 0), "fis": cru.get("fis", 0), "ca": cru.get("ca", 0), "ca_base": None, "rm": 0}
    return {**g, "r": r, "nivel": max(nf, nl), "ativo": l["ativo"], "a_mais": l["a_mais"], "dia": l["dia"], "ca_alvo": ca_alvo, "mais": mais, "animal": 0, "forma": 0, "cancoes": {}, "veste": 3}


def passo(x):
    """[(nome, niveis, dano, vida, forca)] desta experiencia"""
    jogo, xp = x
    j = es.abrir_jogo(jogo)
    niv = j.tab("xplevel")
    f1, l1, f2, l2 = nivel_de(niv["FIGHTER"], xp), nivel_de(niv["THIEF"], xp), nivel_de(niv["FIGHTER"], xp / 2), nivel_de(niv["THIEF"], xp / 2)
    altura = max(f1, 1)
    j.t["semkit"] = sem_linhas(j.tab("clabth01"), (*SO_CLASSE_UNICA, "UVLIVRO"))
    j.t["original"] = sem_linhas(j.tab("clabth02"), (*SO_CLASSE_UNICA, "UVLIVRO"))
    j.t["inteiro"] = sem_linhas(j.tab("clabth02"), SO_CLASSE_UNICA)
    furtivo = [k for k in j.t["inteiro"] if any("UVAS05" in v.upper() for v in j.t["inteiro"][k].values())]
    j.t["semfurtivo"] = sem_linhas(j.t["inteiro"], furtivo)
    saida = {}
    for cenario in es.CENARIOS:
        quem = {"hoje": multi(j, "semkit", "THIEF", f2, l2, cenario), "original": multi(j, "original", "ASSASIN", f2, l2, cenario), "sem o furtivo": multi(j, "semfurtivo", "ASSASIN", f2, l2, cenario),
                "inteiro": multi(j, "inteiro", "ASSASIN", f2, l2, cenario), "guerreiro": es.ler(j, ("FIGHTER", 2, "clabfi01"), f1, cenario), "ladrao": es.ler(j, ("THIEF", 4, "clabth01"), l1, cenario),
                "Assassino": es.ler(j, ("ASSASIN", 4, "clabth02"), l1, cenario)}
        for nome, b in quem.items():
            b["ca_alvo"], b["mais"] = mc.referencia(altura)[0], b["mais"]
            m = es.fechar(b, altura=altura)
            a = saida.setdefault(nome, [0, 0])
            a[0] += m["dano"] / len(es.CENARIOS)
            a[1] += m["vida"] / len(es.CENARIOS)
    pequenos = {}
    for nome, (quem, muda) in PEQUENOS.items():
        f = []
        for cenario in es.CENARIOS:
            b = es.ler(j, quem, f1 if quem[1] == 2 else l1, cenario)
            for r in (b["r"], {**b["r"], **{k: b["r"][k] + v for k, v in muda.items()}}):
                m = es.fechar({**b, "r": r}, altura=altura)
                f.append((m["dano"] * m["vida"]) ** .5)
        pequenos[nome] = sum(f[1::2]) / sum(f[::2])
    return xp, (f1, l1, f2, l2), pequenos, {k: (d, v, (d * v) ** .5) for k, (d, v) in saida.items()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo")
    a = ap.parse_args(argv)
    ruins = 0
    with ProcessPoolExecutor(2) as ex:
        for xp, n, peq, s in ex.map(passo, [(a.jogo, x) for x in XP]):
            hoje = s["hoje"]
            print(f"\n{xp} de experiencia: guerreiro {n[0]}, ladrao {n[1]}, multiclasse {n[2]}/{n[3]}")
            for k, (d, v, f) in s.items():
                print(f"  {k:14} dano {d:5.1f} ({d / hoje[0] * 100:4.0f}%)  vida que aguenta {v:5.0f} ({v / hoje[1] * 100:4.0f}%)  forca {f / hoje[2] * 100:4.0f}%")
            print("  toques pequenos, forca de quem o tem: " + ", ".join(f"{k} {v * 100:.1f}%" for k, v in peq.items()))
            ruins += sum(abs(v - 1) > 1 - es.FOLGA for v in peq.values()) + (s["original"][2] > s["guerreiro"][2])
    print(f"\n{ruins} fora do limite")
    return bool(ruins)


if __name__ == "__main__":
    sys.exit(main())
