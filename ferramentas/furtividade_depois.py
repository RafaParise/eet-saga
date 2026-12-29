#!/usr/bin/env python3
"""furtividade_depois.py - P328: a prova do nucleo (univo-core/entregas-eet/provar_furtividade.py) com a nossa pericias.so ligada, numa copia com ou sem o componente 2150.
Uso: ~/.cache/eet-vaga.sh python3 ferramentas/furtividade_depois.py COPIA DESTINO --regra livro [--quantas N] [--segundos N]     as mesmas opcoes e saidas de la"""
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(Path.home() / "Projetos/univo-core/entregas-eet")]
import pericias  # noqa: E402
import provar_furtividade  # noqa: E402
import provas_da_final  # noqa: E402

velho = provas_da_final.ambiente


def ambiente(copia):
    amb, so = dict(velho(copia)), str(pericias.compilar())
    if so not in amb.get("UVABRIU_SO", ""):
        amb["UVABRIU_SO"] = (amb.get("UVABRIU_SO", "") + " " + so).strip()
    return amb


provas_da_final.ambiente = ambiente


def julgar(texto, regra, quantas):
    """O contador le as pericias na hora do dado, quando a pericias.so ja pos nas duas a que vale agora. Cada dado prova sozinho: o numero usado e o da regra, e o desfecho e o da conta. Por isso `quantas` pode ser pouco."""
    gente, entrou = provar_furtividade.ler(texto)
    if not entrou:
        yield None, "o contador nao entrou no jogo"
        return
    for nome, (silencio, sombras, anda) in provar_furtividade.CASOS.items():
        js, c = gente.get(nome, []), {"ato": [0, 0, 0], "parado": [0, 0, 0], "andando": [0, 0, 0]}  # dados, numero errado, desfecho fora da conta
        for ant, j, prox in zip([None, *js], js, js[1:]):
            if j["tipo"] == "confere" and j["modo"] != 3:
                continue
            andou = j["tipo"] == "confere" and ant and (ant["x"], ant["y"]) != (j["x"], j["y"])
            if anda and j["tipo"] == "confere" and not andou:  # foi e voltou ao mesmo ponto entre dois dados: vale o que a biblioteca viu, que se le na claridade
                andou = j["claridade"] == 0 and j["silencio"] == silencio
            k = "ato" if j["tipo"] == "ato" else "andando" if andou else "parado"
            certo = silencio if andou else sombras
            claro = 0 if andou else j["claridade"]
            c[k][0] += 1
            c[k][1] += (j["silencio"], j["sombras"]) != (certo, certo)
            c[k][2] += (prox["modo"] == 3) != (j["dado"] < 100 and certo * (100 - claro) // 100 >= j["dado"])
        diz = f"{nome} Silencio {silencio}, Esconder-se {sombras}, {'andando' if anda else 'parado'}: " + "; ".join(f"{k}: {n} dados, {a} com o numero errado, {b} fora da conta" for k, (n, a, b) in c.items())
        falta = c["ato"][0] < quantas or c["andando" if anda else "parado"][0] < max(1, quantas // 5)
        ruim = any(a or b for _, a, b in c.values())
        yield (False if ruim else None if falta else True), diz


provar_furtividade.julgar = julgar
if __name__ == "__main__":
    sys.exit(provar_furtividade.main())
