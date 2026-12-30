"""provar_guerra.py (P303): o marcador nao estraga o arquivo, a ficha aceita efeito e item, e o julgamento separa o certo do errado"""
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import provar_guerra as g  # noqa: E402


def arquivo(passo, habilidades, globais=1):
    """magia (40) ou item (56): `habilidades` = quantos efeitos cada uma tem; o opcode de cada efeito e o numero dele"""
    oh, oe = 0x72, 0x72 + passo * len(habilidades)
    b = bytearray(oe)
    struct.pack_into("<IHI", b, 0x64, oh, len(habilidades), oe)
    struct.pack_into("<HH", b, 0x6E, 0, globais)
    j = globais
    for k, n in enumerate(habilidades):
        struct.pack_into("<HH", b, oh + passo * k + 0x1E, n, j)
        j += n
    return bytes(b) + b"".join(struct.pack("<H46x", 300 + k) for k in range(j))


def ficha(n_efeitos=1, itens=2):
    f = bytearray(0x2D4)
    f[0x33] = 1
    ov = len(f)
    f += struct.pack("<40h", *([-1] * 38), 0, 0)
    oi = len(f)
    f += b"".join(struct.pack("<8s12x", b"SW1H01") for _ in range(itens))
    oe = len(f)
    f += b"\1" * (264 * n_efeitos)
    struct.pack_into("<III", f, 0x2B8, ov, oi, itens)
    struct.pack_into("<II", f, 0x2C4, oe, n_efeitos)
    return bytes(f)


@pytest.mark.parametrize("passo", (40, 56))
def test_marca_poe_o_marcador_em_toda_habilidade_e_guarda_o_resto(passo):
    a = arquivo(passo, (2, 0, 3))
    b = g.marca(a, "UVGMAGIA", passo)
    oh, nh, oe = struct.unpack_from("<IHI", b, 0x64)
    ops = [struct.unpack_from("<H", b, z)[0] for z in range(oe, len(b), 48)]
    assert ops[:1] == [300]
    por = [ops[j:j + n] for n, j in (struct.unpack_from("<HH", b, oh + passo * k + 0x1E) for k in range(nh))]
    assert por == [[206, 265, 301, 302], [206, 265], [206, 265, 303, 304, 305]]


def test_contas_nao_se_misturam_nas_8_letras():
    assert len({g.conta(t) for t in g.TIPOS}) == len(g.TIPOS) and max(len(g.conta(t)) for t in g.TIPOS) == 8


def test_marcador_vence_na_hora_que_diz_o_uso():
    e = g.efeito(206, p1=-1, dura=g.DURA, nome="UVGPOCAO")
    assert len(e) == 48 and struct.unpack_from("<I", e, 14)[0] == g.DURA and e[20:28] == b"UVGPOCAO"


def test_ficha_ganha_efeito_sem_perder_os_que_tinha():
    f = g.com_efeitos(ficha(2), [g.contingencia(2)])
    o, n = struct.unpack_from("<II", f, 0x2C4)
    assert n == 3 and f[o:o + 528] == b"\1" * 528 and len(f) == o + 264 * 3
    z = o + 528
    assert struct.unpack_from("<IIIiI", f, z + 8) == (232, 1, 0, 0, 2) and g.res(f[z + 0x28:z + 0x30]) == "uvgcont"


def test_ficha_ganha_item_em_vaga_livre():
    f = g.dar(ficha(), [("potn52", 5), ("wand04", 20)])
    assert g.mochila(f) == ["sw1h01", "sw1h01", "potn52", "wand04"]
    ov = struct.unpack_from("<I", f, 0x2B8)[0]
    assert [struct.unpack_from("<h", f, ov + 2 * k)[0] for k in g.pe.VAGAS[:3]] == [2, 3, -1]


