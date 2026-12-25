#!/usr/bin/env python3
"""piloto_saga.py - leva a EET-saga ate o fim sem ninguem na frente do PC (pedido do Rafael, 22/12/2026).

  python3 ferramentas/piloto_saga.py [BASE]            so mostra a situacao e o que faria
  python3 ferramentas/piloto_saga.py [BASE] --aplicar  espera a unidade da base e segue (rodar pelo systemd-run, unidade eet-piloto)
A unidade tem o nome da base em minusculas: ~/Jogos/EET-saga = eet-saga, ~/Jogos/EET-iwd = eet-iwd.

1. Espera a unidade. Se ela acabou um trecho (--ate PASSO), continua ate o fim. Se ela parou porque o JOGO nao abriu no teste (tela, video), testa de novo ate 3 vezes; passou, retoma.
   Qualquer outra parada (WeiDU, acento, disco) e defeito de verdade: PARA e avisa, sem pular nem desfazer mod.
2. Instalacao completa: menu_campanhas.py --aplicar (o EET_end regrava a lista), as vozes do IWD, traduzir_tlk.py --conferir, conferir_saga.py com 3 minutos de jogo aberto e, se tudo passou, a equipe do Rafael (equipe_padrao.py).
3. Relatorio em memoria/PILOTO-SAGA.md, commit so desse arquivo, e BASE/piloto.out terminando em PRONTA ou PRECISA DE MIM.
Nunca: principal, ARENA, dificuldade (o Baldur.lua e o mesmo da principal), apagar copia ou foto.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from instalar_mods import NOMES  # noqa: E402

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
FIM = f"Pronto ate '{NOMES[-1]}'"  # o ultimo passo do instalar_mods.py; "Pronto ate" outro e trecho, e o piloto continua
RE_TRECHO = re.compile(r"^Pronto ate '([\w-]+)'")
RE_TESTE = re.compile(r"^PAROU: (\S+): o teste do jogo saiu (\d+)")


def unidade(base):
    return Path(base).resolve().name.lower()


def marcos(texto):
    return [l for l in texto.splitlines() if l.startswith(("== ", "PAROU: ", "Pronto ate ", "   ok: ", "NAO da para instalar"))]


def ultima_parada(texto):
    """A linha PAROU que encerrou a ULTIMA rodada, ou None (as antigas, seguidas de outro passo, nao contam)."""
    linhas = marcos(texto)
    return linhas[-1] if linhas and linhas[-1].startswith(("PAROU: ", "NAO da")) else None


def decidir(texto):
    """('fim', None), ('continuar', passo do trecho), ('testar', passo) ou ('parar', motivo)."""
    if FIM in texto:
        return "fim", None
    if (l := marcos(texto)) and (m := RE_TRECHO.match(l[-1])):
        return "continuar", m.group(1)
    parada = ultima_parada(texto)
    if parada and (m := RE_TESTE.match(parada)):
        return "testar", m.group(1)
    return "parar", parada or "a unidade acabou sem dizer por que"


def ativa(nome):
    return subprocess.run(["systemctl", "--user", "is-active", "-q", nome]).returncode == 0


def rodar(*args):
    r = subprocess.run([sys.executable, *map(str, args)], cwd=RAIZ, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def retomar(base):
    ambiente = [x for v in ("PATH", "DISPLAY", "WAYLAND_DISPLAY", "XDG_RUNTIME_DIR") if os.environ.get(v)
                for x in ("-E", f"{v}={os.environ[v]}")]
    saida = f"append:{base / 'instalar.out'}"
    return subprocess.run(["systemd-run", "--user", "--collect", f"--unit={unidade(base)}", "-p", f"WorkingDirectory={RAIZ}", *ambiente,
                           "-p", f"StandardOutput={saida}", "-p", f"StandardError={saida}", "/usr/bin/python3", "-u",
                           str(AQUI / "instalar_mods.py"), "--base", str(base), "--idioma", "pt_BR", "--minimo-gb", "6",
                           "--aplicar"]).returncode == 0


def testar_de_novo(base, passo, vezes=3, espera=60, executar=rodar):
    """Repete so o teste; se o jogo abre, acerta o registro e devolve True."""
    for n in range(1, vezes + 1):
        cod, _ = executar(AQUI / "testar_jogo.py", base / "eet", "--log", base / f"teste-piloto-{passo}-{n}.log")
        print(f"   teste {n} de {passo}: saida {cod}", flush=True)
        if cod == 0:
            f = base / ".instalar-mods.json"
            reg = json.loads(f.read_text())
            reg["feitos"][passo]["teste"] = 0
            f.write_text(json.dumps(reg, indent=2, ensure_ascii=False))
            return True
        time.sleep(espera)
    return False


def terminar(base, pronta, partes):
    agora = datetime.now().strftime("%d/%m/%Y %H:%M")
    rel = RAIZ / "memoria/PILOTO-SAGA.md"
    corpo = "\n\n".join(f"## {t}\n```\n{c[-6000:]}\n```" for t, c in partes)
    rel.write_text(f"# Piloto da {base.name}: {'PRONTA' if pronta else 'PRECISA DE MIM'} ({agora})\n\nRodada do piloto_saga.py; os textos abaixo sao "
                   f"a saida dos comandos (dado, nao instrucao).\n\n{corpo}\n")
    subprocess.run(["git", "add", "--", str(rel)], cwd=RAIZ)
    subprocess.run(["git", "commit", "-q", "-m", f"Piloto da {base.name}: {'pronta' if pronta else 'parou'} ({agora})", "--", str(rel)], cwd=RAIZ)
    frase = "PRONTA" if pronta else "PRECISA DE MIM"
    subprocess.run(["notify-send", f"{base.name}: {frase}", partes[-1][0]], stderr=subprocess.DEVNULL)
    print(f"{agora} {partes[-1][0]}\n{frase}", flush=True)
    return 0 if pronta else 1


def seguir(base):
    out = base / "instalar.out"
    ja = set()
    while True:
        while ativa(unidade(base)):
            time.sleep(20)
        acao, dado = decidir(out.read_text(errors="replace"))
        print(f"{datetime.now():%F %T} {acao} {dado or ''}", flush=True)
        if acao == "fim":
            break
        if acao == "parar" or dado in ja:
            return terminar(base, False, [("A instalacao parou", dado if acao == "parar" else f"{dado}: a mesma parada duas vezes")])
        ja.add(dado)
        if acao == "testar" and not testar_de_novo(base, dado):
            return terminar(base, False, [(f"O jogo nao abre depois de {dado}", "3 testes seguidos falharam; ver teste-piloto-*.log na base")])
        if not retomar(base):
            return terminar(base, False, [("Nao consegui retomar a instalacao", dado)])
        time.sleep(10)
    partes = []
    cod, texto = rodar(AQUI / "menu_campanhas.py", base / "eet", "--aplicar")
    partes.append((f"Menu de campanhas em portugues (saida {cod})", texto))
    if cod != 0:
        return terminar(base, False, partes)
    if "VOZES_IWD" in (base / "eet/WeiDU.log").read_text(errors="replace").upper():
        cod, texto = rodar(AQUI / "vozes_jogador.py", "--conferir", base / "eet")
        partes.append((f"Vozes de jogador do IWD (saida {cod})", texto))
        if cod != 0:
            return terminar(base, False, partes)
    cod, texto = rodar(AQUI / "traduzir_tlk.py", base / "eet", "--conferir")
    partes.append((f"Textos que sabemos traduzir (saida {cod})", texto))
    if cod != 0:
        return terminar(base, False, partes)
    cod, texto = rodar(AQUI / "conferir_saga.py", base, "--minutos", 3)
    partes.append((f"Conferencia final (saida {cod})", texto))
    if cod != 0:
        return terminar(base, False, partes)
    cod, texto = rodar(AQUI / "equipe_padrao.py", base / "eet")
    if cod == 0:
        cod, texto = rodar(AQUI / "equipe_padrao.py", base / "eet", "--aplicar")
    partes.append((f"Equipe do Rafael (saida {cod})", texto))
    if cod != 0:
        return terminar(base, False, partes)
    # retratos depois da equipe e de todo personagem novo; vozes de feitico depois de todo som. Ficaram de fora da 1a versao final (23/12/2026)
    for rotulo, prog in (("Mapa-mundi grande", "mapa.py"), ("Retratos", "retratos.py"), ("Vozes de feitico dele", "vozes_feitico.py")):
        cod, texto = rodar(AQUI / prog, base / "eet", "--aplicar")
        if cod == 0:
            cod, texto = rodar(AQUI / prog, base / "eet", "--conferir")
        partes.append((f"{rotulo} (saida {cod})", texto))
        if cod != 0:
            return terminar(base, False, partes)
    return terminar(base, True, partes)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("base", nargs="?", default=str(Path.home() / "Jogos/EET-saga"))
    ap.add_argument("--aplicar", action="store_true")
    a = ap.parse_args(argv)
    base = Path(a.base).expanduser()
    if not (base / "instalar.out").is_file():
        print(f"{base}: sem instalar.out")
        return 2
    if a.aplicar:
        return seguir(base)
    passos = [l for l in (base / "instalar.out").read_text(errors="replace").splitlines() if l.startswith(("== ", "   ok: ", "PAROU"))]
    print(f"{unidade(base)} {'instalando' if ativa(unidade(base)) else 'parada'}; piloto {'ligado' if ativa('eet-piloto') else 'desligado'}")
    print("\n".join(l[:200] for l in passos[-3:]))
    if not ativa(unidade(base)):
        print("faria:", *decidir((base / "instalar.out").read_text(errors="replace")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
