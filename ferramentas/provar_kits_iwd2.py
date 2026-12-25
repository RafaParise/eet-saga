#!/usr/bin/env python3
"""provar_kits_iwd2.py - instala kits_iwd2.tph e dominios_iwd2.tph com o WeiDU de verdade numa miniatura temporária e confere (24/12/2026)

O jogo dado só é lido: a miniatura tem atalhos para chitin.key e data e cópias das tabelas, magias, itens e textos.
Confere: (1) o conferidor kits_iwd2.py em 0 para poder, perda, alinhamento e poder sem conversão; (2) só mudou o que devia;
(3) nenhum poder que o kit já tinha sumiu, fora o SPCL235; (4) ícones e sons existem; (5) textos e as magias de domínio (nível, tipo de sacerdote, proteções que citam a original); (6) instalar de novo dá o mesmo; (7) desinstalar devolve tudo.
  provar_kits_iwd2.py JOGO [--guardar PASTA]
Saída: 0 provado; 1 erro; 2 não deu para montar.
"""
import argparse
import json
import re
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.dont_write_bytecode = True
import habilidades_originais as h  # noqa: E402
import kits_iwd2 as k  # noqa: E402

EXT = {".2da", ".spl", ".itm", ".cre", ".ids", ".eff"}
TABELAS = {"alignmnt.2da", "weapprof.2da", "dualclas.2da", "statdesc.2da", "ilmendu.spl"}
NOSSO = re.compile(r"uvk(2\d{3}|eltal|exlat|pemas)\.(spl|itm)$|spin2(6[3-9]|7[01])b\.bam$|uvw\d{3}\.spl$|uvg[1-9][1-9]\.(spl|2da)$")


def icones(pasta):
    """os nove ícones, do IWD2 dele; a arte fica no PC"""
    sys.path.insert(0, str(h.EET / "ferramentas"))
    import magias_iwd2 as mi  # noqa: PLC0415
    from origem_override import TIPOS  # noqa: PLC0415
    j = mi.JogoIwd2(h.EET / "Icewind Dale 2")
    pasta.mkdir(parents=True, exist_ok=True)
    for n in range(263, 272):
        b = j.conteudo(f"spin{n}b", TIPOS["bam"])
        if not b or b[:3] != b"BAM":
            raise OSError(f"spin{n}b.bam não está no IWD2")
        (pasta / f"spin{n}b.bam").write_bytes(b)


def montar(jogo, m):
    (m / "override").mkdir(parents=True)
    (m / "kits").mkdir()
    (m / "chitin.key").symlink_to((jogo / "chitin.key").resolve())
    for p in (jogo / "data").rglob("*"):  # um atalho por arquivo: o Leitor não entra em pasta que é atalho e daria tudo do .bif como vazio, calado
        if p.is_file():
            (m / p.relative_to(jogo)).parent.mkdir(parents=True, exist_ok=True)
            (m / p.relative_to(jogo)).symlink_to(p.resolve())
    for x in ("dialog.tlk", "engine.lua", "weidu.conf"):
        if (jogo / x).is_file():
            shutil.copyfile(jogo / x, m / x)
    for lingua in ("pt_BR", "en_US"):
        (m / "lang" / lingua).mkdir(parents=True)
        for p in (jogo / "lang" / lingua).glob("dialog*.tlk"):
            shutil.copyfile(p, m / "lang" / lingua / p.name)
    for p in (jogo / "override").iterdir():
        if p.suffix.lower() in EXT and p.name.lower() != "add_spell.ids":  # rascunho do WeiDU: qualquer componente o apaga, até um vazio (provado)
            shutil.copyfile(p, m / "override" / p.name)
    shutil.copyfile(h.EET / "mods/univo_eet/lib/kits_iwd2.tpa", m / "kits/kits_iwd2.tph")
    shutil.copyfile(h.EET / "mods/univo_eet/lib/dominios_iwd2.tpa", m / "kits/dominios_iwd2.tph")
    if k.main([str(jogo), "--dominios", str(m / "kits/dominios_dados.tph")]):
        raise OSError("não gerou os pares dos domínios")
    icones(m / "kits/icones")
    (m / "WeiDU.log").touch()
    (m / "kits/kits.tp2").write_text("BACKUP ~kits/backup~\nAUTHOR ~univo~\nBEGIN ~kits do IWD2~\nOUTER_SPRINT uvk_icones ~kits/icones~\nINCLUDE ~kits/kits_iwd2.tph~\nOUTER_SPRINT uvg_dados ~kits/dominios_dados.tph~\nINCLUDE ~kits/dominios_iwd2.tph~\n", encoding="utf-8")


