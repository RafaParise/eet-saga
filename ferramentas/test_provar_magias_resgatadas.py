"""a prova do 2745 aprova a magia certa e reprova cada defeito, com saves de mentira"""
import struct

import pytest

import provar_magias_resgatadas as r

V, C = r.VIDA, r.CENTRO


def fic(vida=V, efs=(), estado=0):
    """efs: (fonte, opcode, p1, especial, relogio em que acaba)"""
    b = bytearray(0x2D4 + 264 * len(efs))
    struct.pack_into("<I", b, 0x20, estado)
    struct.pack_into("<HH", b, 0x24, vida, V)
    struct.pack_into("<II", b, 0x2C4, 0x2D4, len(efs))
    for i, (fonte, op, p1, esp, fim) in enumerate(efs):
        z = 0x2D4 + 264 * i
        struct.pack_into("<I", b, z + 8, op)
        struct.pack_into("<i", b, z + 0x14, p1)
        struct.pack_into("<I", b, z + 0x20, fim * 15)
        struct.pack_into("<I", b, z + 0x40, esp)
        b[z + 0x8C:z + 0x94] = fonte.upper().encode().ljust(8, b"\0")
    return bytes(b)


def pena(fim):
    return [("uvmnebp", 346, -10, 4, fim), ("uvmnebp", 346, -10, 5, fim), ("uvmnebp", 142, 0, 0, fim), ("uvmnebr", 206, 0, 0, fim)]


def livre(fim):
    return [("uvmnebt", 206, 0, 0, fim), ("uvmnebr", 206, 0, 0, fim)]


def ruins(achados):
    return [x[0] for x in achados if x[1] != "ok"]


# ---- tremor
def tremor():
    antes = {q: (fic(), C) for q in r.PERTO["tremor"]} | {q: (fic(), r.ALEM) for q in r.TRIO("l")}
    depois = antes | {q: (fic(V - 4, [("spwi127", 39, 0, 0, 106)]), C) for q in r.TRIO("f") + r.TRIO("a")}
    fim = antes | {q: (fic(V - 4), C) for q in r.TRIO("f") + r.TRIO("a")}
    return [(98, fic(), antes), (102, fic(), depois), (112, fic(), fim)]


def julga_t(ss):
    return r.julga_tremor("tremor-mago", "spwi127", ss)


def test_tremor_certo():
    assert ruins(julga_t(tremor())) == [] and r.saida(julga_t(tremor())) == 0


def test_tremor_o_dado_vira_um_do_trio():
    ss = tremor()
    for i in (1, 2):
        ss[i][2]["f1"] = (fic(), C)
    assert ruins(julga_t(ss)) == []


def test_tremor_errado():
    ss = tremor()
    ss[1][2].update({q: (fic(), C) for q in r.TRIO("a")})
    assert "tremor-mago: aliado perto" in ruins(julga_t(ss))
    ss = tremor()
    ss[1][2]["l2"] = ss[1][2]["f1"][0], r.ALEM
    assert "tremor-mago: a mais de 3 m" in ruins(julga_t(ss))
    ss = tremor()
    ss[1] = (102, fic(V - 3), ss[1][2])
    assert ruins(julga_t(ss)) == ["tremor-mago: o lancador"]
    ss = tremor()
    ss[1][2]["f2"] = fic(V - 9, [("spwi127", 39, 0, 0, 106)]), C
    assert "tremor-mago: inimigo perto" in ruins(julga_t(ss))
    ss = tremor()
    ss[2][2]["f3"] = fic(V - 4, [("spwi127", 39, 0, 0, 160)]), C  # nao se levanta
    assert len(ruins(julga_t(ss))) == 1


def test_tremor_sem_prova():
    ss = tremor()
    assert r.saida(julga_t(ss[:2])) == 2
    ss[0][2]["l1"] = fic(), C  # quem devia estar longe nasceu perto
    assert r.saida(julga_t(ss)) == 2
    ss = tremor()
    assert r.saida(julga_t([ss[0], ss[1], (106, *ss[2][1:])])) == 2


# ---- matador
def matador():
    antes = {q: (fic(), C) for q in r.PERTO["matador"]}
    depois = {q: x for q, x in antes.items() if q != "f1"} | {"f2": (fic(0), C), "f3": (fic(5, estado=0x800), C)} | {q: (fic(V - 11), C) for q in r.TRIO("s")}
    return [(10, fic(), antes), (30, fic(), depois)]


