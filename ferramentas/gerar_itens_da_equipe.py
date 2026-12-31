#!/usr/bin/env python3
"""gerar_itens_da_equipe.py - P379 a P382: monta a pasta mods/univo_eet/itens_da_equipe/ do componente 2660 (tabelas, textos, roteiro e icones) a partir de docs/objetos. Nunca escreve no jogo.

O que vai para o git: dados.tph, textos.tra e monte.baf, que so tem o que e nosso. Os .bam saem do desenho do jogo e ficam fora: gerar NA HORA de montar.
Uso: python3 ferramentas/gerar_itens_da_equipe.py [JOGO] [--mod mods/univo_eet]     sem JOGO, so os textos; com JOGO, tambem os 41 icones. Depois: itens_da_equipe_certos.py JOGO
Saida 0 = gravou tudo; 1 = o que falta
"""
import argparse
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import objetos_das_biografias as o  # noqa: E402

NUM = {n: i for i, n in enumerate(o.QUEM, 1)}  # a mesma ordem da UVBIO: a das fichas em ordem de nome
MARCA, MONTE = "UVSEIS", "UVSEISMO"
PASTA = "itens_da_equipe"


def arquivo(k, x):
    """uv + numero do dono + 4 letras do item: arco_rafael -> uv1arco"""
    return f"uv{NUM[x['dono']]}{k.split('_')[0][:4]}"


def lista_do_monte(itens, monte):
    return [(arquivo(k, itens[k]) if k in itens else k, carga) for k, carga, _ in monte]


def dados(itens, monte):
    lin = ["// gerado por ferramentas/gerar_itens_da_equipe.py: nao editar a mao", "ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_ie_ficha BEGIN"]
    lin += [f"  ~{n}~ => {i}" for n, i in NUM.items()] + ["END", "ACTION_DEFINE_ASSOCIATIVE_ARRAY uv_ie_monte BEGIN"]
    lin += [f"  ~{i:03}~, ~{a}~ => {c}" for i, (a, c) in enumerate(lista_do_monte(itens, monte), 1)] + ["END", "DEFINE_ACTION_MACRO uv_ie_itens BEGIN"]
    for i, (k, x) in enumerate(itens.items(), 1):
        n = {"dono": NUM[x["dono"]], "nome": 1000 + i, "historia": 2000 + i, **({"diz": 3000 + i} if "diz" in x else {}), **({"soma": x["soma"]} if x.get("soma") else {}),
             **({"op": x["efeito"][0], "valor": x["efeito"][1]} if "efeito" in x else {}), **({"sozinho": 1} if x["tipo"] == "bônus" else {}), **({"lembranca": 1} if x["tipo"] == "lembrança" else {}), **x.get("cores", {})}
        s = {"arq": arquivo(k, x), "base": x["base"], **({"arte": x["icone"]} if x["icone"] else {}), **({"figura": x["figura"]} if "figura" in x else {})}
        lin.append("  LAF uv_ie_item INT_VAR " + " ".join(f"{a} = {b}" for a, b in n.items()) + " STR_VAR " + " ".join(f"{a} = ~{b}~" for a, b in s.items()) + " END")
    return "\n".join(lin + ["END", ""])


def textos(itens):
    lin = ["// gerado por ferramentas/gerar_itens_da_equipe.py: nao editar a mao"]
    for i, x in enumerate(itens.values(), 1):
        lin += [f"@{1000 + i} = ~{x['nome']}~", f"@{2000 + i} = ~{x['descricao']}~"] + ([f"@{3000 + i} = ~{x['diz']}~"] if "diz" in x else [])
    return "\n".join(lin + [""])


def roteiro():
    """cada um dos seis se anuncia, em qualquer lugar da equipe; com os seis, um monte some e o outro aparece no mesmo passo, uma vez so"""
    blocos = [f"""IF
  Global("{MONTE}","OH9310",0)
  Global("{MARCA}{i}","OH9310",0)
  TriggerOverride(Player{j},Global("{MARCA}","LOCALS",{i}))
THEN
  RESPONSE #100
    SetGlobal("{MARCA}{i}","OH9310",1)
    Continue()
END
""" for i in NUM.values() for j in range(1, 7)]
    todos = "\n".join(f'  Global("{MARCA}{i}","OH9310",1)' for i in NUM.values())
    return "// gerado por ferramentas/gerar_itens_da_equipe.py: nao editar a mao\n" + "\n".join(blocos) + f"""
IF
  Global("{MONTE}","OH9310",0)
{todos}
THEN
  RESPONSE #100
    SetGlobal("{MONTE}","OH9310",1)
    ContainerEnable("UVARSEN",FALSE)
    ContainerEnable("{MONTE}",TRUE)
    Continue()
END
"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path, nargs="?")
    ap.add_argument("--mod", type=Path, default=o.RAIZ / "mods/univo_eet")
    a = ap.parse_args(argv)
    itens, monte = o.ler()[4], json.loads((o.DADOS / "monte.json").read_text(encoding="utf-8"))["monte"]
    nomes = [arquivo(k, x) for k, x in itens.items()]
    r = [f"nome repetido: {n}" for n in {n for n in nomes if nomes.count(n) > 1}] + [f"{k}: til no texto" for k, x in itens.items() if "~" in x["nome"] + x["descricao"] + x.get("diz", "")]
    fora = a.mod / PASTA
    fora.mkdir(parents=True, exist_ok=True)
    for n, t in (("dados.tph", dados(itens, monte)), ("textos.tra", textos(itens)), ("monte.baf", roteiro())):
        (fora / n).write_text(t, encoding="utf-8")
    if a.jogo:
        import icones_da_equipe
        with tempfile.TemporaryDirectory() as t:
            if icones_da_equipe.main([str(a.jogo), t]):
                r.append("icones: ver acima")
            for k, x in itens.items():
                if (p := Path(t) / f"{k}.bam").exists():
                    (fora / f"{arquivo(k, x)}.bam").write_bytes(p.read_bytes())
    print(*r, f"{len(itens)} itens em {fora}{'' if a.jogo else ', SEM os icones'}; {len(r)} falta(s)", sep="\n")
    return int(bool(r))


if __name__ == "__main__":
    sys.exit(main())