def weidu(jogo, m, modo):
    r = subprocess.run([str(jogo / "weidu"), "kits/kits.tp2", "--game", ".", "--noautoupdate", "--no-exit-pause", "--skip-at-view", "--use-lang", "pt_BR", "--language", "0", modo, "0"],
                       cwd=m, capture_output=True, text=True, errors="replace", timeout=300, stdin=subprocess.DEVNULL)
    if "SUCCESSFULLY " + ("REMOVED" if "un" in modo else "INSTALLED") not in r.stdout or "WARNING" in r.stdout:  # sai 0 até em FATAL ERROR
        return [f"{modo}: " + "\n".join(x for x in r.stdout.splitlines() if re.search("ERROR|WARN|line|PARSE|Fail", x))[:1500] + r.stdout[-700:]]
    return []


def foto(m):
    return {p.name.lower(): p.read_bytes() for p in (m / "override").iterdir()}


def difere(a, b):
    return sorted(n for n in a.keys() | b.keys() if a.get(n) != b.get(n))[:12]


def citacoes(n, a, d, copias):
    """[erro] do arquivo n (antes a, depois d): só pode ter ganho a mesma proteção para a cópia, e toda proteção tem de ter a sua"""
    nome, ext = n.rsplit(".", 1)
    x, y = k.efeitos(a, ext), k.efeitos(d, ext)
    if sorted(x) != sorted(e for e in y if e[1] not in copias.values()):
        return [f"{n}: mudou mais que a proteção"]
    deve = k.deve_citar(nome, ext, a, copias)
    quer = sorted((o, copias[r], b) for o, r, b in x if (o, r) in deve)
    tem = sorted(e for e in y if e[1] in copias.values())
    return [] if quer == tem else [f"{n}: esperava {[q[:2] for q in quer][:4]}, tem {[t[:2] for t in tem][:4]}"]


def dominios(m, jogo, depois, t1, final):
    """[erro] das cópias e dos menus"""
    erros, dados = [], (m / "kits/dominios_dados.tph").read_text()
    copias = dict(re.findall(r"~(spwi\d{3})~ => ~(uvw\d{3})~", dados))
    for de, para in copias.items():
        a, b = final.ler(de, "spl"), depois[para + ".spl"]
        ea, eb = k.efeitos(a, "spl"), k.efeitos(b, "spl")
        if b[0x1C] != 2 or b[0x1E:0x22] != bytes(4) or b[8:0x1C] != a[8:0x1C] or b[0x22:0x64] != a[0x22:0x64]:
            erros.append(f"{para}: cabeçalho diferente da {de}")
        if [e for e in eb if e[0] in k.CITA - {321} and e[1] == de]:
            erros.append(f"{para}: a exceção ainda fala da {de}")
        if len(h.magia(a)["niveis"]) != len(h.magia(b)["niveis"]) or not h.mesmos_numeros(final, de, final, para):
            erros.append(f"{para}: não faz o mesmo que a {de}")
        if len(eb) != len([e for e in ea if e[1] not in copias.values() or e[0] not in k.CITA]) + len([e for e in eb if e[1] in copias.values() and not (e[1] == para and e[0] != 321)]):
            erros.append(f"{para}: sobrou ou faltou efeito")
    ms = re.findall(r"~(\w+)~, ~(uvg\d\d)~, ~(\d+)~, ~(\w+)~ => ~(\w*)~", dados)
    clabs = h.kits(depois["kitlist.2da"])
    for kit, menu, nivel, p, s in ms:
        if h.poderes(final.ler(clabs[kit], "2da")).get(("GA", menu)) != [int(nivel)]:
            erros.append(f"{menu}: {kit} não o recebe só no nível {nivel}")
        lista = [x[1:] for x in h.linhas(depois[menu + ".2da"])[1:]]
        if lista != [[x, "3"] for x in (p, s) if x]:
            erros.append(f"{menu}: lista {lista}")
        nomes = [t1["dialog.tlk"][struct.unpack_from("<i", final.ler(x, "spl"), 8)[0]] for x in (p, s) if x]
        nome = t1["dialog.tlk"][struct.unpack_from("<i", depois[menu + ".spl"], 8)[0]]
        if nome != "Domínio: " + " ou ".join(nomes) or not all(nomes):
            erros.append(f"{menu}: nome {nome}")
        e = [x for _, _, f in h.magia(depois[menu + ".spl"])["niveis"] for x in f]
        if [(x["op"], x["rec"].lower()) for x in e] != [(214, menu)]:
            erros.append(f"{menu}: não abre a própria lista")
    print(f"domínios: {len(ms)} menus, {len(copias)} cópias")
    return erros