def test_matador():
    julga = lambda ss: r.julga_matador("matador", "spwi436", ss)  # noqa: E731
    assert ruins(julga(matador())) == []
    for quem, x, rot in (("g1", fic(V - 5), "golem"), ("u1", None, "morto-vivo"), ("s1", fic(V - 30), "falha so na 1a")):
        ss = matador()
        ss[1][2].pop(quem) if x is None else ss[1][2].update({quem: (x, C)})
        assert ruins(julga(ss)) == [f"matador: {rot}"]
    ss = matador()
    ss[1][2].update({q: (fic(V - 7), C) for q in r.TRIO("p")})
    assert ruins(julga(ss)) == ["matador: passa na 1a"]
    assert r.saida(julga(ss[:1])) == 2


# ---- neblina
def neblina():
    imune = {q: (fic(), C) for q in ("u1", "g1")}

    def cena(f, p, onde_f=C, onde_p=C):
        return imune | {q: (fic(efs=f), onde_f) for q in r.TRIO("f")} | {q: (fic(efs=p), onde_p) for q in r.TRIO("p")}
    return [(0, None, cena([], [])), (6, None, cena(pena(40), livre(182))), (20, None, cena(pena(60), livre(182))), (24, None, cena(pena(60), livre(182), r.FORA, r.FORA)),
            (50, None, cena(pena(60), livre(222), r.FORA, C)), (155, None, cena([], livre(222), r.FORA, C))]


def julga_n(ss):
    return r.julga_neblina("neblina", "spwi531", ss)


def test_neblina_certa():
    assert ruins(julga_n(neblina())) == []


def troca(i, quem, efs, onde):
    ss = neblina()
    ss[i][2].update({q: (fic(efs=efs), onde) for q in quem})
    return ruins(julga_n(ss))


def test_neblina_errada():
    f, p = r.TRIO("f"), r.TRIO("p")
    assert "neblina: falha, na 1a rodada" in troca(1, f, livre(182), C)  # o 321 nao tirou a protecao: a duvida (a)
    assert "neblina: falha, na 1a rodada" in troca(1, f, pena(40) + pena(46), C)  # a pena se acumula
    assert "neblina: falha, na 1a rodada" in troca(1, f, [e for e in pena(40) if e[3] != 5], C)  # so contra Encantamento
    assert "neblina: passa, 14 s depois" in troca(2, p, pena(60), C)
    assert troca(2, p, livre(196), C)[0] == "neblina: quem passou nao testa de novo la dentro"
    assert "neblina: morto-vivo e golem, na 1a rodada" in troca(1, ["g1"], livre(20), C)
    assert "neblina: a pena continua ao sair" in troca(3, f, [], r.FORA)
    assert troca(4, f, pena(90), r.FORA) == ["neblina: fora dela a pena nao se renova"]
    assert troca(5, f, pena(190), r.FORA) == ["neblina: 131 s fora, acabou"]
    assert troca(4, p, livre(182), C) == ["neblina: quem sai e volta testa de novo"]


def test_neblina_pena_que_acaba_fora_e_certa():
    assert troca(4, r.TRIO("f"), [], r.FORA) == []


def test_neblina_sem_prova():
    ss = neblina()
    ss[3][2]["f1"] = ss[3][2]["f1"][0], C  # o pulo nao tirou a criatura da nevoa
    assert r.saida(julga_n(ss)) == 2
    assert r.saida(julga_n(neblina()[:5])) == 2


# ---- nuvem
def nuvem(tempos=(150, 170, 190, 210, 230, 250), fim=180):
    ss, b = [(1000, None, {})], {}
    for m, t in zip(r.MOMENTOS, tempos):
        efs = pena(1000 + t + 30) if t <= fim else []
        b = b | {m + z: (fic(efs=efs), C) for z in "xy"}
        ss.append((1000 + t, None, b))
    return ss


def test_nuvem():
    julga = lambda ss: r.julga_nuvem("nuvem", "spwi531", ss)  # noqa: E731
    assert ruins(julga(nuvem())) == [] and len(julga(nuvem())) == 5  # o de 190 s nao diz nada
    assert ruins(julga(nuvem(fim=160))) == ["nuvem: aos 170 s"]
    assert ruins(julga(nuvem(fim=999))) == [f"nuvem: aos {t} s, ja acabou" for t in (210, 230, 250)]
    assert r.saida(julga(nuvem((100, 110, 120, 130, 135, 138)))) == 2  # partida lenta: nao chegou ao fim da nevoa
    assert r.saida(julga(nuvem()[:4])) == 2


