from funcao import voz

BG1 = 200000

class SomPara:
    def __init__(self, values_, get_map):
        self.values_ = values_
        self._get_map = get_map
    def get(self, k, default=-1):
        return self._get_map.get(k, default)

# Caso comum: ref + BG1 está em som_para.values_
sons_de = ["FEMALE8C", "MALE1C"]
som_para = SomPara(values_=[200001, 200002], get_map={"FEMALE8C": 200001, "MALE1C": 200002})
assert voz(1, sons_de, som_para) == 200001

# Limite: ref + BG1 exatamente no values_ (valor exato)
som_para2 = SomPara(values_=[200000], get_map={"FEMALE8C": 300000})
assert voz(0, sons_de, som_para2) == 200000

# Um a menos no limite do primeiro if (199999 não está, 200000 está)
som_para3 = SomPara(values_=[199999], get_map={"FEMALE8C": 300000})
assert voz(0, sons_de, som_para3) == 300000

# Um a mais no limite do primeiro if
som_para4 = SomPara(values_=[200001], get_map={"FEMALE8C": 300000})
assert voz(1, sons_de, som_para4) == 200001

# ref < len(sons_de), som existe e está em som_para.get
som_para5 = SomPara(values_=[], get_map={"FEMALE8C": 300000})
assert voz(0, sons_de, som_para5) == 300000

# ref < len(sons_de), som existe mas NÃO está em som_para.get -> -1
som_para6 = SomPara(values_=[], get_map={})
assert voz(0, sons_de, som_para6) == -1

# ref < len(sons_de), som é string vazia -> -1
sons_vazio = ["", "MALE1C"]
som_para7 = SomPara(values_=[], get_map={"MALE1C": 200002})
assert voz(0, sons_vazio, som_para7) == -1

# ref == len(sons_de) (limite) -> som = "" -> -1
som_para8 = SomPara(values_=[], get_map={"FEMALE8C": 200001})
assert voz(2, sons_de, som_para8) == -1

# ref > len(sons_de) -> som = "" -> -1
assert voz(5, sons_de, som_para8) == -1

# Lista vazia sons_de -> ref >= 0 sempre >= len -> -1
assert voz(0, [], som_para8) == -1

print("CERTO")
