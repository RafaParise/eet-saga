#!/usr/bin/env python3
"""bgee_ptbr.py - monta o BG:EE em pt_BR (DLC Merger + EE Fixpack + BG1UB traduzido) que o EET vai importar.

Por que existe (20/12/2026, Claude, 14a sessao): o EET importa o BG:EE NO IDIOMA da instalacao. No bgee/ de agora o Fixpack
e o BG1UB foram instalados com lang_dir = en_US: o lang/en_US/dialog.tlk tem 71.596 textos e o lang/pt_BR/dialog.tlk so
71.404 (os 8 do Fixpack e os 184 do BG1UB nao existem em pt_BR). Um EET em pt_BR feito sobre ele mostraria texto vazio.

O que faz, numa COPIA (o bgee/ e o eet/ nao mudam):
  1. copia por reflink a FOTO (padrao: _fotos/bgee-ANTES-BG1UB = Steam limpo + DLC Merger + Fixpack #0 #2, en_US) para
     BASE/bgee-pt.tmp (custa quase zero no btrfs);
  2. desinstala o Fixpack ingles (#2 e #0) com o WeiDU; o lang/pt_BR/dialog.tlk nao pode mudar (o WeiDU nao encolhe o TLK
     ao desinstalar: o en_US fica com 8 textos sobrando; o bgee-pt so vale para o jogo em pt_BR);
  3. weidu.conf = pt_BR;  4. Fixpack #0 de novo, agora no pt_BR (o Fixpack nao tem pt_BR: os poucos textos dele entram em
     ingles; o #2 "Game Text Update" so existe para en/ru/zh/fr e o proprio tp2 o recusa em pt_BR, entao fica fora);
  5. poe a nossa traducao no BG1UB (traduzir_mods.py acrescentar bg1ub) e descobre o numero do pt_BR no tp2 (o ultimo
     LANGUAGE; hoje 8);  6. instala os MESMOS componentes do BG1UB do bgee/WeiDU.log (o gosto do Rafael);
  7. confere o WeiDU.log (idioma certo em todos) e os textos novos do TLK pt_BR (mais de 10 com cara de ingles reprova:
     pegou o extra.tra do BG1UB sobrescrito em 20/12/2026) e troca bgee-pt.tmp -> bgee-pt.
Cada passo pula se ja foi feito (registro em BASE/.bgee-ptbr.json). Depois: refazer_eet.py --idioma pt_BR --bgee BASE/bgee-pt.

Uso:
  python3 ferramentas/bgee_ptbr.py              simulacao: confere e mostra o plano (nada muda)
  python3 ferramentas/bgee_ptbr.py --aplicar    faz (alguns minutos)
  python3 ferramentas/bgee_ptbr.py --desfazer   move bgee-pt (e o .tmp) para _fotos/bgee-pt-desfeito-HORA
  --base DIR (padrao ~/Jogos/EET)   --foto DIR (padrao BASE/_fotos/bgee-ANTES-BG1UB)
Saida 0 = ok; 2 = pre-requisito faltando ou passo falhou (rodar de novo continua do ponto).
"""
import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import traduzir_mods  # noqa: E402

REGISTRO = ".bgee-ptbr.json"
FIXPACK_TP2 = "EEFixpack/setup-eefixpack.tp2"
BG1UB_TP2 = "bg1ub/bg1ub.tp2"
COMUM = ["./weidu", "--noautoupdate", "--no-exit-pause", "--skip-at-view"]


def hora():
    return time.strftime("%Y%m%d-%H%M%S")


def ler_log(pasta):
    f = Path(pasta) / "WeiDU.log"
    return f.read_text(errors="replace") if f.is_file() else ""


def textos_tlk(arquivo):
    """Numero de textos de um dialog.tlk (cabecalho TLK V1: contagem nos bytes 10-13); None se nao existe."""
    f = Path(arquivo)
    if not f.is_file():
        return None
    with open(f, "rb") as arq:
        cab = arq.read(18)
    if cab[:8] != b"TLK V1  ":
        raise SystemExit(f"{f}: nao e um TLK V1")
    return struct.unpack("<I", cab[10:14])[0]


