#!/usr/bin/env python3
"""provar_criacao_racas.py - P112, numa COPIA: cria cada raca nova CLICANDO, em qualquer classe do livro e nos dois sexos, e confere o save contra docs/racas-jogaveis.json.

Sem --todas roda a AMOSTRA: as doze racas em mulher e as doze classes, pelo menos uma vez cada. Ate 3 jogos juntos. Saida 0 = tudo certo.
Uso: python3 ferramentas/provar_criacao_racas.py COPIA PASTA [--todas] [--so "orc:clerigo:f" ...] [--so-comparar] [--juntas 3]
     ... --equipe SAVE_NOVO     junta ate cinco das criadas em PASTA num save (para provar_passagem.py --equipe SAVE_NOVO: cinco racas novas na mesma equipe, do BG1 ao BG2)
     ... --na-saga DESTINO      depois da passagem: cada uma dessas pessoas, em cada parada, ainda igual ao livro
"""
import argparse
import re
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import classes_do_livro as cl  # noqa: E402
import gerar_aparencias as ga  # noqa: E402
import gerar_racas as gr  # noqa: E402
import provar_volta as v  # noqa: E402
import ver_ficha_raca as ver  # noqa: E402
import saves_rapidos as sr  # noqa: E402

FOTOS = Path.home() / "Jogos/_fotos-provas"
LETRA = {"guerreiro": "g", "clerigo": "c", "ladrao": "l", "mago": "m", "xama": "x", "patrulheiro": "p"}
SIMPLES = ("guerreiro", "patrulheiro", "clerigo", "mago", "ladrao", "xama")  # a ordem da tela; as multiclasses vem depois, pelo numero
LINHA = {n: i for i, n in enumerate(gr.RACAS, 8)}  # as sete do jogo primeiro
AMOSTRA = ["orc:clerigo:f", "goblin:guerreiro/clerigo:f", "hobgoblin:ladrao:f", "kobold:clerigo/ladrao:f", "gnoll:xama:f", "bugbear:guerreiro/ladrao:f", "meio-ogro:guerreiro/clerigo:f",
           "ogro:xama:f", "ogro mago:mago:f", "ogro mago:guerreiro/mago:m", "ogro mago:mago/ladrao:m", "ogro mago:guerreiro/mago/ladrao:f", "goblin:guerreiro:f",
           "pixie:ladrao:f", "pixie:guerreiro/ladrao:m", "homem-lagarto:xama:f", "homem-lagarto:guerreiro:m", "minotauro:patrulheiro:f", "minotauro:guerreiro/mago:m", "minotauro:mago:f"]


def classes(raca):
    """as classes da raca na ordem em que a tela lista"""
    r = gr.dados()[raca]
    return [c for c in SIMPLES if c in r["niveis"]] + sorted((c for c in r["multi"] if c not in gr.SEM_MOTOR), key=gr.CLASSES.get)


def todas():
    return [f"{r}:{c}:{s}" for r in gr.RACAS for c in classes(r) for s in "mf"]


def modo(caso):
    raca, classe, sexo = caso.split(":")
    return f"cria-{LINHA[raca]}-{classes(raca).index(classe) + 1}-{sexo}-{''.join(LETRA[c] for c in classe.split('/'))}{'' if '/' in classe else 'u'}"


def conferir(caso, b):
    """[o que nao bate] na ficha CRE gravada"""
    raca, classe, sexo = caso.split(":")
    r, x, out = gr.dados()[raca], ver.resumo(b), []
    def exige(o_que, tem, quer):
        if tem != quer:
            out.append(f"{o_que}: {tem}, o certo e {quer}")
    exige("raca", x["raca"], gr.RACAS[raca][1])
    exige("classe", x["classe"], gr.CLASSES[classe])
    exige("sexo", b[0x275], 1 if sexo == "m" else 2)
    fora = [f"{n} {a}" for n, a, lo, hi in zip(("FOR", "DES", "CON", "INT", "SAB", "CAR"), x["atributos"], r["min"], r["max"], strict=True) if not lo <= a <= hi]
    exige("atributos fora da faixa", fora, [])
    exige("CA natural", [e[1:3] for e in x["efeitos"] if e[0] == 0], ([(r["ca"], 16)] if r["ca"] < 10 else []) + ([(-1, 0)] if gr.grande(r) else [(1, 0)] if raca == "kobold" else []))  # o Grande paga -1 de armadura e o kobold tem +1 de couro, como na provar_racas_novas.py
    exige("poderes", sorted(cl.sem_os_da_classe(x["prontas"], b[0x234])), gr.natos_ate(raca, b[0x234]))  # a subida usa esta conta nos niveis 5 e 10
    if gr.CLASSES[classe] in gr.COM_LADRAO:
        tem = {e[0] for e in x["efeitos"]}
        exige("ajuste de ladrao sem efeito", [n for n, op, a in zip(gr.NOME_LADRAO, gr.LADRAO, r["ladrao"], strict=False) if a and op not in tem], [])
    exige("corpo", int(x["corpo"], 16), corpo(raca, classe, sexo))
    return out


def corpo(raca, classe, sexo):
    """o corpo que a janela propoe: a mesma conta de m_uvapar.lua, com a tabela CLASSE lida de la"""
    lua = (Path(__file__).resolve().parent.parent / "mods/univo_aparencia/m_uvapar.lua").read_text(encoding="utf-8")
    por_classe = [int(x) for x in re.search(r"local CLASSE = \{([^}]*)\}", lua)[1].split(",")]
    r = next(i for i, n in enumerate(ga.RACAS) if n[0] == raca)
    return ga.numero(r, "mf".index(sexo), por_classe[gr.CLASSES[classe] - 1])