def test_melhor_janela_e_a_do_lado_mais_fraco():
    us = [("aliado", f"a{k}", "magia", 100 + k) for k in range(5)] + [("inimigo", "x", "pocao", 101), ("inimigo", "y", "varinha", 300), ("inimigo", "z", "magia", 301), ("aliado", "b", "magia", 302), ("aliado", "c", "magia", 303)]
    us.sort(key=lambda u: u[3])
    t0, quem, tipos = g.melhor(us, 6)
    assert t0 == 300 and quem["inimigo"] == {"y", "z"} and tipos["aliado"]["magia"] == 2


def test_melhor_sem_uso_nenhum():
    assert g.melhor([], 6)[1] == {}


def test_quadros_e_saltos_do_log():
    qs, saltos = g.quadros("UVREF quadros e42 58.9 21 1000\nUVREF quadros e42 30.0 400 2000\nUVREF salto e42 2500\n")
    assert qs == {"e42": [(58.9, 21), (30.0, 400)]} and saltos == [("e42", 2500)]


def test_totais_vale_a_ultima_conta():
    assert g.totais("UVREF contas 1 UVGMAGIA=2 UVGPOCAO=0\nUVREF contas 2 UVGMAGIA=9 UVGPOCAO=4\n") == {"magia": 9, "pocao": 4}


def gente(lado, n, tipos):
    ea = 255 if lado == "inimigo" else 4
    return {f"{lado}{k}": {"efeitos": [], "estado": 0, "vida": 50, "ea": ea, "pos": None, "marcas": [(tipos[k % len(tipos)], (1000 + k % 20 + g.DURA) * 15)]} for k in range(n)}


def cena(n=24, tipos=("UVGMAGIA", "UVGCONTI", "UVGVARIN", "UVGPOCAO")):
    eu = {"efeitos": [(63, 0, 0, 9, 0, g.APOTEOSE)], "estado": 0, "vida": 400, "ea": 2, "pos": (0, 0), "marcas": [("UVGMAGIA", (1001 + g.DURA) * 15)]}
    eq = {q: dict(eu) for q in ("EU", "UVT0", "UVT1")}
    s = lambda h: {"hora": h, "equipe": eq, "gente": {**gente("aliado", n, tipos), **gente("inimigo", n, tipos)}, "sujo": False}  # noqa: E731
    return dict(zip(g.SNAPS, (s(1030), s(1040), s(1200), s(11000))))


LOG = ("UVREF estado 42\nUVREF venceu\nUVREF quadros e42 58.0 25 1\nUVREF contas 9 UVGMAGIA=90 UVGCONTI=9 UVGVARIN=20 UVGPOCAO=30 UVGSOPRO=1 UVGGARRA=5\n")


def test_guerra_certa_passa():
    assert g.julgar("tudo", cena(), LOG, 30)[0] == []


@pytest.mark.parametrize("muda, frase", (
    (lambda s, t: (cena(6), t), "so "), (lambda s, t: (cena(24, ("UVGMAGIA", "UVGPOCAO")), t), "sem: contingencia, varinha"), (lambda s, t: (s, t.replace("UVREF venceu\n", "")), "nao foi vencida"),
    (lambda s, t: (s, t.replace("58.0 25", "12.0 25")), "abaixo de 30"), (lambda s, t: (s, t.replace("58.0 25", "58.0 1200")), "sem quadro novo"), (lambda s, t: (s, t + "UVREF salto e42 4000\n"), "buraco"),
    (lambda s, t: (s, t.replace("UVGSOPRO=1", "UVGSOPRO=0")), "ninguem usou sopro"), (lambda s, t: ({**s, "gravou2": {**s["gravou2"], "sujo": True}}, t), "recarga nao aconteceu"),
    (lambda s, t: ({**s, "fim": {**s["fim"], "gente": {"x": {"efeitos": [(15, 1, 0, 0x1000, 1100 * 15, "SPWI304")], "estado": 0, "vida": 9, "ea": 4, "pos": None, "marcas": []}}}}, t), "efeito preso")))
def test_cada_defeito_e_pego(muda, frase):
    s, t = muda(cena(), LOG)
    assert any(frase in x for x in g.julgar("tudo", s, t, 30)[0])