INGLES = re.compile(r"\b(the|you|your|and|is|are|of|to|have|with|this|that|what|not)\b", re.I)
LIMITE_INGLES = 10  # o Fixpack poe 8 textos curtos em ingles (nomes, sem estas palavras); acima disto e traducao perdida


def textos_novos(arquivo, inicio):
    """[(numero, texto)] do TLK a partir de inicio."""
    dados = Path(arquivo).read_bytes()
    n, base = struct.unpack("<II", dados[10:18])
    saida = []
    for i in range(inicio, n):
        e = 18 + 26 * i
        o, tam = struct.unpack("<II", dados[e + 18:e + 26])
        saida.append((i, dados[base + o:base + o + tam].decode("utf-8", "replace")))
    return saida


def ingles_suspeito(arquivo, inicio):
    """Textos novos com 2 ou mais palavras inglesas comuns (o BG1UB que entrou sem traducao em 20/12/2026)."""
    return [(i, t) for i, t in textos_novos(arquivo, inicio) if len(INGLES.findall(t)) >= 2]


def componentes(log_texto, tp2):
    """Lista dos componentes de um mod no texto do WeiDU.log, na ordem (ex.: BG1UB/BG1UB.TP2 -> [0, 11, ...])."""
    padrao = re.compile(r"^~" + re.escape(tp2) + r"~\s+#(\d+)\s+#(\d+)", re.M | re.I)
    return [int(c) for _, c in padrao.findall(log_texto)]


def idiomas_por_componente(log_texto, tp2):
    padrao = re.compile(r"^~" + re.escape(tp2) + r"~\s+#(\d+)\s+#(\d+)", re.M | re.I)
    return {int(c): int(lang) for lang, c in padrao.findall(log_texto)}


def numero_ptbr(tp2):
    """O numero do --language do pt_BR = posicao do LANGUAGE com a marca do traduzir_mods (contando de 0)."""
    texto = Path(tp2).read_text(encoding="utf-8", errors="replace")
    langs = [m.start() for m in re.finditer(r"^LANGUAGE\b", texto, re.M)]
    marca = texto.find(traduzir_mods.MARCA)
    if marca < 0:
        raise SystemExit(f"{tp2}: sem o LANGUAGE pt_BR do traduzir_mods")
    return sum(1 for p in langs if p < marca)  # a MARCA vem logo antes do LANGUAGE novo


def lang_dir(pasta):
    f = Path(pasta) / "weidu.conf"
    m = re.search(r"lang_dir\s*=\s*(\S+)", f.read_text()) if f.is_file() else None
    return m.group(1) if m else None


def ler_registro(base):
    f = base / REGISTRO
    return json.loads(f.read_text()) if f.is_file() else {}


def gravar_registro(base, reg):
    (base / REGISTRO).write_text(json.dumps(reg, indent=2, ensure_ascii=False))


def conferir(base, foto, reg):
    erros = []
    log_foto = ler_log(foto).upper()
    if not reg.get("copiado"):
        if not foto.is_dir():
            erros.append(f"falta a foto {foto}")
        else:
            if "DLCMERGER/DLCMERGER.TP2" not in log_foto:
                erros.append(f"{foto}/WeiDU.log sem o DLC Merger")
            if "BG1UB/BG1UB.TP2" in log_foto or "EET/EET.TP2" in log_foto:
                erros.append(f"{foto}/WeiDU.log ja tem BG1UB ou EET: nao e a foto certa")
            for p in ("weidu", BG1UB_TP2, FIXPACK_TP2, "lang/pt_BR/dialog.tlk"):
                if not (foto / p).exists():
                    erros.append(f"falta {foto / p}")
    if not componentes(ler_log(base / "bgee"), "BG1UB/BG1UB.TP2"):
        erros.append(f"{base}/bgee/WeiDU.log sem o BG1UB: de onde tirar a lista de componentes?")
    pronto = traduzir_mods.SAIDA / "bg1ub" / traduzir_mods.MODS["bg1ub"]["idioma"]
    if not pronto.is_dir():
        erros.append(f"falta a traducao montada {pronto} (traduzir_mods.py montar bg1ub --aplicar)")
    if (base / "bgee-pt").exists() and not reg.get("pronto"):
        erros.append(f"{base}/bgee-pt existe sem registro de pronto: olhar antes (--desfazer guarda em _fotos)")
    return erros


