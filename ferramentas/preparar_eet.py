#!/usr/bin/env python3
"""preparar_eet.py - baixa as ferramentas publicas do EET e confere o SHA-256; NAO instala nada.

Pacotes (versoes fixas, SHA-256 publicado pelo proprio GitHub de cada autor, conferido em 19/12/2026):
  WeiDU 251 (Linux), DLC Merger v2.1 (Linux), EET v15.0 (Linux), BG1UB v17.1, Classic Movies v2.4.1,
  Tweaks Anthology v18, IWDification v11, Hidden Gameplay Options v5.3, EE Fixpack Beta 2;
  e, com SHA-256 NOSSO (o GitHub nao publica): Classic BG UI v1.61, LeUI-BG1EE v4.9.1, Nostalgia Pack v1.1,
  SCS 35.21, Lighting Pack v3.2, Subrace v0.3.1, PPE 1.01.
Destino padrao: downloads/ NESTA pasta do projeto (SSD Kodak), fora de qualquer git.

Uso:
  python3 ferramentas/preparar_eet.py              simulacao: diz o que ja esta baixado e o que baixaria
  python3 ferramentas/preparar_eet.py --aplicar    baixa o que falta (ou o que esta corrompido) e confere
  python3 ferramentas/preparar_eet.py --conferir   so confere o que ja foi baixado (saida 0 = tudo certo)
  python3 ferramentas/preparar_eet.py --desfazer   apaga SO os arquivos desta lista (e a pasta, se ficar vazia)
  --pasta DIR                                      outro destino (os testes usam)
Idempotente: rodar de novo nao baixa o que ja confere.
"""
import argparse
import hashlib
import os
import shutil
import sys
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DESTINO = RAIZ / "downloads"
MANIFESTO = "VERSOES.txt"

