"""P370 e P378 com WeiDU de verdade num jogo de mentira: as 18 pecas saem com o numero do documento, e instalar duas vezes da no mesmo."""
import os
import shutil
import struct
import subprocess
from pathlib import Path

import pytest

import equipe_padrao as q
import poderes_dos_seis as ps
from lojas_itens import Leitor

COPIA = Path(os.environ.get("EET_COPIA", Path.home() / "Jogos/_prova-l18t"))
LIB = Path(__file__).resolve().parent.parent / "mods/univo_eet/lib"


def efeitos(d, forma=0):
    """[(op, em, a, b, quando, dura, recurso, dados, faces, salva, esp)] da forma"""
    h, _, f = struct.unpack_from("<IHI", d, 0x64)
    n, i0 = struct.unpack_from("<HH", d, h + 0x28 * forma + 0x1E)
    out = []
    for p in range(f + 48 * i0, f + 48 * (i0 + n), 48):
        op, em, _, a, b, t, _, dura = struct.unpack_from("<HBBiiBBI", d, p)
        out.append((op, em, a, b, t, dura, d[p + 20:p + 28].split(b"\0")[0].decode("latin1").upper(), *struct.unpack_from("<iiIiI", d, p + 28)[:3], struct.unpack_from("<i", d, p + 0x2C)[0]))
    return out


@pytest.fixture(scope="module")
def feito(tmp_path_factory):
    if not (COPIA / "chitin.key").exists():
        pytest.skip("precisa do jogo")
    t, l = tmp_path_factory.mktemp("poderes"), Leitor(COPIA)
    for d in ("override", "lang/pt_BR", "univo_eet/lib"):
        (t / d).mkdir(parents=True)
    k = bytearray((COPIA / "chitin.key").read_bytes()[:24])
    struct.pack_into("<IIII", k, 8, 0, 0, 24, 24)
    (t / "chitin.key").write_bytes(k)
    lingua, falas = q.ler_tlk(COPIA / "lang/pt_BR/dialog.tlk")
    q.gravar_tlk(t / "lang/pt_BR/dialog.tlk", lingua, falas[:2000])
    (t / "lang/en_US").symlink_to("pt_BR")
    (t / "override/spwi413a.spl").write_bytes(l.ler("spwi413a", "spl"))
    for a in ("poderes_dos_seis.tph", "poderes_dos_seis.baf", "sono_da_vigilancia.tph"):
        shutil.copy(LIB / a, t / "univo_eet/lib")
    for n in ("bdsleep", *(n.lower() for n in l.nomes("spl") if ps.SOMBRA.fullmatch(n.upper()))):  # as sombras do 1250 desta copia
        (t / f"override/{n}.spl").write_bytes(l.ler(n, "spl"))
    (t / "override/splprot.2da").write_bytes(l.ler("splprot", "2da"))
    for a in ("trigger.ids", "action.ids", "object.ids", "boolean.ids"):
        (t / "override" / a).write_bytes(l.ler(a[:-4], "ids"))
    (t / "override/baldur.bcs").write_bytes(b"SC\nSC\n")
    inc = "INCLUDE ~univo_eet/lib/poderes_dos_seis.tph~\n"
    (t / "m.tp2").write_text("BACKUP ~univo_eet/backup~\nAUTHOR ~u~\nBEGIN ~a~\n" + inc + "BEGIN ~b~\n" + inc)
    (t / "WeiDU.log").touch()
    voltas = []
    for k in ("0", "1"):
        r = subprocess.run(["weidu", "m.tp2", "--force-install", k, "--game", ".", "--use-lang", "pt_BR", "--no-exit-pause", "--noautoupdate", "--skip-at-view"],
                           cwd=t, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=100)
        assert r.returncode == 0 and "ERROR" not in r.stdout and "WARNING" not in r.stdout, r.stdout[-2500:]
        voltas.append({p.stem.lower(): p.read_bytes() for p in (t / "override").glob("*.[sS][pP][lL]")})
    assert voltas[0] == voltas[1]
    return voltas[0], q.ler_tlk(t / "lang/pt_BR/dialog.tlk")[1], l, (t / "override/baldur.bcs").read_text("latin1")


def test_os_doze_com_nome_texto_icone_e_uma_forma_valida(feito):
    spl, falas, l, _ = feito
    for i in range(1, 7):
        for x in "hf":
            d = spl[f"uvs{i}{x}"]
            nome, texto = (falas[struct.unpack_from("<i", d, o)[0]][1].decode() for o in (8, 0x50))
            assert texto.startswith(nome + "\n\nAlcance:") and "uma vez por dia" in texto
            assert struct.unpack_from("<H", d, 0x1C)[0] == 4 and l.ler(d[0x3A:0x42].split(b"\0")[0].decode().lower(), "bam") and l.ler(d[0x76:0x7E].split(b"\0")[0].decode().lower(), "bam")
            assert efeitos(d), f"uvs{i}{x} nao faz nada"


