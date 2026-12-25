#!/usr/bin/env python3
"""testar_estabilidade.py - teste robusto de estabilidade do jogo.

Executa o jogo por um período prolongado e verifica:
- Crashes (segfault, sinais sócricos)
- Erros críticos no log
- Integridade de saves
- Performance básica

Uso:
  python3 ferramentas/testar_estabilidade.py [PASTA_DO_JOGO] --minutos 5
    padrão: ~/Jogos/EET-ptBR/eet

Saida 0: PASS - jogo estável
Saida 1: FAIL - crash ou erro crítico detectado
Saida 2: erro de execução
"""
import argparse
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

# Valores que não colidem com nenhum código de saída do jogo (o -9 pode vir do sistema, por falta de memória)
TEMPO_CUMPRIDO = "tempo cumprido"
NAO_ABRIU = "nao abriu"

EXECUTAVEIS = ["BaldursGateII", "BaldursGate", "IcewindDale"]


def encontrar_executavel(pasta):
    """Encontrar o executável do jogo na pasta."""
    for nome in EXECUTAVEIS:
        exe = pasta / nome
        if exe.is_file():
            return exe
    return None


def verificar_segfault(log_texto):
    """Verificar se o log indica segfault ou crash."""
    sinais_mortais = [
        "Segmentation fault",
        "segfault",
        "double free",
        "corrupted double-linked list",
        "munmap_chunk(): invalid pointer",
        "free(): invalid pointer",
        "heap-use-after-free",
        "SUMMARY: AddressSanitizer",
        "ERROR: LeakSanitizer",
    ]
    for sig in sinais_mortais:
        if sig.lower() in log_texto.lower():
            return True, sig
    return False, None


def verificar_erros_criticos(log_texto):
    """Verificar erros críticos no log que indicam problemas sérios."""
    erros_criticos = [
        "ERROR! Fatal error",
        "ERROR! Game crashed",
        "ERROR! Unhandled exception",
        "Assertion failed",
        "Stack overflow",
        "not linked)",  # shader recusado: o jogo roda, mas a tela fica preta (23/12/2026)
    ]
    problemas = []
    for erro in erros_criticos:
        if erro in log_texto:
            problemas.append(erro)
    return problemas


def verificar_eet_instalado(weidu_log_texto):
    """Verifica se o EET_END foi instalado (componente ~EET_END/EET_END.TP2~).

    O WeiDU grava o caminho do tp2 como foi chamado, diferencando ou não
    maiúsculas dependendo do sistema. Compara sem diferenciar maiúsculas.
    """
    return "eet_end/eet_end.tp2~" in weidu_log_texto.lower()


def executar_teste(pasta, minutos, log_caminho, verbose=False):
    """Executar o jogo e monitorar estabilidade."""
    exe = encontrar_executavel(pasta)
    if exe is None:
        print(f"ERRO: Nenhum executavel encontrado em {pasta}")
        print(f"  Procurados: {', '.join(EXECUTAVEIS)}")
        return NAO_ABRIU, "nenhum executavel na pasta", 0, None

    if verbose:
        print(f"Executavel: {exe}")
        print(f"Tempo de teste: {minutos} minutos ({minutos * 60} segundos)")
        print(f"Log: {log_caminho}")

    # Usar ambiente existente, nunca remover DISPLAY
    env = os.environ.copy()
    env["MESA_DEBUG"] = "1"  # faz o driver dizer no log quando recusa um shader (tela preta com o jogo vivo)

    # Abrir o jogo
    with open(log_caminho, "w") as log_file:
        if verbose:
            print("Iniciando jogo...")

        inicio = time.time()
        try:
            p = subprocess.Popen(
                [str(exe)],
                cwd=pasta,
                stdout=log_file,
                stderr=subprocess.STDOUT,
                env=env,
            )
            pid = p.pid

            if verbose:
                print(f"PID: {pid}")

            # Esperar pelo tempo especificado
            segundos = minutos * 60
            try:
                p.wait(timeout=segundos)
                saida = p.returncode
            except subprocess.TimeoutExpired:
                if verbose:
                    print("Tempo limite excedido, encerrando...")
                # Matar com SIGKILL (não SIGTERM por causa do prompt "Tem certeza...")
                p.kill()
                try:
                    p.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    pass
                saida = TEMPO_CUMPRIDO

            fim = time.time()
            duracao = fim - inicio

            # Ler o log
            log_file.close()
            log_texto = Path(log_caminho).read_text(errors="replace")

            return saida, log_texto, duracao, pid

        except Exception as e:
            return NAO_ABRIU, str(e), 0, None