# ---- a cena
def test_cada_save_da_cena_e_copiado_antes_de_o_jogo_apagar():
    """o jogo guarda 4 saves rapidos; cada sinal esperado sai mesmo na cena, na mesma ordem"""
    for c in r.CASOS:
        fs, sinais = r.fases(c, "spwi127"), [x[4:].replace("UVREF.", "").replace("[.]", ".").replace(".", " ").strip() for x in r.passos(c).split() if x.startswith("log:")]
        ditos = [x.split("'")[1].rstrip(".").strip() for _, x in fs if x.startswith("uvLog(")]
        assert [d for d in ditos if d in sinais] == sinais, c
        copia_em = [y[4:].replace("UVREF.", "").replace("[.]", "").replace(".", " ").strip() for x, y in zip(r.passos(c).split()[1:], r.passos(c).split()) if x.startswith("saves:")]
        n = 0
        for _, x in fs:
            n += x == r.SALVA
            assert n <= 4, c
            if x.startswith("uvLog(") and x.split("'")[1].rstrip(".").strip() in copia_em:
                n = 0
        assert n == 0, c  # nenhum save fica para tras


def test_espera_entre_sinais_cabe_nos_40_s():
    for c in r.CASOS:
        soma = 0
        sinais = r.passos(c)
        for ms, x in r.fases(c, "spwi127"):
            if x.startswith("uvLog(") and x.split("'")[1].replace(" ", ".").replace(".", "") in sinais.replace("UVREF", "").replace("[.]", "").replace(".", ""):
                assert soma < 36000, (c, x)
                soma = 0
            soma += ms


def test_criaturas_da_prova(monkeypatch):
    molde = bytearray(0x2D4 + 264)  # como o ogre01: um efeito, no fim da ficha
    molde[0x33] = 1
    struct.pack_into("<II", molde, 0x2C4, 0x2D4, 1)
    monkeypatch.setattr(r.mm, "alvo", lambda _l, _x: bytes(molde))
    f = {q: r.ficha(None, q) for q in r.criaturas()}
    assert all(len(r.nome(q)) <= 8 for q in f)
    assert set(f["f1"][0x54:0x59]) == {40} and set(f["p1"][0x54:0x59]) == {0} and list(f["s1"][0x54:0x59]) == [0, 40, 40, 40, 40]
    assert all(x <= 127 for b in f.values() for x in b[0x54:0x59])  # byte sem sinal: 236 e falhar sempre, e nenhuma ficha do jogo passa de 127
    bonus = lambda b: [struct.unpack_from("<IIIiIII", b, z + 8) for z in range(0x2D4 + 264, len(b), 264)]  # noqa: E731
    assert bonus(f["f1"]) == [] and bonus(f["s1"]) == [(33, 1, 0, 20, 0, 9, 0)] and [x[0] for x in bonus(f["p1"])] == [33, 36, 37]
    assert [struct.unpack_from("<I", f[q], 0x2C8)[0] for q in ("f1", "s1", "p1")] == [1, 2, 4]
    assert (f["u1"][0x271], f["g1"][0x272], f["a1"][0x270], f["f1"][0x270]) == (4, 144, 6, 255)
    assert f["f1x"][0x280:0x2A0].rstrip(b"\0") == b"uvmzf1x"


def test_acha_a_magia_pelo_que_o_gerador_escreveu(tmp_path):
    d = tmp_path / "univo_eet/magias_resgatadas"
    d.mkdir(parents=True)
    fs = [("sppr523", 1, "spwi149"), ("sppr523", 2, "sppr133"), ("spwi707", 1, "spwi440"), ("spwi804", 1, "spwi532")]
    (d / "feitas.json").write_text(r.json.dumps([dict(zip(("iwd", "tipo", "spl"), x)) for x in fs]))
    assert r.magias(tmp_path) == {"tremor-mago": "spwi149", "tremor-druida": "sppr133", "matador": "spwi440", "neblina": "spwi532", "nuvem": "spwi532"}


def test_o_leitor_enxerga_a_criatura_e_o_lugar_dela(monkeypatch, tmp_path):
    (tmp_path / "BALDUR.SAV").write_bytes(b"")
    a = bytearray(0x60 + 272 + 4)
    struct.pack_into("<IH", a, 0x54, 0x60, 1)
    struct.pack_into("<HH", a, 0x60 + 0x20, 1230, 720)
    a[0x60 + 0x80:0x60 + 0x88] = b"*VMZF1X\0"
    struct.pack_into("<II", a, 0x60 + 0x88, 0x60 + 272, 4)
    monkeypatch.setattr(r.mm.pi, "area", lambda _s: {"BG2600.ARE": bytes(a)})
    assert r.bichos(tmp_path) == {"f1x": (bytes(4), (1230, 720))}


@pytest.mark.parametrize("nome", ["EET-iwd", "eet"])
def test_so_em_copia(nome, tmp_path):
    (tmp_path / nome).mkdir()
    with pytest.raises(SystemExit):
        r.main([str(tmp_path / nome), str(tmp_path / "saida")])
