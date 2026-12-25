"""O nome da aparencia no ANIMATE.IDS (P107): legivel, sem acento, sem repetir."""
import gerar_aparencias as g


def test_simbolos():
    lista = [dict(id=0x5600, nome="Guerreiro humano, clássico do BG1"), dict(id=0x5601, nome="Guerreiro humano, clássico do BG1"), dict(id=0x6100, nome="Fora")]
    s = g.simbolos(lista, {0x5601: "", 0x5600: "", 0x7E10: "", 0x5999: ""})
    assert s == {0x5600: "UV_GUERREIRO_HUMANO_CLASSICO_DO_BG1", 0x5601: "UV_GUERREIRO_HUMANO_CLASSICO_DO_BG1_5601", 0x5999: "UV_APARENCIA_5999", 0x7E10: "UV_LOBISOMEM_FEMEA"}
