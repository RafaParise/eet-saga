#!/usr/bin/env python3
"""nucleo_na_final.py - as provas dos pedidos do univo-core na versão final, por pedido (28/12/2026)

Por que existe: as provas do Luth, do Hjollder, do cais e dos contrafeitiços não estavam em roteiro nenhum (nem no provar_final.sh da EET, nem no
fechar_na_final.sh do pc-linux): a versão seria trocada sem elas. Uma partida por vez, pela fila da máquina (~/.cache/eet-vaga.sh).

  python3 nucleo_na_final.py lista                    as provas, os pedidos de cada uma e o tempo
  python3 nucleo_na_final.py rodar COPIA [NOME...]    COPIA = pasta _prova-*, idêntica à versão final; sem NOME, só as que ainda não passaram NESTA cópia
  python3 nucleo_na_final.py placar COPIA             pedido por pedido: CERTO, REPROVADO ou SEM PROVA
Saída 0 = tudo certo; 1 = algo reprovou; 2 = falta prova (mod do Luth fora da cópia, partida que não acabou, cópia que mudou).
Resultado em ~/.cache/nucleo-final/COPIA/NOME.txt e NOME.json. Prova feita em cópia que mudou depois não vale.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import provas_da_final

AQUI = Path(__file__).resolve().parent
SAIDAS = Path(os.environ.get("NUCLEO_FINAL") or Path.home() / ".cache/nucleo-final")
LIVRE_MINIMO = 2 * 10**9  # as 24 do Luth gastam 0,6 GB ao todo (29/12); abaixo disto o disco cheio derruba as outras sessoes
VAGA = os.environ.get("NUCLEO_VAGA", str(Path.home() / ".cache/eet-vaga.sh"))
ESPERA = int(os.environ.get("EET_VAGA_ESPERA") or 10800)  # segundos na fila; vai junto para o vaga.sh, para os dois contarem igual
EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
LUTH = "uvbau1.sto"  # o baú: existe só com o univo_vidente instalado
# nome: (pedidos, minutos, precisa do mod do Luth, programa, argumentos depois de COPIA [DESTINO]); 0 minuto = só lê: sem DESTINO e sem fila
PROVAS = {
    "porta-dimensional": ("P26", 0, False, "conferir_p26.py", []),
    "kits": ("P206", 0, False, EET / "kits_saga.py", []),
    "familiar-nas-lojas": ("P172", 0, False, EET / "familiar_a_venda.py", []),
    "familiar-comprado": ("P172", 4, False, "provar_familiar_comprado.py", []),
    "escolas-luth": ("P288", 0, True, "conferir_escolas.py", ["uvluth1", "uvluth2"]),
    "contrafeiticos": ("P179", 20, False, "contrafeiticos_na_final.py", []),
    "resistencias": ("P163", 4, False, EET / "provar_resistencias.py", []),
    "pericias": ("P90", 2, False, "provar_pericias_iwd2.py", []),
    "talentos-gravados": ("P90", 3, False, "provar_escolha.py", []),
    "talentos-janela": ("P90", 5, False, "provar_janela_talentos.py", []),
    **{f"regras-{m}": ("P276", 7, False, "regras_na_final.py", ["--medida", m]) for m in ("combate", "vida", "sorte")},
    "almas": ("P138", 4, False, "provar_sequencia.py", ["--casos", "almas,almas-norte"]),
    "denaini-adormecidos": ("P82", 7, False, "provar_adormecidos.py", []),
    "vale-1": ("P23 P281", 7, False, "provar_ida_ao_vale.py", ["--desarmados", "--rico"]),
    "vale-2": ("P23 P281", 7, False, "provar_ida_ao_vale.py", ["--desarmados", "--segunda", "--rico"]),
    "cais-fim": ("P59", 3, True, "provar_fim_no_cais.py", []),  # depois da cais: parte do save dela
    "bau": ("P60", 2, True, "provar_bau_luth.py", []),
    "luth-1281": ("P59 P65", 5, True, "provar_luth_1281.py", []),
    "luth-1281-sozinhos": ("P59", 5, True, "provar_luth_1281.py", ["--sem-convidados", "--sem-familiares"]),
    **{f"luth-1281-{c}": ("P59 P293", 6, True, "provar_luth_1281.py", [f"--{c}"]) for c in ("andar", "nada", "venda")},
    **{f"cais-{c}": ("P59 P293", 8, True, "provar_cais.py", [f"--{c}"]) for c in ("andar", "nada")},
    "hjollder-ida-e-volta": ("P63 P294", 6, True, "provar_vitoria_hjollder.py", ["--mod", "--caso", "ida-e-volta"]),
    "cais": ("P59 P65", 7, True, "provar_cais.py", []),
    "athkatla-sem-1281": ("P70 P65", 7, True, "provar_cais.py", ["--sem-1281"]),
    **{f"hjollder-{c}": ("P63 P67", 3, True, "provar_vitoria_hjollder.py", ["--mod", "--caso", c]) for c in ("novo", "conhecido", "meio", "fim")},
    **{f"morte-{c}": ("P65", 3, True, "provar_morte_luth.py", ["--caso", c]) for c in ("para", "presos", "nunca", "uma", "moco")},
}


def digital(copia):
    """caminho, tamanho e data de cada arquivo; fora os .log e o ui.menu, que entra pelo conteúdo (as provas o trocam e devolvem)"""
    h, linhas = hashlib.sha256(), []
    for raiz, _pastas, arqs in os.walk(copia):
        for a in arqs:
            p = Path(raiz) / a
            rel = p.relative_to(copia).as_posix()
            if a.lower().endswith(".log"):
                continue
            if rel == "override/ui.menu":
                linhas.append(rel + hashlib.sha256(p.read_bytes()).hexdigest())
            else:
                s = p.lstat()
                linhas.append(f"{rel} {s.st_size} {s.st_mtime_ns}")
    h.update("\n".join(sorted(linhas)).encode("utf-8", "surrogateescape"))
    return h.hexdigest()


def tem_luth(copia):
    return any(n.lower() == LUTH for n in os.listdir(copia / "override"))


def guardado(copia, nome):
    f = SAIDAS / copia.name / f"{nome}.json"
    return json.loads(f.read_text()) if f.is_file() else {}


def rodar(copia, nomes):
    pasta = SAIDAS / copia.name
    pasta.mkdir(parents=True, exist_ok=True)
    antes, luth = digital(copia), tem_luth(copia)
    nomes = nomes or [n for n in PROVAS if (guardado(copia, n).get("saida"), guardado(copia, n).get("digital")) != (0, antes)]
    amb = provas_da_final.ambiente(copia)  # as bibliotecas que o jogo do Rafael carrega (convidados e desarme)
    print("bibliotecas:", *[Path(x).name for x in amb.get("UVABRIU_SO", "").split()] or ["NENHUMA"], flush=True)
    for n in nomes:
        _pedidos, minutos, precisa, programa, args = PROVAS[n]
        if precisa and not luth:
            print(f"{n}: sem prova, o mod do Luth não está em {copia.name}", flush=True)
            continue
        if minutos and shutil.disk_usage(pasta).free < LIVRE_MINIMO:
            print(f"{n}: disco abaixo de {LIVRE_MINIMO // 10**9} GB; parei antes dela, nunca no meio", flush=True)
            break
        cmd = [sys.executable, str(AQUI / programa), str(copia)]
        cmd = ["bash", VAGA, *cmd, str(pasta / n), *args] if minutos else [*cmd, *args]
        with open(pasta / f"{n}.txt", "w", encoding="utf-8") as txt:
            try:
                # ESPERA é o que a fila aguarda por uma vaga; o resto é a partida com folga. Menos que isso corta a partida no meio (31/12)
                s = subprocess.run(cmd, cwd=AQUI, stdin=subprocess.DEVNULL, stdout=txt, stderr=subprocess.STDOUT, timeout=ESPERA + (5 + 3 * minutos) * 60, env={**amb, "EET_VAGA_ESPERA": str(ESPERA)}).returncode
            except subprocess.TimeoutExpired:
                s = 124
        depois = digital(copia)
        if depois != antes:
            print(f"{n}: a cópia mudou durante a prova; tirar cópia nova antes de seguir", flush=True)
            (pasta / f"{n}.json").write_text(json.dumps({"saida": 3, "digital": depois}))
            return placar(copia, depois)
        (pasta / f"{n}.json").write_text(json.dumps({"saida": s, "digital": antes}))
        print(f"{n}: saída {s}", flush=True)
    return placar(copia, antes)


def placar(copia, agora=None):
    agora, por = agora or digital(copia), {}
    for n, (pedidos, *_r) in PROVAS.items():
        g = guardado(copia, n)
        vale = g.get("digital") == agora
        est = "CERTO" if vale and g["saida"] == 0 else "REPROVADO" if vale and g["saida"] == 1 else "SEM PROVA"
        for p in pedidos.split():
            por.setdefault(p, {})[n] = est
    gerais = set()
    for p in sorted(por, key=lambda x: int(x[1:])):
        est = por[p].values()
        geral = "REPROVADO" if "REPROVADO" in est else "SEM PROVA" if "SEM PROVA" in est else "CERTO"
        print(f"{p}: {geral}" + "".join(f" | {n} {e}" for n, e in por[p].items() if e != "CERTO"))
        gerais.add(geral)
    return 1 if "REPROVADO" in gerais else 2 if "SEM PROVA" in gerais else 0


def main(argv):
    if argv[:1] == ["lista"]:
        for n, (p, m, luth, prog, _a) in PROVAS.items():
            print(f"{n:20} {p:9} {'~%d min' % m if m else 'só lê':8} {prog}{' (mod do Luth)' if luth else ''}")
        return 0
    if len(argv) < 2 or argv[0] not in ("rodar", "placar") or (argv[0] == "placar" and len(argv) > 2):
        print(__doc__)
        return 2
    copia = Path(argv[1]).expanduser().resolve()
    errados = [n for n in argv[2:] if n not in PROVAS]
    if not copia.name.startswith("_prova") or not (copia / "override").is_dir() or errados:
        print(f"prova desconhecida: {' '.join(errados)}" if errados else f"{copia} não é uma cópia _prova-* do jogo: as provas nunca rodam no jogo instalado")
        return 2
    return rodar(copia, argv[2:]) if argv[0] == "rodar" else placar(copia)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
