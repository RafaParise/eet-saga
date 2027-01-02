#!/usr/bin/env python3
"""provas_da_final.py - roda numa CÓPIA da versão final, em fila, as provas de 26/12 (FECHAR-NA-FINAL.md) e diz o que falta (univo-core)

Cada prova mede o que está INSTALADO: nada é posto pelo programa. Uma por vez, pela fila comum das partidas (~/.cache/eet-vaga.sh). Prova que já saiu 0 com o mesmo jogo não repete.
Uso: python3 provas_da_final.py estado COPIA              o que passou, falhou e falta (só lê)
     python3 provas_da_final.py rodar COPIA [NOME ...]     roda as que faltam, ou só as nomeadas (~2 h tudo, metade dos ofícios; pôr por systemd-run)
Saída 0 = todas em 0; 1 = alguma falhou; 2 = falta rodar
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

AQUI, SAIDA = Path(__file__).resolve().parent, Path.home() / ".cache/provas-da-final"
EET = Path.home() / "Projetos/Enhanced Edition Trilogy (EET)/ferramentas"
VAGA = Path.home() / ".cache/eet-vaga.sh"
VOLTA = str(Path.home() / ".cache/eet-prova-volta/base")
# a equipe criada: o save de Prólogo do BG1 que veio do Windows
CRIADOS = next(iter(sorted((Path.home() / "Jogos/_saves-do-windows/Baldur's Gate - Enhanced Edition/save").glob("000000007-*"))), Path("sem-save"))
OITO = ["--base", VOLTA, "--equipe", str(CRIADOS)]
SORTEIO = {"mapa": 3, "mapa-controle": 3}  # quantas vezes tentar quando sai "sem prova": o jogo sorteia emboscada na estrada
PROVAS = {  # nome: (pedido, programa, argumentos depois de COPIA e DESTINO; None = programa que só lê e não tem DESTINO)
    "encontros": ("P239 P240", "encontros_montar.py", None),
    "conversas": ("P34", "conversas_do_familiar.py", None),
    "emboscadas": ("P239 P240", "provar_emboscadas.py", []),
    "mochila": ("P34", "provar_conversa_familiar.py", []),
    "morte": ("P34", "provar_morte_familiar.py", []),
    "fora": ("P229 P236", "provar_dono_fora.py", []),
    "trono": ("P229 P82", "provar_trono.py", ["--familiares", "--convidados", "--instalado"]),
    "trono-mochila": ("P229 P82", "provar_trono.py", ["--familiares", "--instalado", "--mochila"]),
    "captura": ("P229 P82", "provar_captura.py", ["--instalado"]),
    "cenas": ("P82", "provar_resgate_familiar.py", []),
    "plano": ("P82", "provar_plano_bolso.py", []),
    "mapa": ("P82", "provar_religa_mapa.py", ["--base", VOLTA]),
    "mapa-controle": ("P82", "provar_religa_mapa.py", ["--base", VOLTA, "--sem-vizinho"]),
    "morte-convidado": ("P227", "provar_morte_convidado.py", [*OITO, "--veu"]),
    "sem-corpo": ("P227", "provar_morte_convidado.py", [*OITO, "--sem-corpo", "16"]),
    "resgate-dynaheir": ("P227", EET / "provar_resgate_dynaheir.py", OITO),
    "evocados": ("P270", EET / "provar_evocados.py", []),
    "interface": ("P82 P50", "provar_divida_interface.py", []),
    "interface-2": ("P82 P50", "provar_divida_interface.py", ["--segunda"]),
    "luta": ("P231", "provar_convidado_luta.py", []),
    "loja": ("P228", "provar_loja_convidado.py", []),
    "dragonspear": ("P227", "provar_dragonspear_convidados.py", []),
    "captura-morto": ("P283", "provar_captura_morto.py", ["--instalado"]),
    "morto-vale-1": ("P283", "provar_morto_na_viagem.py", ["--tudo"]),
    "morto-vale-2": ("P283", "provar_morto_na_viagem.py", ["--segunda", "--tudo"]),
    "morta-trono": ("P283", "provar_trono.py", ["--convidados", "--morta", "--instalado"]),
    # 24 partidas, ~1 h: os quinze gestos no diario, e as folhas de foto para olhar. Em 30/12, na leva 15, deram 0
    "oficios": ("P352 P353 P354 P355", EET / "provar_gestos.py", [*OITO, "--corpo", "0x6300,0x6302,0x6210", "--oficios", "todos", "--juntos", "2"]),
}


def impressao(copia):
    """o que identifica a montagem: o WeiDU.log inteiro"""
    return hashlib.sha256(next(p for p in copia.iterdir() if p.name.lower() == "weidu.log").read_bytes()).hexdigest()[:16]


def comando(nome, copia, saida):
    _, prog, args = PROVAS[nome]
    c = ["python3", str(AQUI / prog)]
    if args is None:
        return c + (["conferir"] if nome == "encontros" else []) + [str(copia)]
    return [str(VAGA), *c, str(copia), str(saida / nome), *args]


def ambiente(copia):
    """o mesmo jogo que o Rafael abre: com a biblioteca dos convidados e a do desarme, as que o crash_eet.py poe (27/12: sem elas o P23 dava certo na prova e errado no jogo). Prova que escolhe a sua segue com a dela"""
    if str(EET) not in sys.path:
        sys.path.insert(0, str(EET))
    import crash_eet
    antes = os.environ.pop("LD_PRELOAD", None)
    try:
        so = crash_eet.com_convidados(copia).get("LD_PRELOAD", "")
    finally:
        if antes is not None:
            os.environ["LD_PRELOAD"] = antes
    return {**os.environ, "UVABRIU_SO": so} if so else dict(os.environ)


def estado(saida, marca):
    """{prova: saída} das que rodaram com esta montagem"""
    f = saida / "resultado.json"
    d = json.loads(f.read_text()) if f.exists() else {}
    return {n: r["saida"] for n, r in d.items() if n in PROVAS and r["jogo"] == marca}


def anotar(saida, nome, codigo, marca):
    f = saida / "resultado.json"
    d = json.loads(f.read_text()) if f.exists() else {}
    d[nome] = {"saida": codigo, "jogo": marca, "quando": time.strftime("%d/%m %H:%M")}
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1))


def main(argv=None):
    a = list(sys.argv[1:] if argv is None else argv)
    if len(a) < 2 or a[0] not in ("estado", "rodar") or set(a[2:]) - set(PROVAS):
        print(__doc__, "\nProvas:", *PROVAS)
        return 2
    copia, saida = Path(a[1]), SAIDA / Path(a[1]).resolve().name
    if not copia.resolve().name.startswith("_prova"):
        print("só roda numa cópia chamada _prova-*")
        return 2
    marca = impressao(copia)
    saida.mkdir(parents=True, exist_ok=True)
    if a[0] == "rodar":
        feitas, amb = estado(saida, marca), ambiente(copia)
        print("bibliotecas:", *[Path(x).name for x in amb.get("UVABRIU_SO", "").split()] or ["NENHUMA"], flush=True)
        for nome in a[2:] or [n for n in PROVAS if feitas.get(n) != 0]:
            for _ in range(SORTEIO.get(nome, 1)):
                with (saida / f"{nome}.log").open("w") as log:
                    codigo = subprocess.run(comando(nome, copia, saida), cwd=AQUI, env=amb, stdout=log, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL).returncode
                if codigo != 2:
                    break
            anotar(saida, nome, codigo, marca)
            print(nome, codigo, flush=True)
    r = estado(saida, marca)
    for n, (pedido, *_) in PROVAS.items():
        print(f"{'falta' if n not in r else 'certa' if r[n] == 0 else 'sem prova' if r[n] == 2 else 'FALHOU'}  {n} ({pedido})  {saida / n}.log")
    return 1 if any(r.get(n) not in (0, 2, None) for n in PROVAS) else 2 if any(r.get(n) != 0 for n in PROVAS) else 0


if __name__ == "__main__":
    sys.exit(main())