def test_numeros_do_documento(feito):
    s = feito[0]
    e = {n: efeitos(d) for n, d in s.items()}
    tem = lambda n, *v: any(x[:len(v)] == v for x in e[n])  # noqa: E731
    assert tem("uvs1h", 190, 2, 2, 0, 0, 30) and tem("uvs1f", 101, 2, 0, 24, 0, 30) and [x[5] for x in e["uvs1f"] if x[0] == 146] == [0, 6, 12, 18, 24] and tem("uvs1v", 18, 2, 5, 0, 0, 6)
    assert tem("uvs2h", 101, 2, 0, 216, 0, 30) and [x[4:6] + x[7:9] for x in e["uvs2f"]] == [(4, 6 * r, 1, 6) for r in range(5)] and tem("uvs2p", 101, 1, 0, 154, 9)
    assert tem("uvs3h", 193, 1, 0, 1, 0, 30) and tem("uvs3p", 91, 1, 10, 0, 9)
    assert {x[5] for x in e["uvs3f"]} == {18} and any(x[0] == 185 for x in e["uvs3f"]) and all(x[1] == 1 for x in e["uvs3f"])
    assert tem("uvs4h", 116) and e["uvs4h"][0][9] == 1 and tem("uvs4f", 0, 2, 1, 0, 0, 60) and tem("uvs4f", 325, 2, 1, 0, 0, 60)
    assert tem("uvs5h", 37, 2, 5, 0, 0, 18) and e["uvs5f"][0][7:] == (3, 6, 1, 256) and tem("uvs5f", 24, 2, 0, 0, 0, 12) and tem("uvs5p", 33, 1, 1, 0, 9)
    assert tem("uvs6f", 54, 2, -5, 0, 0, 18) and next(x for x in e["uvs6f"] if x[0] == 178)[1:6] == (2, 236, 6, 0, 18) and next(x for x in e["uvs6f"] if x[0] == 178)[-1] == 5 and tem("uvs6v", 208, 1, 1, 0, 0, 6) and tem("uvs6w", 232, 1, 0, 3, 9, 0, "UVS6V") and tem("uvs6p", 146, 1, 0, 1, 1, 0, "UVS6W")
    assert [efeitos(s["uvs6h"], i)[0][:4] + efeitos(s["uvs6h"], i)[0][7:9] for i in (0, 10, 20)] == [(17, 1, 0, 0, 1, 10), (17, 1, 10, 0, 1, 10), (17, 1, 20, 0, 1, 10)]


def test_a_passiva_entrega_os_dois(feito):
    for i in range(1, 7):
        assert {x[6] for x in efeitos(feito[0][f"uvs{i}p"]) if x[0] == 171} == {f"UVS{i}H"} | ({f"UVS{i}F"} if i not in (1, 2, 4) else set())
    for i in (1, 2, 4):  # o feitico destes so vem no nivel 3, e uma vez
        assert [(x[0], x[6]) for x in efeitos(feito[0][f"uvs{i}g"])] == [(171, f"UVS{i}F"), (206, f"UVS{i}G")]


def test_nada_depois_do_232(feito):
    """o motor nao aplica o que vem depois de um 232 na mesma magia (partida de 31/12)"""
    for n, d in feito[0].items():
        ops = [x[0] for x in efeitos(d)]
        assert 232 not in ops[:-1], n


def test_olho_na_palma_pega_os_inimigos_em_volta(feito):
    assert struct.unpack_from("<H", feito[0]["uvs4h"], 0x98)[0] == 159 and struct.unpack_from("<H", feito[0]["uvs4f"], 0x98)[0] == 1


def test_o_que_a_passiva_barra(feito):
    barra = lambda n: {x[6] for x in efeitos(feito[0][n]) if x[0] == 206}  # noqa: E731
    assert all(efeitos(feito[0][f"uvs{i}p"])[-1][:1] + efeitos(feito[0][f"uvs{i}p"])[-1][6:7] == (206, f"UVS{i}P") for i in range(1, 7))  # pedida duas vezes, vale uma; no fim, senao barra o resto dela mesma
    assert {"SPWI116", "SPPR102", "BDSLEEP"} < barra("uvs4p") and {"SPPR105", "SPIN688"} < barra("uvs2p") and barra("uvs1p") == {"UVS1P"}
    elfo, l = ps.linhas_de_elfo(feito[2].ler("splprot", "2da").decode("latin1")), feito[2]  # as sombras de sono, todas e so elas, pelo que fazem: o numero muda a cada montagem
    e = {n.upper(): list(ps.efeitos(l.ler(n, "spl"))) for n in l.nomes("spl") if ps.SOMBRA.fullmatch(n.upper())}
    sono = {n for n, x in e.items() if any(y[0] == 39 for y in x) and any(y[0] in (318, 324) and y[4] in elfo for y in x)} | {y[5] for y in ps.efeitos(l.ler("bdsleep", "spl")) if ps.SOMBRA.fullmatch(y[5])}
    assert len(sono) >= 4 and {x for x in barra("uvs4p") if ps.SOMBRA.fullmatch(x)} == sono


def test_dissipar_tira_magia_e_nao_tira_passiva(feito):
    for n, d in feito[0].items():
        if n[:3] == "uvs" and n[4] in "hfpg" and n != "uvs6h":  # cura na hora: nada a dissipar
            h, f = struct.unpack_from("<I", d, 0x64)[0], struct.unpack_from("<I", d, 0x6A)[0]
            q_, i0 = struct.unpack_from("<HH", d, h + 0x1E)
            tira = {d[f + 48 * i + 13] for i in range(i0, i0 + q_)}
            assert tira <= {"p": {0}, "g": {0}, "h": {1, 3}, "f": {1, 3}}[n[4]], (n, tira)


def test_roteiro_entrega_os_seis_em_qualquer_lugar(feito):
    assert [feito[3].count(f"UVS{n}P") for n in range(1, 7)] == [12] * 6  # seis lugares, duas instalacoes no mesmo jogo de mentira
    assert [feito[3].count(f"UVS{n}G") for n in (1, 2, 4)] == [12] * 3
    assert (LIB / "poderes_dos_seis.baf").read_text().count("ActionOverride(Player") == 36 * 2 + 6 + 18 * 2  # a pessoa aplica em si: o roteiro do mundo nao lanca magia