def ficha(pasta):
    """a pessoa da gravacao rapida mais nova, pelo relogio do jogo (a data do arquivo e a da copia, nao serve)"""
    ps = sr.em_ordem((pasta / "save").glob("000000001-*"))
    return next(iter(ver.pessoas(v.gam_de(ps[-1]).read_bytes())))[1] if ps else None


def achadas(pasta, casos):
    """[(caso, registro, ficha)] das criadas que chegaram ao save"""
    out = []
    for caso in casos:
        b = ficha(FOTOS / nome_da(pasta, caso))
        if b:
            out.append((caso, b))
    return out


def nome_da(pasta, caso):
    return f"{pasta}/{caso.replace(':', '-').replace('/', '+').replace(' ', '_')}"


def juntar(base, gente):
    """o save `base` com as criadas ao lado do protagonista; o nome de cada uma e a raca, para as provas as distinguirem"""
    o = struct.unpack_from("<I", base, 0x20)[0]
    equipe = []
    for caso, b in gente[:5]:
        reg = bytearray(base[o:o + 352])
        reg[0xC0:0xE0] = caso.split(":")[0].encode().ljust(32, b"\0")
        equipe.append((bytes(reg), b))
    return v.montar(base, equipe, marca=False)


def na_saga(destino, casos):
    """[defeitos] de cada pessoa em cada parada de provar_passagem.py"""
    import provar_passagem as pp
    out, de = [], {c.split(":")[0]: c for c in casos}
    for parada, _ in pp.PARADAS:
        s = v.ultimo(destino / "partida" / parada)
        gente = {n: b for n, b in ver.pessoas(v.gam_de(s).read_bytes()) if n in de} if s else {}
        out += [f"{parada}: falta {n}" for n in de if n not in gente]
        out += [f"{parada} {n}: {f}" for n, b in gente.items() for f in conferir(de[n], b)]
    return out


def sem_arquivo(copia, raca):
    """poderes de nascimento da raca que esta copia nao tem"""
    tem = {p.name.lower() for p in (Path(copia) / "override").glob("[uU][vV][rR]*")}
    return sorted({p for p in gr.natos(raca) if p.lower().startswith("uvr") and p.lower() + ".spl" not in tem})


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("copia", type=Path)
    ap.add_argument("pasta", help="nome dentro de ~/Jogos/_fotos-provas")
    ap.add_argument("--todas", action="store_true")
    ap.add_argument("--so", nargs="+")
    ap.add_argument("--so-comparar", action="store_true")
    ap.add_argument("--juntas", type=int, default=3)
    ap.add_argument("--base", type=Path, default=Path.home() / ".cache/eet-prova-volta/base")
    ap.add_argument("--equipe", type=Path)
    ap.add_argument("--na-saga", type=Path)
    a = ap.parse_args(argv)
    casos = a.so or (todas() if a.todas else AMOSTRA)
    if a.equipe:
        gente = list({c.split(":")[0]: (c, b) for c, b in reversed(achadas(a.pasta, casos))}.values())[::-1][:5]  # uma pessoa por raca
        shutil.rmtree(a.equipe, ignore_errors=True)
        shutil.copytree(a.base, a.equipe)
        gam = v.gam_de(a.equipe)
        gam.write_bytes(juntar(gam.read_bytes(), gente))
        print(*(c for c, _ in gente), sep="\n")
        return int(len(gente) < min(5, len({c.split(":")[0] for c in casos})))  # uma pessoa de cada raca pedida
    if a.na_saga:
        ruim = na_saga(a.na_saga, casos)
        print(*ruim or [f"{len(casos)} pessoas de raca nova iguais ao livro em todas as paradas"], sep="\n")
        return int(bool(ruim))
    def um(caso):
        nome, erros, b = nome_da(a.pasta, caso), [], None
        for _ in range(1 if a.so_comparar else 2):  # maquina cheia perde clique (24/12): sem save, repete uma vez
            if not a.so_comparar:
                q = subprocess.run(["bash", str(Path(__file__).with_name("prova_criacao_iwd2.sh")), str(a.copia), nome, modo(caso)], capture_output=True, text=True)
                erros = [x for x in q.stdout.splitlines() if "field '?'" not in x and ("attempt" in x or "bad arg" in x or "nao veio" in x)]
            b = ficha(FOTOS / nome)
            if b:
                break
        velha = sem_arquivo(a.copia, caso.split(":")[0])
        if velha:  # 01/01/2027: a 18d acusou tres racas de nao ter o poder, e a copia era anterior a ele
            print(f"{caso}: NAO MEDIDO nesta copia, montada antes destes poderes: {', '.join(velha)}", flush=True)
            return None
        faltas = erros + (conferir(caso, b) if b else ["nenhum save: a criacao nao chegou ao fim"])
        print(f"{caso}: " + ("; ".join(faltas) or "igual ao livro"), flush=True)
        return bool(faltas)
    with ThreadPoolExecutor(a.juntas) as e:
        res = list(e.map(um, casos))
    ruins, velhos = sum(map(bool, res)), res.count(None)
    print(f"{len(casos)} criacao(oes), {ruins} com diferenca, {velhos} sem medir")
    return 1 if ruins else 2 if velhos else 0


if __name__ == "__main__":
    sys.exit(main())