PACOTES = [
    {"nome": "WeiDU-Linux-251.zip", "versao": "WeiDU v251.00 (01/03/2026)",
     "url": "https://github.com/WeiDUorg/weidu/releases/download/v251.00/WeiDU-Linux-251.zip",
     "sha256": "3e1a34ec5d6e934b1d4a34541a1312d0170b120c6efe903a732415acde3bd3c0", "tamanho": 2723764},
    {"nome": "lin-DlcMerger-v2.1.zip", "versao": "DLC Merger v2.1 (03/07/2026)",
     "url": "https://github.com/Argent77/A7-DlcMerger/releases/download/v2.1/lin-DlcMerger-v2.1.zip",
     "sha256": "4185b6711570e901ee45f1b79f7bf2e5374530d0d5f2ec1ec3649573768e894a", "tamanho": 1781952},
    {"nome": "lin-EET-v15.0.zip", "versao": "EET v15.0 (08/11/2026)",
     "url": "https://github.com/Gibberlings3/EET/releases/download/v15.0/lin-EET-v15.0.zip",
     "sha256": "70f61ac55a908c2e349e4cac5bcec4fe7af5b82e926b4a4ee6fd58335a68a8ab", "tamanho": 205225375},
    # 8a sessao (19/12/2026): mods dos pedidos 3 e da pergunta 11. Baixar NAO e instalar.
    {"nome": "bg1-unfinished-business-v17.1.zip", "versao": "BG1UB v17.1 (25/08/2025; o BG:EE dele tem a v16.4)",
     "url": "https://github.com/Pocket-Plane-Group/bg1ub/releases/download/v17.1/bg1-unfinished-business-v17.1.zip",
     "sha256": "89dcdf44963cbf84b7458b628ba22bc087d093fbac93527d84a1e253011d7ad6", "tamanho": 17115040},
    {"nome": "bgee-classic-movies-v2.4.1.zip", "versao": "BGEE Classic Movies v2.4.1 (03/09/2026; o dele e 2.3.1)",
     "url": "https://github.com/Sampsca/BGEE-Classic-Movies/releases/download/V2.4.1/bgee-classic-movies-v2.4.1.zip",
     "sha256": "04b3d0638f3996a8b11dbc3dc652f4224f6d032da5ba2d871871a211aca9638a", "tamanho": 587784225},
    # Os tres abaixo: o GitHub NAO publica o SHA-256; e o nosso, do 1o download (19/12/2026), tamanho igual ao do GitHub.
    {"nome": "Classic-BG-UI-v.1.61.zip", "versao": "Classic BG UI v1.61 (28/01/2023)", "sha_fonte": "nosso",
     "url": "https://github.com/dive-bomber/Classic-BG-UI/archive/refs/tags/v.1.61.zip",
     "sha256": "71c7da718b620ae7cc2d0bb0ccb31d991e793234a258c01013c5b2dc119c5fd5", "tamanho": 90590303},
    {"nome": "lefreuts-enhanced-ui-bg1ee-skin-4.9.1.zip", "versao": "LeUI-BG1EE v4.9.1 (18/01/2025)", "sha_fonte": "nosso",
     "url": "https://github.com/r-e-d/LeUI-BG1EE/releases/download/v4.9.1/lefreuts-enhanced-ui-bg1ee-skin-4.9.1.zip",
     "sha256": "dd429a7c195a80ace9092522ed9cb82899d20c2a1bc39a94de88ca4c64cc99a6", "tamanho": 24597404},
    {"nome": "AC-Nostalgia-Pack-1.1.zip", "versao": "Nostalgia Pack v1.1 (05/04/2024)", "sha_fonte": "nosso",
     "url": "https://github.com/Spellhold-Studios/Nostalgia-Pack/releases/download/v1.1/AC-Nostalgia-Pack-1.1.zip",
     "sha256": "d743934ca409b5f9c1145a519a3ade88b2aad48a438824ac26bdcba56226e01c", "tamanho": 98140502},
    # 9a sessao (20/12/2026): o EE Fixpack do refazer_eet.py (antes, um clone do git que o Hermes trouxe: 418 diferencas)
    {"nome": "lin-eefixpack-Beta_2.zip", "versao": "EE Fixpack Beta 2 (04/05/2026)",
     "url": "https://github.com/Gibberlings3/EE_Fixpack/releases/download/Beta_2/lin-eefixpack-Beta_2.zip",
     "sha256": "8edc6cf401ff9bcf6200a35ee84eb7b8af35de99cac44e6f50074864e791842a", "tamanho": 130676703},
    # 9a sessao (20/12/2026): a lista SIM de docs/MODS-DEPOIS-DO-EET.md, versoes Linux mais novas (o BG:EE dele tem as antigas).
    {"nome": "lin-cdtweaks-v18.zip", "versao": "Tweaks Anthology v18 (22/08/2025; o dele e v16)",
     "url": "https://github.com/Gibberlings3/Tweaks-Anthology/releases/download/v18/lin-cdtweaks-v18.zip",
     "sha256": "20281a31d58b871b995b51643551083ab129f65783173113e885980a284c3ed1", "tamanho": 20903651},
    {"nome": "lin-iwdification-v11.zip", "versao": "IWDification v11 (12/07/2025; o dele e v7)",
     "url": "https://github.com/Gibberlings3/iwdification/releases/download/v11/lin-iwdification-v11.zip",
     "sha256": "3b6f7111751ec849e97f73669abcc828b2da66057eb7a185b71fe7f0877c7c28", "tamanho": 42288986},
    {"nome": "lin-A7-HiddenGameplayOptions-v5.3.zip", "versao": "Hidden Gameplay Options v5.3 (31/10/2026; o dele e 4.7)",
     "url": "https://github.com/Argent77/A7-HiddenGameplayOptions/releases/download/v5.3/lin-A7-HiddenGameplayOptions-v5.3.zip",
     "sha256": "cc593918414fe3a0e19ae85046930f1435732378ee77a915bd492f658896437d", "tamanho": 3118772},
    {"nome": "lin-stratagems-35.21.zip", "versao": "Sword Coast Stratagems 35.21 (21/11/2024; a mesma dele)", "sha_fonte": "nosso",
     "url": "https://github.com/Gibberlings3/SwordCoastStratagems/releases/download/v35.21/lin-stratagems-35.21.zip",
     "sha256": "dd6b0dbe3b9f65cf70e5f57601ff667c791e968a62136254292e7521a6be99cb", "tamanho": 58517195},
    {"nome": "lin-LightingPack-v3.2.zip", "versao": "Lighting Pack v3.2 (07/12/2024; o dele e 3.0)", "sha_fonte": "nosso",
     "url": "https://github.com/Argent77/A7-LightingPackEE/releases/download/v3.2/lin-LightingPack-v3.2.zip",
     "sha256": "330b62e9b51ac493af0e4fcb67428c7188f77062a404c0105aaf0f31df7676d3", "tamanho": 2026707},
    # Sem release com arquivo: o zip da TAG (Subrace) e o do COMMIT fixo (PPE, sem tag de versao); SHA nosso.
    {"nome": "Subrace-mod-v0.3.1.zip", "versao": "Subrace v0.3.1 (14/04/2022; a mesma dele)", "sha_fonte": "nosso",
     "url": "https://github.com/tipun81/Subrace-mod/archive/refs/tags/v0.3.1.zip",
     "sha256": "dbb11418bd0a3641b3e3fd0a8e588548b8fbe079944e745ba4ce52114a406fcb", "tamanho": 1517289},
    {"nome": "PPE-1.01-54c94e7.zip", "versao": "PPE 1.01 (commit 54c94e7 de 19/09/2026; a mesma versao dele)", "sha_fonte": "nosso",
     "url": "https://github.com/smeagolheart/Portraits-Portraits-Everywhere/archive/54c94e7abdf6879bac409e861aa9e3d6297ee420.zip",
     "sha256": "1ff8c64453e0d956b41f93ddd5a1caae335026572889993f7af3e130e33389df", "tamanho": 332680130},
    # 22/12/2026: pontas soltas e mapas (pedido do Rafael). So baixados; a revisao vem antes de instalar.
    {"nome": "endless-bg1-mod-20.2.zip", "versao": "Endless BG1 v20.2 (27/01/2026; o dele e 20)",
     "url": "https://github.com/Gibberlings3/EndlessBG1/releases/download/v20.2/endless-bg1-mod-20.2.zip",
     "sha256": "bd8461febc18c3224766dc1b7da2c3c57d7970b09d824b6b1eb2ec3530967f3e", "tamanho": 5102493},
    {"nome": "arestorationp-v10.1.zip", "versao": "Almateria's Restoration v10.1 (03/12/2024)", "sha_fonte": "nosso",
     "url": "https://github.com/Spellhold-Studios/Almateria-Restoration-Project/releases/download/v10.1/arestorationp-v10.1.zip",
     "sha256": "78aa81458a8f8aa42ab50720a55bed3f5075b3b9b3f77471f7f1a4632b505477", "tamanho": 4921804},
    {"nome": "lin-dw_lanthorn-Beta_4.zip", "versao": "Restored Rhynn Lanthorn Beta 4 (13/03/2026)",
     "url": "https://github.com/Gibberlings3/Restored-Rhynn-Lanthorn/releases/download/v-beta-4/lin-dw_lanthorn-Beta_4.zip",
     "sha256": "879a5854751cba0087297daf9c1b1ff799e61cc50bbcf86b4f3edb476c24b181", "tamanho": 118493},
    {"nome": "UnfinishedBusiness-v29-1aa5a83.zip", "versao": "Unfinished Business v29 (commit 1aa5a83 de 18/11/2026, sem release)", "sha_fonte": "nosso",
     "url": "https://github.com/Pocket-Plane-Group/UnfinishedBusiness/archive/1aa5a834e942fea9b7740671f31f535466368cda.zip",
     "sha256": "f75f531034be9f00d3fc0740ecbc4deb2761326b0f35033d316060ba5ce558cc", "tamanho": 5701223},
    {"nome": "baldurs-gate-graphical-overhaul-v3.6.zip", "versao": "Graphical Overhaul v3.6 (21/03/2026)",
     "url": "https://github.com/Spellhold-Studios/Baldurs-Gate-Graphical-Overhaul/releases/download/v3.6/baldurs-gate-graphical-overhaul-v3.6.zip",
     "sha256": "59e01a3dcf48b141fe2e24dc5df1906c5031cedf22662b697d13756609d3d635", "tamanho": 1459899654},
]