def falas(m):
    from eet_ptbr import ler_tlk  # noqa: PLC0415
    return {n: ler_tlk(m / "lang/pt_BR" / n) for n in ("dialog.tlk", "dialogf.tlk")}


def conferir(jogo, m, antes, depois, t0, t1, textos):
    erros = []
    iwd2, final, pares, nomes = k.abrir(m, h.EET / "Icewind Dale 2")
    med = k.medir(iwd2, final, json.loads(k.CONVERSOES.read_text()), pares, nomes)
    c = k.contar(med)
    print("conferidor:", c)
    erros += [f"conferidor: {x} = {n}" for x, n in c.items() if n]
    kits = {x: t + ".2da" for x, t in h.kits(antes["kitlist.2da"]).items() if x in k.KITS}
    mudou = {n for n in depois if depois[n] != antes.get(n)}
    from lojas_itens import Leitor  # noqa: PLC0415
    l = Leitor(jogo)  # ícone e som não mudam; a miniatura não os copia
    copias = dict(re.findall(r"~(spwi\d{3})~ => ~(uvw\d{3})~", (m / "kits/dominios_dados.tph").read_text()))
    citam = {n for n in mudou if n[-3:] in ("spl", "itm", "cre") and n not in TABELAS and not NOSSO.match(n)}
    for n in sorted(citam):
        erros += citacoes(n, antes.get(n) or l.ler(*n.rsplit(".", 1)), depois[n], copias)
    for n in sorted(x for x in antes if x[-3:] in ("spl", "itm", "cre") and x not in citam | TABELAS and any(y.encode() in antes[x].lower() for y in copias)):
        erros += citacoes(n, antes[n], depois[n], copias)
    print(f"{len(citam)} arquivos protegem também da cópia")
    erros += dominios(m, jogo, depois, t1, final)
    if a := {n for n in mudou if n not in TABELAS | set(kits.values()) | citam and not NOSSO.match(n)}:
        erros.append(f"mudou o que não devia: {sorted(a)[:8]}")
    if a := set(antes) - set(depois):
        erros.append(f"sumiu arquivo: {sorted(a)[:8]}")
    for kit, t in kits.items():
        x, y = h.poderes(antes.get(t) or final.ler(t[:-4], "2da")), h.poderes(final.ler(t[:-4], "2da"))
        for p, nv in x.items():
            if p[1] != k.SEM_EXPULSAR and [n for n in nv if n not in y.get(p, [])]:
                erros.append(f"{kit}: perdeu {p} {nv}")
        larg = {len(z) for z in h.linhas(final.ler(t[:-4], "2da"))[1:]}
        if len(larg) != 1:
            erros.append(f"{t}: linhas de tamanhos diferentes {larg}")
    for n in sorted(x for x in depois if NOSSO.match(x) and x.startswith("uvk")):
        d = depois[n]
        if n.endswith("spl"):
            ho, hn = struct.unpack_from("<IH", d, 0x64)
            icones = {h.texto(d[0x3A:0x42])} | {h.texto(d[ho + 40 * i + 4:ho + 40 * i + 12]) for i in range(hn)}
            erros += [f"{n}: falta o ícone {i}" for i in icones if i and not (l.ler(i, "bam") or depois.get(i + ".bam"))]
            mg = h.magia(d)
            if [x[0] for x in mg["niveis"]] != list(range(1, hn + 1)):
                erros.append(f"{n}: níveis fora de ordem")
            usados = sum(len(x[2]) for x in mg["niveis"]) + len(mg["globais"])
            if len(d) != struct.unpack_from("<I", d, 0x6A)[0] + 48 * usados:
                erros.append(f"{n}: tamanho não bate com os efeitos")
            for som in {e["rec"] for x in mg["niveis"] for e in x[2] if e["op"] == 174} | ({h.texto(d[0x10:0x18])} - {""}):
                if not l.ler(som, "wav"):
                    erros.append(f"{n}: falta o som {som}")
            if n[3].isdigit():
                nome, desc = struct.unpack_from("<i", d, 8)[0], struct.unpack_from("<i", d, 0x50)[0]
                print(f"  {n}: {t1['dialog.tlk'][nome]}; {len(mg['niveis'])} formas; {h.resumo(final, n[:-4])}")
                if not t1["dialog.tlk"][desc].startswith(t1["dialog.tlk"][nome]):
                    erros.append(f"{n}: descrição trocada")
    for arq in t0:
        dif = [i for i, x in enumerate(t0[arq]) if x != t1[arq][i]]
        print(f"{arq}: {len(dif)} textos mudados, {len(t1[arq]) - len(t0[arq])} novos")
        if arq == "dialog.tlk" and textos:
            for i in dif:
                print(f"--- {i}\n{t1[arq][i]}")
        ruim = [i for i in dif if re.search(r"Não pode (repelir|usar)|A resistência de Ilmater:|@@|%\\w+%|Só pode ter classe dupla", t1[arq][i])]
        erros += [f"{arq}: sobrou desvantagem no texto {i}" for i in ruim]
    return erros


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("jogo", type=Path, nargs="?")
    ap.add_argument("--icones", type=Path, help="só tira os nove ícones do IWD2 para esta pasta")
    ap.add_argument("--textos", action="store_true", help="escreve as descrições mudadas inteiras")
    ap.add_argument("--guardar", type=Path, help="deixa a miniatura instalada nesta pasta (que não pode existir)")
    a = ap.parse_args(argv)
    if a.icones:
        icones(a.icones)
        return 0
    if not a.jogo:
        ap.error("falta a pasta do jogo")
    sys.path.insert(0, str(h.EET / "ferramentas"))
    with tempfile.TemporaryDirectory(prefix="kits-", dir="/var/tmp") as d:
        m = a.guardar or Path(d) / "jogo"
        try:
            montar(a.jogo.resolve(), m)
        except OSError as e:
            print("não deu para montar:", e)
            return 2
        antes, t0 = foto(m), falas(m)
        erros = weidu(a.jogo.resolve(), m, "--force-install")
        if not erros:
            depois, t1 = foto(m), falas(m)
            erros += conferir(a.jogo, m, antes, depois, t0, t1, a.textos)
            erros += weidu(a.jogo.resolve(), m, "--force-install")
            if foto(m) != depois:
                erros.append(f"instalar de novo mudou {difere(depois, foto(m))}")
            if not a.guardar:
                erros += weidu(a.jogo.resolve(), m, "--force-uninstall")
                if foto(m) != antes:
                    erros.append(f"desinstalar não devolveu {difere(antes, foto(m))}")
                t2 = falas(m)
                if any(t2[n][:len(t0[n])] != t0[n] for n in t0):
                    erros.append("desinstalar não devolveu os textos")
    print(f"{len(erros)} erros", *erros[:15], sep="\n")
    return int(bool(erros))


if __name__ == "__main__":
    sys.exit(main())