def test_ordens_so_de_um_alvo_ou_em_si():
    def magia(alvo, hostil):
        b = bytearray(arquivo(40, (1,)))
        b[0x72 + 0xC] = alvo
        struct.pack_into("<I", b, 0x18, 0x400 if hostil else 0)
        return bytes(b)

    class L:
        def ler(self, n, _t):
            return {"spwi112": magia(1, True), "spwi304": magia(4, True), "spwi408": magia(5, False)}[n]
    f = bytearray(ficha())
    struct.pack_into("<II", f, 0x2B0, len(f), 3)
    f += b"".join(struct.pack("<8sI", n, 1) for n in (b"SPWI112", b"SPWI304", b"SPWI408"))
    assert g.ordens(L(), bytes(f)) == [("spwi112", "ele"), ("spwi408", "eu")]


def test_recarrega_o_primeiro_save_rapido_que_nao_tem_numero():
    """30/12: pedir 'Rápida-1' nao recarregou nada, e o motor nao avisa"""
    assert sum("LoadGame('000000001-(Abdel)-Gravação-Rápida')" in x for _, x in g.fases([(1, "")])) == 1


def test_contingencia_dispara_uma_vez_so():
    assert struct.unpack_from("<i", g.contingencia(), 0x40)[0] == 1
    s = cena()
    s["gravou1"]["gente"]["inimigo1"]["marcas"] *= 2
    assert any("mais de uma vez" in x for x in g.julgar("tudo", s, LOG, 20)[0])


def test_foto_perdida_sai_no_relatorio():
    assert any(x.startswith("sem foto na hora certa: garras") for x in g.julgar("tudo", cena(), LOG + "UVREF sem_garras\n", 20)[1])


@pytest.mark.parametrize("sopra, fim", ((True, "soprou garras"), (False, "sem_sopro sem_garras")))
def test_a_foto_do_sopro_sai_no_quadro_dele_e_antes_de_gravar(tmp_path, sopra, fim):
    """o motor da luta no luajit: 30 quadros por segundo, uma volta a cada 1,5 s; o sopro acerta 2 s depois da ordem, ou nunca"""
    luajit = shutil.which("luajit")
    if not luajit:
        pytest.skip("sem luajit")
    (tmp_path / "t.lua").write_text("""
local agora, log, sopro, hora = 1000, {}, nil, {}
function Infinity_GetClockTicks() return agora end
function uvTick() end
function uvLe(n) if n == 'bd_battle' then return 42 end if n == 'NUVGSOPR' and sopro and agora >= sopro then return 1 end if n == 'NUVGGARR' then return agora > 3000 and (SOPRA and agora >= 20000 and 2 or 1) or 0 end return 0 end
function uvLog(t) if not t:find('^quadros') and not t:find('^contas') then log[#log + 1] = t:match('%S+') hora[log[#log]] = agora end end
function uvA(t) if SOPRA and t:find('uvds04') and not sopro then sopro = agora + 2000 end if t:find('JumpToObject') then assert(t:find('UVT1')) hora.salto = agora end if t:find('MoveViewObject') then hora.camera = hora.camera or agora end end
""".replace("SOPRA", str(sopra).lower()) + g.MOTOR + """
uvMagias, uvVarinhas, uvSopro, uvGarras, uvNomes = {{}, {}, {}, {}, {}, {}}, {}, {'uvds04a'}, {'uvds13a'}, {'UVGSOPRO'}
uvFogueira, uvQuando, uvAos, uvPrazo = {0, 0}, 42, 25000, 1400000
for q = 1, 6000 do agora = agora + 33 uvTick() if q % 45 == 0 and uvN ~= 9 then uvLaco(8, 9, 18) end end
print(table.concat(log, ' '), uvN, sopro and hora.soprou - sopro < 40, hora.soprou and hora.camera < hora.soprou and hora.garras >= 20000 and hora.garras < 20040 and hora.salto < hora.garras)
""")
    r = subprocess.run([luajit, tmp_path / "t.lua"], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    log, n, no_quadro, camera = r.stdout.strip().split("\t")
    assert log == f"estado {fim}" and n == "9"
    assert not sopra or (no_quadro, camera) == ("true", "true")