def sha256(caminho):
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def situacao(pasta, p):
    """'ok', 'falta' ou 'errado' (existe com SHA-256 diferente)."""
    arq = pasta / p["nome"]
    if not arq.is_file():
        return "falta"
    return "ok" if sha256(arq) == p["sha256"] else "errado"


def baixar(p, pasta):
    """Baixa para .part, confere o SHA-256 e so entao renomeia. Devolve True se conferiu."""
    final = pasta / p["nome"]
    parcial = pasta / (p["nome"] + ".part")
    req = urllib.request.Request(p["url"], headers={"User-Agent": "preparar-eet"})
    with urllib.request.urlopen(req, timeout=60) as r, open(parcial, "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    if sha256(parcial) != p["sha256"]:
        parcial.unlink()
        return False
    os.replace(parcial, final)
    return True


def escrever_manifesto(pasta, pacotes):
    linhas = ["# Baixados por ferramentas/preparar_eet.py; SHA-256 conferido (o do GitHub, ou o nosso onde ele nao publica).\n"]
    for p in pacotes:
        if situacao(pasta, p) == "ok":
            fonte = "SHA nosso (GitHub nao publica)" if p.get("sha_fonte") == "nosso" else "SHA do GitHub"
            linhas.append(f"{p['sha256']}  {p['nome']}  # {p['versao']} [{fonte}] {p['url']}\n")
    (pasta / MANIFESTO).write_text("".join(linhas), encoding="utf-8")


def main(argv=None, pacotes=None):
    pacotes = PACOTES if pacotes is None else pacotes
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--aplicar", action="store_true")
    modo.add_argument("--conferir", action="store_true")
    modo.add_argument("--desfazer", action="store_true")
    ap.add_argument("--pasta", type=Path, default=DESTINO)
    a = ap.parse_args(argv)
    pasta = a.pasta

    if a.desfazer:
        apagados = 0
        for nome in [p["nome"] for p in pacotes] + [p["nome"] + ".part" for p in pacotes] + [MANIFESTO]:
            arq = pasta / nome
            if arq.is_file():
                arq.unlink()
                apagados += 1
                print(f"apagado: {arq}")
        if pasta.is_dir() and not any(pasta.iterdir()):
            pasta.rmdir()
            print(f"pasta vazia removida: {pasta}")
        print(f"desfeito: {apagados} arquivo(s)")
        return 0

    estado = {p["nome"]: (situacao(pasta, p) if pasta.is_dir() else "falta") for p in pacotes}
    for p in pacotes:
        print(f"{estado[p['nome']]:6} {p['nome']:42} {p['versao']}")
    faltam = [p for p in pacotes if estado[p["nome"]] != "ok"]

    if a.conferir:
        print("tudo conferido" if not faltam else f"{len(faltam)} pacote(s) faltando ou corrompido(s)")
        return 0 if not faltam else 1
    if not faltam:
        print("nada a baixar: tudo presente e conferido")
        if a.aplicar:
            escrever_manifesto(pasta, pacotes)
        return 0
    total = sum(p["tamanho"] for p in faltam)
    if not a.aplicar:
        print(f"SIMULACAO: baixaria {len(faltam)} pacote(s), {total / 1e6:.1f} MB, para {pasta}. Rode com --aplicar.")
        return 0

    pasta.mkdir(parents=True, exist_ok=True)
    livre = shutil.disk_usage(pasta).free
    if livre < total * 1.2:
        print(f"ERRO: espaco livre {livre / 1e6:.0f} MB < {total * 1.2 / 1e6:.0f} MB necessarios em {pasta}")
        return 2
    erros = 0
    for p in faltam:
        print(f"baixando {p['nome']} ...", flush=True)
        try:
            ok = baixar(p, pasta)
        except OSError as e:
            ok = False
            print(f"  falha de rede/disco: {e}")
        print("  conferido" if ok else "  ERRO: SHA-256 diferente ou falha; nada foi guardado")
        erros += not ok
    escrever_manifesto(pasta, pacotes)
    return 0 if not erros else 1


if __name__ == "__main__":
    sys.exit(main())