def rodar(cmd, cwd, log):
    print(f"  $ {' '.join(map(str, cmd))}   (em {cwd}; saida em {log})", flush=True)
    with open(log, "w") as f:
        return subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT).returncode


def aplicar(base, foto, reg, executar=rodar):
    tmp, final = base / "bgee-pt.tmp", base / "bgee-pt"
    h = reg.setdefault("hora", hora())
    if reg.get("pronto"):
        print(f"{final} ja esta pronto (registro {base / REGISTRO})")
        return 0
    if not reg.get("copiado"):
        if tmp.exists():
            shutil.rmtree(tmp)
        print(f"1. copia por reflink: {foto} -> {tmp}")
        subprocess.run(["cp", "-a", "--reflink=always", str(foto), str(tmp)], check=True)
        reg["copiado"] = True
        reg["textos_pt_inicio"] = textos_tlk(tmp / "lang/pt_BR/dialog.tlk")
        gravar_registro(base, reg)
    # So as linhas que comecam com ~ contam: o WeiDU deixa "// Recently Uninstalled: ~EEFIXPACK/..." no log.
    if componentes(ler_log(tmp), "EEFIXPACK/SETUP-EEFIXPACK.TP2") and lang_dir(tmp) != "pt_BR":
        print("2. desinstalar o Fixpack ingles (#2 e #0)")
        cod = executar(COMUM + ["--force-uninstall", "2", "--force-uninstall", "0", FIXPACK_TP2], tmp,
                       base / f"weidu-bgee-pt-tirar-fixpack-{h}.log")
        if cod != 0 or componentes(ler_log(tmp), "EEFIXPACK/SETUP-EEFIXPACK.TP2"):
            raise SystemExit(f"desinstalar o Fixpack falhou (codigo {cod}); veja o log")
        # O WeiDU NAO encolhe o dialog.tlk ao desinstalar (o en_US fica com os 8 textos do Fixpack, sem uso; 20/12/2026).
        # O que importa e o pt_BR nao ter mudado.
        pt = textos_tlk(tmp / "lang/pt_BR/dialog.tlk")
        if pt != reg["textos_pt_inicio"]:
            raise SystemExit(f"o pt_BR mudou ao tirar o Fixpack ingles ({reg['textos_pt_inicio']} -> {pt}): olhar o log")
    if lang_dir(tmp) != "pt_BR":
        print("3. weidu.conf -> pt_BR")
        (tmp / "weidu.conf").write_text("lang_dir = pt_BR\n")
    pt = ["--use-lang", "pt_BR"]
    if componentes(ler_log(tmp), "EEFIXPACK/SETUP-EEFIXPACK.TP2") != [0]:
        print("4. Fixpack #0 no pt_BR (texto dele em ingles; #2 nao existe em pt_BR)")
        cod = executar(COMUM + pt + ["--language", "0", "--force-install", "0", FIXPACK_TP2], tmp,
                       base / f"weidu-bgee-pt-fixpack-{h}.log")
        if cod not in (0, 3) or componentes(ler_log(tmp), "EEFIXPACK/SETUP-EEFIXPACK.TP2") != [0]:
            raise SystemExit(f"Fixpack #0 falhou (codigo {cod}); veja o log")
    print("5. traducao do BG1UB no tp2")
    traduzir_mods.acrescentar("bg1ub", tmp, True)
    lingua = numero_ptbr(tmp / BG1UB_TP2)
    reg["bg1ub_language"] = lingua
    lista = componentes(ler_log(base / "bgee"), "BG1UB/BG1UB.TP2")
    falta = [c for c in lista if c not in componentes(ler_log(tmp), "BG1UB/BG1UB.TP2")]
    if falta:
        print(f"6. BG1UB --language {lingua}: {len(falta)} componente(s) {falta}")
        args = []
        for c in falta:
            args += ["--force-install", str(c)]
        cod = executar(COMUM + pt + ["--language", str(lingua)] + args + [BG1UB_TP2], tmp,
                       base / f"weidu-bgee-pt-bg1ub-{h}.log")
        if cod not in (0, 3):
            raise SystemExit(f"BG1UB falhou (codigo {cod}); veja o log")
    print("7. conferencia")
    instalados = idiomas_por_componente(ler_log(tmp), "BG1UB/BG1UB.TP2")
    faltando = [c for c in lista if c not in instalados]
    errados = [c for c, lg in instalados.items() if lg != lingua]
    if faltando or errados:
        raise SystemExit(f"BG1UB: faltam {faltando}; idioma errado em {errados}")
    suspeitos = ingles_suspeito(tmp / "lang/pt_BR/dialog.tlk", reg["textos_pt_inicio"])
    reg["ingles_suspeito"] = len(suspeitos)
    gravar_registro(base, reg)
    if len(suspeitos) > LIMITE_INGLES:
        amostra = "; ".join(f"{i}: {t[:60]}" for i, t in suspeitos[:5])
        raise SystemExit(f"{len(suspeitos)} textos novos do pt_BR parecem ingles (limite {LIMITE_INGLES}): {amostra}")
    reg["textos_pt_fim"] = textos_tlk(tmp / "lang/pt_BR/dialog.tlk")
    reg["textos_en_fim"] = textos_tlk(tmp / "lang/en_US/dialog.tlk")
    tmp.rename(final)
    reg["pronto"] = str(final)
    gravar_registro(base, reg)
    print(f"Pronto: {final}. dialog.tlk pt_BR {reg['textos_pt_inicio']} -> {reg['textos_pt_fim']} textos "
          f"(en_US {reg['textos_en_fim']}). Proximo: refazer o EET em pt_BR sobre ele.")
    return 0


