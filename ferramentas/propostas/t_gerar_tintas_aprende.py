from funcao import aprende

class MockIcon:
    def __init__(self, frames_data):
        self.frames_data = frames_data
    def __len__(self):
        return len(self.frames_data)
    def __getitem__(self, q):
        class Frame:
            def __init__(self, data):
                self.data = data
            def get_flattened_data(self):
                return self.data
        return Frame(self.frames_data[q])

pal = [
    [[0,0,0] for _ in range(12)],
    [[255,255,255] for _ in range(12)],
]

icones_comum = [
    MockIcon([[(100,100,100,255), (200,200,200,255)]]),
    MockIcon([[(200,100,100,255), (100,200,200,255)]]),
]
assert aprende(pal, icones_comum) == [{0: 0, 1: 0}]

icones_vazio = []
try:
    aprende(pal, icones_vazio)
except IndexError:
    pass
else:
    assert False, "esperava IndexError com icones vazio"

icones_lista_vazia = [MockIcon([])]
assert aprende(pal, icones_lista_vazia) == []

icones_alpha_zero = [
    MockIcon([[(100,100,100,0), (200,200,200,255)]]),
    MockIcon([[(110,110,110,255), (260,260,260,255)]]),
]
assert aprende(pal, icones_alpha_zero) == [{1: 0}]

icones_diff_exato_60 = [
    MockIcon([[(100,100,100,255)]]),
    MockIcon([[(160,100,100,255)]]),
]
assert aprende(pal, icones_diff_exato_60) == [{0: 0}]

icones_diff_59 = [
    MockIcon([[(100,100,100,255)]]),
    MockIcon([[(159,100,100,255)]]),
]
assert aprende(pal, icones_diff_59) == [{}]

icones_diff_61 = [
    MockIcon([[(100,100,100,255)]]),
    MockIcon([[(161,100,100,255)]]),
]
assert aprende(pal, icones_diff_61) == [{0: 0}]

icones_multi_quadros = [
    MockIcon([[(100,100,100,255)], [(50,50,50,255)]]),
    MockIcon([[(160,100,100,255)], [(110,50,50,255)]]),
]
assert aprende(pal, icones_multi_quadros) == [{0: 0}, {0: 0}]

icones_multi_pixels = [
    MockIcon([[(100,100,100,255), (200,200,200,255), (50,50,50,255)]]),
    MockIcon([[(160,100,100,255), (100,200,200,255), (110,50,50,255)]]),
]
assert aprende(pal, icones_multi_pixels) == [{0: 0, 1: 0, 2: 0}]

print("CERTO")
