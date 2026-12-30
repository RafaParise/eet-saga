"""Componente 2380: entra com os desenhos gerados, troca os antigos, sai devolvendo o que havia, e sem a pasta gerada nao instala"""
import re
import shutil
import struct
import subprocess
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
LIB = RAIZ / "mods/univo_eet/lib"
TLK = b"TLK V1  " + struct.pack("<HII", 0, 1, 18 + 26) + bytes(26)


def jogo(t):
    for d in ("override", "lang/pt_BR", "univo_eet/lib"):
        (t / d).mkdir(parents=True)
    (t / "chitin.key").write_bytes(b"KEY V1  " + struct.pack("<IIII", 0, 0, 24, 24))
    (t / "lang/pt_BR/dialog.tlk").write_bytes(TLK)
    (t / "lang/en_US").symlink_to("pt_BR")
    shutil.copy(LIB / "gestos.tph", t / "univo_eet/lib")
    (t / "univo_eet/univo_eet.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\nINCLUDE ~univo_eet/lib/gestos.tph~\n")
    (t / "WeiDU.log").touch()
    (t / "override/WQLS1GD.BAM").write_bytes(b"velho")


def weidu(t, modo):
    return subprocess.run(["weidu", "univo_eet/univo_eet.tp2", modo, "0", "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                          cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)


def test_entra_e_sai_como_achou(tmp_path):
    jogo(tmp_path)
    g = tmp_path / "univo_eet/gestos"
    g.mkdir()
    novos = {"WQLS1GD.BAM": b"BAM V1  novo", "UVUS0000.BAM": b"BAMCV1  x", "uvguard.txt": b"WQLS1\n", "uvusar.txt": b"POTN08 UVUS0000 1\n", "uvmaos.bin": bytes(104)}
    for n, b in novos.items():
        (g / n).write_bytes(b)
    r = weidu(tmp_path, "--force-install")
    assert r.returncode == 0 and "ERROR" not in r.stdout, r.stdout[-1500:]
    assert {p.name.lower(): p.read_bytes() for p in (tmp_path / "override").iterdir()} == {n.lower(): b for n, b in novos.items()}
    r = weidu(tmp_path, "--force-uninstall")
    assert {p.name.lower(): p.read_bytes() for p in (tmp_path / "override").iterdir()} == {"wqls1gd.bam": b"velho"}, r.stdout[-1500:]


def test_sem_os_desenhos_nao_instala(tmp_path):
    jogo(tmp_path)
    assert "INSTALLED" not in weidu(tmp_path, "--force-install").stdout.replace("NOT INSTALLED", "")
    assert [p.name for p in (tmp_path / "override").iterdir()] == ["WQLS1GD.BAM"]


def test_ligado_no_mod_na_ordem_e_na_conferencia_final():
    assert "DESIGNATED 2380" in (RAIZ / "mods/univo_eet/univo_eet.tp2").read_text(encoding="utf-8")
    ordem = re.search(r'^ORDEM="([\d ]+)"', (RAIZ / "ferramentas/instalar_na_prova.sh").read_text(encoding="utf-8"), re.M)[1].split()
    assert max(ordem.index(x) for x in ("1110", "1130", "1200", "2080", "2100", "2370")) < ordem.index("2380") < ordem.index("1690")
    assert (RAIZ / "ferramentas/provar_final.sh").read_text(encoding="utf-8").count("tem 2380") == 4


def test_toda_leitura_que_roda_conta_na_saida():
    """30/12: quatro conferidores novos rodavam e a bateria nao lia o resultado: reprovados, a saida dela seguia 0"""
    import re
    s = (RAIZ / "ferramentas/provar_final.sh").read_text(encoding="utf-8")
    parte = s[s.index("\nleitura)"):]
    parte = parte[:parte.index(";;")]
    linha = next(x for x in parte.splitlines() if x.lstrip().startswith('cat "$Q"'))
    lido = set(re.findall(r"\$Q/([\w-]+)\.saida", linha)) | {n for g in re.findall(r"\{([^}]*)\}\.saida", linha) for n in g.split(",")}
    assert set(re.findall(r"\br ([\w-]+) ", parte)) == lido


def test_nenhuma_biblioteca_disputa_funcao():
    """30/12: virtude, desarme e pericias so entram se acharem os bytes do motor; uma funcao trocada por duas no inicio do programa desligaria uma delas calada. A gestos divide so em entra_tarde, que encadeia"""
    trocas = {}
    for c in sorted((RAIZ / "ferramentas").glob("*/*.c")):
        s = c.read_text(encoding="utf-8")
        if c.name == "gestos.c":
            i, j = s.index("static void entra_tarde(void) {"), s.index("static int acha(struct dl_phdr_info")
            s, tarde = s[:i] + s[j:], s[i:j]
        onde = {m[1]: int(m[2], 16) for m in re.finditer(r"(?m)^#define (\w+) (0x[0-9a-f]+)\b", s)}
        for n in {*re.findall(r"\{(\w+), \d+, \{0x", s), *re.findall(r"troca\(base \+ (\w+),", s)} & set(onde):
            trocas.setdefault(onde[n], []).append(f"{c.name} {n}")
        if c.name == "gestos.c":
            assert {onde[n] for n in re.findall(r"\{(\w+), \d+, \{0x", tarde)} >= {0x445340, 0x4464A0, 0x444D10}
    assert len(trocas) > 25 and not {hex(k): v for k, v in trocas.items() if len(v) > 1}