def desfazer(base):
    h = hora()
    for nome in ("bgee-pt", "bgee-pt.tmp"):
        p = base / nome
        if p.exists():
            alvo = base / "_fotos" / f"{nome}-desfeito-{h}"
            alvo.parent.mkdir(exist_ok=True)
            p.rename(alvo)
            print(f"{p} -> {alvo}")
    (base / REGISTRO).unlink(missing_ok=True)
    print("desfeito (o bgee/ e o eet/ nunca mudaram).")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, default=Path.home() / "Jogos/EET")
    ap.add_argument("--foto", type=Path)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--aplicar", action="store_true")
    g.add_argument("--desfazer", action="store_true")
    a = ap.parse_args(argv)
    foto = a.foto or a.base / "_fotos/bgee-ANTES-BG1UB"
    reg = ler_registro(a.base)
    if a.desfazer:
        return desfazer(a.base)
    erros = conferir(a.base, foto, reg)
    if erros:
        print("NAO da para montar:\n  - " + "\n  - ".join(erros))
        return 2
    if not a.aplicar:
        lista = componentes(ler_log(a.base / "bgee"), "BG1UB/BG1UB.TP2")
        print(f"SIMULACAO (nada muda). Ja feito: {[k for k in ('copiado', 'pronto') if reg.get(k)] or 'nada'}")
        print(f"  foto: {foto}  (pt_BR: {textos_tlk(foto / 'lang/pt_BR/dialog.tlk')} textos)")
        print(f"  BG1UB: {len(lista)} componente(s) do bgee/WeiDU.log: {lista}")
        print(f"  livre: {shutil.disk_usage(a.base).free / 1e9:.1f} GB. Para fazer: --aplicar")
        return 0
    try:
        return aplicar(a.base, foto, reg)
    except SystemExit as e:
        print(f"PAROU: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
