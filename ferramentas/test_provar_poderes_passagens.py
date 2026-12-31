"""O juiz das passagens com fichas inventadas."""
import provar_poderes_passagens as m


def ficha(i, sabe=None, vezes=1, spec=0, nivel=3):
    efs = [(187, i, 0, "", "", "UVSEIS")] * bool(i) + [(206, -1, 0, f"UVS{i}P", f"UVS{i}P", "")] * (vezes if i else 0)
    return {"efs": efs, "sabe": [f"UVS{i}H", f"UVS{i}F", "SPCL321"] if sabe is None else sabe, "nivel": nivel, "spec": spec}


def test_certo():
    assert not m.defeitos([ficha(i, spec=236 if i == 6 else 0) for i in range(1, 7)] + [ficha(0, ["SPCL211"])])


def test_dobrou_sumiu_ou_foi_para_outro():
    assert m.defeitos([ficha(1, ["UVS1H", "UVS1H", "UVS1F"])])
    assert m.defeitos([ficha(2, ["UVS2H"])])
    assert m.defeitos([ficha(3, vezes=2)]) and m.defeitos([ficha(3, vezes=0)])
    assert m.defeitos([ficha(6)]) and m.defeitos([ficha(1, spec=236)])
    assert m.defeitos([ficha(0, ["UVS4H"])])


def test_feitico_do_nivel_3_cedo_ou_tarde_demais():
    assert not m.defeitos([ficha(2, ["UVS2H"], nivel=2)]) and m.defeitos([ficha(2, nivel=2)])
