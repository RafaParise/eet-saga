#!/usr/bin/env python3
"""refazer_eet.py - reinstala o EET core para ele importar o BG:EE COM o BG1UB (e o que mais entrar no BG:EE antes do EET).

Por que existe (20/12/2026, Claude, 8a sessao): o EET importa o BG:EE NA HORA da instalacao. O Hermes instalou o EET em
19/12 17h59 e o BG1UB no BG:EE so as 22h05: o jogo unificado ficou sem o BG1UB. Pergunta 11 do PLANO-SAGA, opcao (a).

Passos do --aplicar (cada um pula se ja foi feito; o registro fica em BASE/.refazer-eet.json):
  1. foto do bgee/ por reflink em BASE/_fotos/bgee-ANTES-REFAZER-HORA (custa quase zero no btrfs);
  2. move (nao apaga) as SOBRAS que o Hermes deixou no bgee/ (pastas de mod nao instaladas, .exe do Windows, copia do EET)
     para BASE/_fotos/sobras-bgee-HORA;
  3. move o eet/ atual para BASE/_fotos/eet-v1-sem-bg1ub-HORA (mesmo disco: instantaneo);
  4. copia o BG2:EE ORIGINAL (padrao: o da pasta do projeto) para eet/ (via eet.tmp, trocado so no fim);
  5. poe no eet/: bgee_dir.txt, weidu.conf (en_US), weidu 251, eefixpack, EET, EET_end, EET_gui (o EET do zip conferido,
     com CRLF->LF so no texto, em BASE/_instaladores/eet-v15-lf; o EE Fixpack Beta 2 do mesmo jeito);
  6. EE Fixpack #0 e #2 no eet/;  7. EET core (#0) no eet/ (sem o atalho #100); codigo 3 (avisos) vale, mas
     script .BCS "Ignoring" no log REPROVA (era o sintoma do CRLF);
  8. conserto da musica (consertar_musica_eet.py --aplicar);  9. testar_jogo.py.
--desfazer: devolve o eet/ v1 e o bgee/ da foto (o eet/ novo e o bgee/ de agora vao para _fotos/*-desfeito-HORA) e as sobras.

Uso:
  python3 ferramentas/refazer_eet.py              simulacao: confere tudo e mostra o plano (nada muda)
  python3 ferramentas/refazer_eet.py --aplicar    faz (o EET core leva ~40 min de maquina)
  python3 ferramentas/refazer_eet.py --desfazer
  python3 ferramentas/refazer_eet.py --recomecar  guarda o eet/ de agora em _fotos e volta ao passo 4 (depois, --aplicar)
  --base DIR (padrao ~/Jogos/EET)   --bg2 DIR (BG2:EE original; padrao o da pasta do projeto)   --minimo-gb N (espaco livre, padrao 9)
Saida 0 = ok; 2 = pre-requisito faltando ou passo falhou (o que ja foi feito fica no registro, e rodar de novo continua).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from telemetria_weidu import TelemetriaWeidu

AQUI = Path(__file__).resolve().parent
BG2_SSD = Path(__file__).resolve().parent.parent / "Baldur's Gate II Enhanced Edition"
REGISTRO = ".refazer-eet.json"
# O que o Hermes deixou no bgee/ entre 19/12 21h16 e 20/12 01h23 sem instalar (conferido pelo WeiDU.log em 20/12).
SOBRAS = ["cdtweaks", "iwdification", "iwdification_setup", "bg1classicmovies", "BGEEClassicMovies.tp2",
          "setup-iwdification.tp2", "setup-bg1classicmovies.exe", "setup-bgeeclassicmovies.exe", "setup-cdtweaks.exe",
          "setup-iwdification.exe", "setup-bg1ub.exe", "EET", "EET.tp2", "EET_end.tp2", "EET_gui.tp2"]
# O EET v15 tem 9 idiomas (0 English ... 8 Italian). pt_BR fica na posicao 9, acrescentado por eet_ptbr.py.
# Confere com: weidu --list-languages  (na copia do EET, depois de acrescentar).
IDIOMA_PTBR_NUMERO = 9
# O EET vem do zip CONFERIDO por SHA-256 (preparar_eet.py). O zip traz os .tph/.tp2/.tra com CRLF, e no Linux isso QUEBRA
# o EET: o lib/macros.tph compara o cabecalho dos scripts com "SC<CRLF>CR<CRLF>CO", os .BCS usam so LF, e os 1.993 scripts
# saem "Ignoring" (sem conversao; 3a rodada de 20/12/2026, 9a sessao). Por isso o zip e extraido em _instaladores/eet-v15-lf
# com CRLF->LF SO nos arquivos de texto (TEXTO); binarios ficam identicos ao zip. NAO usar _instaladores/eet: o Hermes
# converteu TUDO, inclusive 307 binarios (videos, texturas, sons: corrompidos), e pos um caminho fixo no bgee_dir.tph.
ZIP_EET = AQUI.parent / "downloads" / "lin-EET-v15.0.zip"
EET_LF = "eet-v15-lf"
# O EE Fixpack idem: zip conferido (o _instaladores/fixpack do Hermes era um clone do git de outra revisao), texto CRLF->LF.
ZIP_FIXPACK = AQUI.parent / "downloads" / "lin-eefixpack-Beta_2.zip"
FIXPACK_LF = "eefixpack-beta2-lf"
TEXTO = {".tp2", ".tph", ".tpa", ".tpp", ".tra", ".baf", ".d", ".2da", ".tbl", ".ids", ".lua", ".menu", ".ini", ".sh", ".txt"}
MODS_COPIAR = {"eefixpack": f"{FIXPACK_LF}/eefixpack", "EET": f"{EET_LF}/EET", "EET_end": f"{EET_LF}/EET_end",
               "EET_gui": f"{EET_LF}/EET_gui"}


def hora():
    return time.strftime("%Y%m%d-%H%M%S")


def ler_log(pasta):
    f = pasta / "WeiDU.log"
    return f.read_text(errors="replace").upper() if f.is_file() else ""


def ler_registro(base):
    f = base / REGISTRO
    return json.loads(f.read_text()) if f.is_file() else {}


def gravar_registro(base, reg):
    (base / REGISTRO).write_text(json.dumps(reg, indent=2, ensure_ascii=False))


def conferir(base, bg2, minimo_gb, reg, idioma="en_US", bgee=None):
    """Lista de problemas que impedem o --aplicar (vazia = pode)."""
    erros = []
    bgee = bgee or base / "bgee"
    inst = base / "_instaladores"
    if "BG1UB/BG1UB.TP2" not in ler_log(bgee):
        erros.append(f"{bgee}/WeiDU.log sem o BG1UB: nao ha motivo para refazer o EET")
    if "EET/EET.TP2" in ler_log(bgee):
        erros.append(f"{bgee}/WeiDU.log tem o EET: o bgee/ foi trocado pelo eet/? Parar e olhar.")
    if not (bg2 / "chitin.key").is_file() or not (bg2 / "BaldursGateII").is_file():
        erros.append(f"BG2:EE original nao achado em {bg2}")
    elif "EET/EET.TP2" in ler_log(bg2):
        erros.append(f"{bg2} ja tem o EET: nao e o BG2:EE original")
    if not (inst / "weidu/WeiDU-Linux/weidu").is_file():
        erros.append(f"falta o weidu em {inst}/weidu/WeiDU-Linux/")
    for origem in MODS_COPIAR.values():
        zipfile = ZIP_EET if origem.startswith(EET_LF) else ZIP_FIXPACK
        if not (inst / origem).is_dir() and not zipfile.is_file():
            erros.append(f"falta {inst / origem} (e o {zipfile.name} para extrair)")
    if not reg.get("eet_v1") and not (base / "eet").is_dir():
        erros.append(f"nao ha {base}/eet nem registro de troca: nada a refazer")
    livre = shutil.disk_usage(base).free / 1e9
    if not reg.get("copiado") and livre < minimo_gb:
        erros.append(f"so {livre:.1f} GB livres em {base} (minimo {minimo_gb} GB)")
    if idioma == "pt_BR" and not (inst / "eet-pt_BR").is_dir():
        erros.append(f"falta {inst / 'eet-pt_BR'}: rode 'python3 ferramentas/eet_ptbr.py montar --aplicar' antes")
    return erros


def normalizar_texto(raiz, extensoes=TEXTO):
    """CRLF->LF nos arquivos de texto (extensoes) sob raiz; devolve a lista dos que mudaram. Binarios nao sao tocados."""
    mudados = []
    for f in sorted(raiz.rglob("*")):
        if f.is_file() and f.suffix.lower() in extensoes:
            dados = f.read_bytes()
            if b"\r\n" in dados:
                f.chmod(f.stat().st_mode | 0o200)  # zip com arquivo somente leitura (SCS 35.21): o dono pode regravar
                f.write_bytes(dados.replace(b"\r\n", b"\n"))
                mudados.append(str(f.relative_to(raiz)))
    return mudados


def extrair_lf(inst, zipfile, nome):
    """Extrai o zip conferido em inst/nome (via .tmp) e normaliza o texto; registro em .normalizado.json."""
    destino, tmp = inst / nome, inst / f"{nome}.tmp"
    if destino.is_dir():
        return destino
    if tmp.exists():
        shutil.rmtree(tmp)
    subprocess.run(["unzip", "-q", str(zipfile), "-d", str(tmp)], check=True)
    mudados = normalizar_texto(tmp)
    (tmp / ".normalizado.json").write_text(json.dumps({"zip": zipfile.name, "crlf_para_lf": mudados}, indent=1))
    tmp.rename(destino)
    print(f"   {zipfile.name} extraido em {destino}; {len(mudados)} arquivo(s) de texto CRLF->LF")
    return destino


# Os 24 .BCS que o EET SEMPRE ignora: scripts vazios do jogo ("SC\nSC\n", 6 bytes, sem cabecalho CR/CO), nada a converter.
# Conferido em 20/12/2026 (10a sessao): a mesma lista no log v1 (weidu-eet18.log) e na 5a rodada; ERIM/OHMAGE1/BDCAMPBE
# extraidos do SCRIPTS.BIF com 6 bytes. A rodada quebrada (CRLF) ignorou 1.988.
BCS_VAZIOS = frozenset("""ERIM OHCLERI1 OHMAGE1 OHTHIEF1 BD123LN1 BD123LN2 BD7110 BDCAMPBE BDGFGUA BDHEPH2 BDSCHAE2 BDTRADEB
    DORND_ EDWIND_ IMOEND_ MINSCD_ NEERAD_ RASAADD_ VICOND_ BG0146 BG2100 BG3301 BG3351 BG4300""".split())


def scripts_ignorados(log):
    """Quantos .BCS o EET deixou sem conversao, fora os vazios conhecidos (deve ser 0)."""
    if not Path(log).is_file():
        return 0
    nomes = re.findall(r"Ignoring weidu_external/temp/EET/patch/bcs/([^./\s]+)\.BCS", Path(log).read_text(errors="replace"),
                       re.IGNORECASE)
    return sum(1 for n in nomes if n.upper() not in BCS_VAZIOS)


def rodar(cmd, cwd, log):
    """Roda e grava a saida em log; devolve o codigo. stdin fechado: pergunta inesperada falha em vez de travar.
    Telemetria: registra inicio/fim e pico de memoria do processo."""
    import os as _os
    print(f"  $ {' '.join(map(str, cmd))}   (em {cwd}; saida em {log})", flush=True)
    with open(log, "w") as f:
        return subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT,
                              env={**_os.environ, "MEMORY_LOG": str(Path(log).parent / "telemetria-weidu.jsonl")}).returncode


def aplicar(base, bg2, reg, idioma="en_US", bgee=None, executar=rodar):
    bgee = bgee or base / "bgee"
    eet, fotos, inst = base / "eet", base / "_fotos", base / "_instaladores"
    fotos.mkdir(exist_ok=True)
    h = reg.setdefault("hora", hora())
    if idioma != "en_US":
        reg["idioma"] = idioma
    if not reg.get("foto_bgee"):
        alvo = fotos / f"bgee-ANTES-REFAZER-{h}"
        print(f"1. foto do bgee/ em {alvo}")
        subprocess.run(["cp", "-a", "--reflink=always", str(bgee), str(alvo)], check=True)
        reg["foto_bgee"] = str(alvo)
        gravar_registro(base, reg)
    if "sobras" not in reg:
        destino = fotos / f"sobras-bgee-{h}"
        movidas = []
        for nome in SOBRAS:
            p = bgee / nome
            if p.exists() or p.is_symlink():
                destino.mkdir(exist_ok=True)
                shutil.move(str(p), str(destino / nome))
                movidas.append(nome)
        print(f"2. {len(movidas)} sobra(s) do bgee/ movidas para {destino}")
        reg["sobras"] = {"pasta": str(destino), "itens": movidas}
        gravar_registro(base, reg)
    if not reg.get("eet_v1"):
        alvo = fotos / f"eet-v1-sem-bg1ub-{h}"
        print(f"3. eet/ atual guardado em {alvo}")
        eet.rename(alvo)
        reg["eet_v1"] = str(alvo)
        gravar_registro(base, reg)
    if not reg.get("copiado"):
        tmp = base / "eet.tmp"
        if tmp.exists():
            shutil.rmtree(tmp)
        print(f"4. copiando o BG2:EE original de {bg2} (3,6 GB)")
        subprocess.run(["cp", "-a", str(bg2), str(tmp)], check=True)
        if "EET/EET.TP2" in ler_log(tmp):
            raise SystemExit(f"a copia de {bg2} tem o EET: nao e o original")
        tmp.rename(eet)
        reg["copiado"] = True
        gravar_registro(base, reg)
    if not reg.get("preparado"):
        print("5. bgee_dir.txt, weidu.conf, weidu e as pastas dos mods no eet/")
        extrair_lf(inst, ZIP_EET, EET_LF)
        extrair_lf(inst, ZIP_FIXPACK, FIXPACK_LF)
        # o EET le o caminho do BG:EE em weidu_external/data/EET/bgee_dir.txt (DATA_FOLDER, EET.tp2 linha 9); sem ele
        # pergunta pelo teclado e roda o homepath.sh, que quebra com CRLF no Linux
        dados = eet / "weidu_external/data/EET"
        dados.mkdir(parents=True, exist_ok=True)
        (dados / "bgee_dir.txt").write_text(str(bgee))
        (eet / "bgee_dir.txt").write_text(str(bgee))
        (eet / "weidu.conf").write_text(f"lang_dir = {idioma}\n")
        shutil.copy2(inst / "weidu/WeiDU-Linux/weidu", eet / "weidu")
        for nome, origem in MODS_COPIAR.items():
            if not (eet / nome).exists():
                subprocess.run(["cp", "-a", str(inst / origem), str(eet / nome)], check=True)
        reg["preparado"] = True
        gravar_registro(base, reg)
    # --language 0 = English, 9 = pt_BR (acrescentado por eet_ptbr.py; confere com weidu --list-languages)
    numero_idioma = IDIOMA_PTBR_NUMERO if idioma == "pt_BR" else 0
    comum = ["./weidu", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--language", str(numero_idioma)]
    if idioma == "pt_BR":
        # O GTU (componente #2) nao existe em pt_BR: o tp2 recusa. So o #0 (Core Fixes) vai.
        if "SETUP-EEFIXPACK.TP2~ #0 #0" not in ler_log(eet):
            print("6. EE Fixpack #0 no eet/ (pt_BR: o #2 nao existe)")
            cod = executar(comum + ["--force-install", "0", "eefixpack/setup-eefixpack.tp2"], eet,
                           base / f"weidu-refazer-fixpack-{h}.log")
            if cod != 0 or "SETUP-EEFIXPACK.TP2~ #0 #0" not in ler_log(eet):
                raise SystemExit(f"EE Fixpack falhou (codigo {cod}); veja o log. Rodar de novo continua daqui.")
    else:
        if "SETUP-EEFIXPACK.TP2~ #0 #2" not in ler_log(eet):
            print("6. EE Fixpack #0 e #2 no eet/")
            cod = executar(comum + ["--force-install", "0", "--force-install", "2", "eefixpack/setup-eefixpack.tp2"], eet,
                           base / f"weidu-refazer-fixpack-{h}.log")
            if cod != 0 or "SETUP-EEFIXPACK.TP2~ #0 #2" not in ler_log(eet):
                raise SystemExit(f"EE Fixpack falhou (codigo {cod}); veja o log. Rodar de novo continua daqui.")
    if "EET/EET.TP2~ #0 #0" not in ler_log(eet):
        print("7. EET core no eet/ (~40 min)")
        log = base / f"weidu-refazer-eet-{h}.log"
        cod = executar(comum + ["--force-install", "0", "EET/EET.tp2"], eet, log)
        # 3 = INSTALLED WITH WARNINGS (o WeiDU instalou); vale so se nenhum script ficou sem conversao
        if cod not in (0, 3) or "EET/EET.TP2~ #0 #0" not in ler_log(eet):
            raise SystemExit(f"EET core falhou (codigo {cod}); veja o log. Rodar de novo continua daqui.")
        ignorados = scripts_ignorados(log)
        if ignorados:
            raise SystemExit(f"EET core instalou, mas {ignorados} script(s) .BCS ficaram SEM conversao (CRLF no mod?); "
                             "o jogo fica quebrado. Use --recomecar e rode de novo.")
        if cod == 3:
            print("   EET core instalado COM AVISOS (codigo 3); nenhum script sem conversao")
    print("8. conserto da musica")
    if executar([sys.executable, str(AQUI / "consertar_musica_eet.py"), "--eet", str(eet), "--aplicar"], AQUI,
                base / f"refazer-musica-{h}.log") != 0:
        raise SystemExit("conserto da musica falhou; veja o log")
    print("9. teste do jogo")
    cod = executar([sys.executable, str(AQUI / "testar_jogo.py"), str(eet)], AQUI, base / f"refazer-teste-{h}.log")
    reg["teste"] = cod
    gravar_registro(base, reg)
    print(f"Pronto. Teste do jogo: saida {cod} (0 = abriu). Registro em {base / REGISTRO}")
    return 0 if cod == 0 else 2


def recomecar(base, reg):
    """Guarda o eet/ de agora em _fotos/eet-recomecado-HORA e volta o registro para antes da copia do BG2:EE."""
    eet = base / "eet"
    if not reg.get("eet_v1"):
        print("sem registro de refazer: nada a recomecar")
        return 2
    if eet.exists():
        alvo = base / "_fotos" / f"eet-recomecado-{hora()}"
        eet.rename(alvo)
        print(f"eet/ de agora guardado em {alvo} (apague quando o novo estiver provado)")
    for k in ("copiado", "preparado", "teste"):
        reg.pop(k, None)
    gravar_registro(base, reg)
    print("registro voltou para antes da copia; rode --aplicar")
    return 0


def desfazer(base, reg):
    bgee, eet, fotos = base / "bgee", base / "eet", base / "_fotos"
    h = hora()
    if reg.get("eet_v1") and Path(reg["eet_v1"]).is_dir():
        if eet.exists():
            eet.rename(fotos / f"eet-v2-desfeito-{h}")
        Path(reg["eet_v1"]).rename(eet)
        print(f"eet/ v1 devolvido; o novo ficou em _fotos/eet-v2-desfeito-{h}")
    if reg.get("foto_bgee") and Path(reg["foto_bgee"]).is_dir():
        bgee.rename(fotos / f"bgee-desfeito-{h}")
        subprocess.run(["cp", "-a", "--reflink=always", reg["foto_bgee"], str(bgee)], check=True)
        print(f"bgee/ devolvido da foto; o de antes ficou em _fotos/bgee-desfeito-{h}")
    sobras = reg.get("sobras") or {}
    for nome in sobras.get("itens", []):
        p = Path(sobras["pasta"]) / nome
        if p.exists() or p.is_symlink():
            shutil.move(str(p), str(bgee / nome))
    tmp = base / "eet.tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    (base / REGISTRO).unlink(missing_ok=True)
    print("desfeito.")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", type=Path, default=Path.home() / "Jogos/EET")
    ap.add_argument("--bg2", type=Path, default=BG2_SSD)
    ap.add_argument("--minimo-gb", type=float, default=9.0)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--aplicar", action="store_true")
    g.add_argument("--desfazer", action="store_true")
    g.add_argument("--recomecar", action="store_true", help="guarda o eet/ de agora e refaz da copia do BG2:EE")
    g.add_argument("--status", action="store_true", help="so mostra o registro e sai")
    ap.add_argument("--idioma", default="en_US", choices=["en_US", "pt_BR"], help="idioma do jogo resultante (pt_BR exige _instaladores/eet-pt_BR)")
    ap.add_argument("--bgee", type=Path, default=None, help="pasta BG:EE/ a usar (padrao: base/bgee)")
    a = ap.parse_args(argv)
    reg = ler_registro(a.base)
    if a.status:
        print(json.dumps(reg, indent=2, ensure_ascii=False))
        print(f"bgee/ existe: {(a.base / 'bgee').is_dir()}  eet/ existe: {(a.base / 'eet').is_dir()}")
        print(f"sobras no bgee/ a mover: {[n for n in SOBRAS if (a.base / 'bgee' / n).exists()]}")
        print(f"idioma: {reg.get('idioma', 'nenhum')}  bgee_dir: {reg.get('bgee_dir', 'nenhum')}")
        return 0
    if a.desfazer:
        return desfazer(a.base, reg)
    if a.recomecar:
        return recomecar(a.base, reg)
    erros = conferir(a.base, a.bg2, a.minimo_gb, reg, idioma=a.idioma, bgee=a.bgee)
    if erros:
        print("NAO da para refazer:\n  - " + "\n  - ".join(erros))
        return 2
    if not a.aplicar:
        feito = [k for k in ("foto_bgee", "sobras", "eet_v1", "copiado", "preparado") if k in reg]
        presentes = [n for n in SOBRAS if (a.base / "bgee" / n).exists()]
        print(f"SIMULACAO (nada muda). Ja feito: {feito or 'nada'}.")
        print(f"  idioma: {a.idioma}  bgee: {a.bgee or a.base / 'bgee'}")
        print(f"  sobras no bgee/ a mover: {len(presentes)} {presentes}")
        print(f"  BG2:EE original: {a.bg2}")
        print(f"  livre: {shutil.disk_usage(a.base).free / 1e9:.1f} GB. Para fazer: --aplicar")
        return 0
    try:
        return aplicar(a.base, a.bg2, reg, idioma=a.idioma, bgee=a.bgee)
    except SystemExit as e:
        print(f"PAROU: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