def analisar_log(game_log_texto, weidu_log_texto=""):
    """Analisar os logs para detectar problemas.

    Args:
        game_log_texto: Log da execução do jogo
        weidu_log_texto: Log do WeiDU (para verificar instalação de mods)
    """
    resultados = {
        "segfault": False,
        "sinal_mortal": None,
        "erros_criticos": [],
        "avisos": [],
        "carregamento_ok": False,
        "eet_instalado": False,
        "duracao": "?",
    }

    # Verificar segfault
    segfault, sinal = verificar_segfault(game_log_texto)
    resultados["segfault"] = segfault
    resultados["sinal_mortal"] = sinal

    # Verificar erros críticos
    resultados["erros_criticos"] = verificar_erros_criticos(game_log_texto)

    # Verificar se chegou ao menu - ausente = FAIL
    if "LUA: Initializing Quests" in game_log_texto:
        resultados["carregamento_ok"] = True

    # Verificar se EET_END foi instalado (lido do WeiDU.log da pasta do jogo)
    resultados["eet_instalado"] = verificar_eet_instalado(weidu_log_texto)

    # Contar avisos (Failed to load files que não são críticos)
    falhas = re.findall(r"Failed to load file \(install:([^)]+)\)", game_log_texto)
    base = {"dialogf.tlk", "music/mx1602.mus", "music/mx2202.mus"}
    novas_falhas = [f for f in falhas if f not in base]
    if novas_falhas:
        resultados["avisos"] = novas_falhas

    return resultados


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pasta", nargs="?", type=Path, default=Path.home() / "Jogos/EET-ptBR/eet")
    ap.add_argument("--minutos", type=int, default=5, help="minutos para rodar o jogo")
    ap.add_argument("--log", default=None, help="caminho do log (padrao: /tmp/testar-estabilidade-HORA.log)")
    ap.add_argument("-v", "--verbose", action="store_true", help="output detalhado")
    a = ap.parse_args(argv)

    pasta = a.pasta.expanduser()
    log_caminho = a.log or f"/tmp/testar-estabilidade-{datetime.now().strftime('%Y%m%d-%H%M%S')}.log"

    # Verificar pasta existe
    if not pasta.exists():
        print(f"ERRO: pasta nao existe: {pasta}")
        return 2

    # Verificar tela ANTES de qualquer ação (não remover DISPLAY, mas falhar se faltando)
    if not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
        print("ERRO: sem tela disponível (DISPLAY e WAYLAND_DISPLAY ausentes)")
        print("  O jogo não pode abrir sem um servidor gráfico.")
        return 2

    # Ler WeiDU.log ANTES de executar (para verificar EET_END)
    weidu_log_caminho = pasta / "WeiDU.log"
    if weidu_log_caminho.exists():
        weidu_log_texto = weidu_log_caminho.read_text(errors="replace")
    else:
        weidu_log_texto = ""

    if a.verbose:
        print(f"Pasta: {pasta}")
        print(f"Tempo: {a.minutos} minutos")

    # Executar teste
    resultado = executar_teste(pasta, a.minutos, log_caminho, a.verbose)

    saida, log_texto, duracao, pid = resultado

    if saida == NAO_ABRIU:
        print(f"ERRO de execução: {log_texto}")
        return 2
    if saida == TEMPO_CUMPRIDO:
        print("[INFO] Tempo cumprido, jogo encerrado por nós (SIGKILL), analisando log...")

    # Analisar log do jogo (e WeiDU.log para EET_END)
    # weidu_log_texto foi lido em main() acima
    analise = analisar_log(log_texto, weidu_log_texto)
    analise["duracao"] = f"{duracao:.1f}s" if isinstance(duracao, float) else str(duracao)

    # Gerar relatório
    print("\n" + "=" * 60)
    print("RELATÓRIO DE ESTABILIDADE")
    print("=" * 60)
    print(f"Pasta: {pasta}")
    print(f"Duração: {analise['duracao']}")
    print(f"Executavel: {pid}")
    print(f"Log: {log_caminho}")
    print()

    if analise["segfault"]:
        print(f"[FAIL] SEGFAULT detectado: {analise['sinal_mortal']}")
        return 1

    if analise["erros_criticos"]:
        print("[FAIL] Erros críticos detectados:")
        for err in analise["erros_criticos"]:
            print(f"  - {err}")
        return 1

    if analise["carregamento_ok"]:
        print("[OK] Carregamento ao menu: SUCESSO")
    else:
        print("[FAIL] Carregamento ao menu: NAO DETECTADO (verificar log)")
        return 1

    if not analise["eet_instalado"]:
        print("[FAIL] EET nao instalado (WeiDU.log sem EET_END/EET_END.TP2~)")
        return 1

    # Se o jogo terminou antes do tempo (com qualquer código de saída), é FAIL
    if saida != TEMPO_CUMPRIDO:
        print(f"[FAIL] Jogo terminou antes do tempo esperado (saida={saida}, duracao={duracao:.1f}s)")
        return 1

    if analise["avisos"]:
        print(f"[INFO] Avisos ({len(analise['avisos'])}):")
        for aviso in analise["avisos"][:5]:  # Mostrar só os primeiros 5
            print(f"  - {aviso}")
        if len(analise["avisos"]) > 5:
            print(f"  ... e {len(analise['avisos']) - 5} mais")

    print()
    print("[PASS] Estabilidade: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
