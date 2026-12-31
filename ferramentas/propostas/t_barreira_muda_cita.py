from funcao import cita

# tipo "eff" - caso comum: 56 bytes (0x38) com efeito e string citada
b_eff = bytes([0]*0x10) + b'{\x00\x00\x00' + bytes([0]*0x1C) + b"FIREBALL\0" + bytes([0]*0x10)
assert cita(b_eff, "eff") == [(123, "fireball")]

# tipo "eff" - limite exato: 56 bytes (0x38)
b_eff_min = bytes([0]*0x10) + b'\xc8\x01\x00\x00' + bytes([0]*0x1C) + b"ICE\0\0\0\0\0" + bytes([0]*0x10)
assert cita(b_eff_min, "eff") == [(456, "ice")]

# tipo "eff" - um a menos: 55 bytes (0x37) -> lista vazia
b_eff_curto = bytes([0]*0x37)
assert cita(b_eff_curto, "eff") == []

# tipo "eff" - um a mais: 57 bytes (0x39) -> funciona
b_eff_longo = bytes([0]*0x10) + b'\x15\x03\x00\x00' + bytes([0]*0x1C) + b"LIGHT\0\0\0" + bytes([0]*0x11)
assert cita(b_eff_longo, "eff") == [(789, "light")]

# tipo "eff" - string com null no meio
b_eff_null = bytes([0]*0x10) + b'\xe7\x03\x00\x00' + bytes([0]*0x1C) + b"AB\0CD\0\0\0" + bytes([0]*0x10)
assert cita(b_eff_null, "eff") == [(999, "ab")]

# tipo "eff" - pega index [1] do unpack (mutacao): offset 16 e 20 com valores diferentes
b_eff_idx1 = bytearray(73)
b_eff_idx1[16:20] = b'{\x00\x00\x00'
b_eff_idx1[20:24] = b'\x02\x00\x00\x00'
b_eff_idx1[48:56] = b"FIREBALL"
assert cita(bytes(b_eff_idx1), "eff") == [(123, "fireball")]

# tipo "eff" - offset 17 em vez de 16 (mutacao): le bytes 17-20
b_eff_off17 = bytearray(73)
b_eff_off17[16:20] = b'{\x00\x00\x00'
b_eff_off17[20:24] = b'\x02\x00\x00\x00'
b_eff_off17[48:56] = b"FIREBALL"
assert cita(bytes(b_eff_off17), "eff") == [(123, "fireball")]

# tipo "eff" - slice 49:56 em vez de 48:56 (mutacao): pula primeiro char
b_eff_sl49 = bytearray(73)
b_eff_sl49[16:20] = b'{\x00\x00\x00'
b_eff_sl49[48:56] = b"FIREBALL"
assert cita(bytes(b_eff_sl49), "eff") == [(123, "fireball")]

# tipo "eff" - slice 48:57 em vez de 48:56 (mutacao): inclui null
b_eff_sl57 = bytearray(73)
b_eff_sl57[16:20] = b'{\x00\x00\x00'
b_eff_sl57[48:57] = b"FIREBALL\0"
assert cita(bytes(b_eff_sl57), "eff") == [(123, "fireball")]

# tipo "eff" - split[1] em vez de split[0] (mutacao): string com null no slice de 8 bytes
b_eff_split1 = bytearray(73)
b_eff_split1[16:20] = b'{\x00\x00\x00'
b_eff_split1[48:56] = b"FIRE\0BAL"
assert cita(bytes(b_eff_split1), "eff") == [(123, "fire")]

# tipo "eff" - tipo != 'eff' (mutacao): testa com tipo='spl' para pegar a inversao
b_eff_tipo = bytes([0]*0x10) + b'{\x00\x00\x00' + bytes([0]*0x1C) + b"FIREBALL\0" + bytes([0]*0x10)
assert cita(b_eff_tipo, "spl") == []

# tipo "spl"/"itm" - caso comum: 2 entradas
entries = b'd\x00' + bytes([0]*18) + b"SPELL1\0\0" + bytes([0]*20) + b'e\x00' + bytes([0]*18) + b"SPELL2\0\0" + bytes([0]*20)
b_spl = bytes([0]*0x6A) + b'n\x00\x00\x00' + entries + bytes([0]*44)
assert cita(b_spl, "spl") == [(100, "spell1"), (101, "spell2")]

# tipo "spl"/"itm" - limite exato: 114 bytes (0x72) -> lista vazia
b_spl_min = bytes([0]*0x6A) + b'n\x00\x00\x00' + bytes([0]*4)
assert cita(b_spl_min, "spl") == []

# tipo "spl"/"itm" - um a menos: 113 bytes (0x71) -> lista vazia
b_spl_curto = bytes([0]*0x71)
assert cita(b_spl_curto, "spl") == []

# tipo "spl"/"itm" - len = 114 (mutacao len <= 114 ou len < 115): loop roda uma vez
# offset=20, buffer=114 -> range(20, 67, 48) = [20] (uma iteracao)
b_spl_len114 = bytearray(114)
b_spl_len114[20:22] = b'\x01\x00'
b_spl_len114[40:48] = b"TEST\0\0\0\0"
b_spl_len114[106:110] = b'\x14\x00\x00\x00'
assert cita(bytes(b_spl_len114), "spl") == [(1, "test")]

# tipo "spl"/"itm" - count=0 (offset aponta para fim, range vazio)
b_spl_zero = bytes([0]*0x6A) + b'\x00\x01\x00\x00' + bytes([0]*150)
assert cita(b_spl_zero, "spl") == []

# tipo "spl"/"itm" - uma entrada so (buffer 205: range(110, 158, 48) = [110])
b_spl_um = bytes([0]*0x6A) + b'n\x00\x00\x00' + b'\xc8\x00' + bytes([0]*18) + b"ONLY\0\0\0\0" + bytes([0]*20) + bytes([0]*47)
assert cita(b_spl_um, "spl") == [(200, "only")]

# tipo "spl"/"itm" - string com null no meio (buffer 205)
b_spl_null = bytes([0]*0x6A) + b'n\x00\x00\x00' + b',\x01' + bytes([0]*18) + b"HI\0THERE\0" + bytes([0]*20) + bytes([0]*46)
assert cita(b_spl_null, "spl") == [(300, "hi")]

# tipo "spl"/"itm" - offset aponta alem do buffer (loop nao roda)
b_spl_fora = bytes([0]*0x6A) + b'\x00\x10\x00\x00' + bytes([0]*100)
assert cita(b_spl_fora, "spl") == []

# tipo "spl"/"itm" - limite do range: len(b) - 47 (buffer 205)
b_spl_limite = bytes([0]*0x6A) + b'n\x00\x00\x00' + b'\x90\x01' + bytes([0]*18) + b"EDGE\0\0\0\0" + bytes([0]*20) + bytes([0]*47)
assert cita(b_spl_limite, "spl") == [(400, "edge")]

# tipo "spl"/"itm" - pega index [1] do unpack (mutacao): buffer 205
b_spl_idx1 = bytearray(205)
b_spl_idx1[106:110] = b'n\x00\x00\x00'
b_spl_idx1[110:112] = b'\x01\x00'
b_spl_idx1[130:138] = b"TEST\0\0\0\0"
assert cita(bytes(b_spl_idx1), "spl") == [(1, "test")]

# tipo "spl"/"itm" - offset 107 em vez de 106 (mutacao): buffer 205
# Normal le offset de 106-109 (110), mutante le de 107-110 (0x00000001 = 1)
b_spl_off107 = bytearray(205)
b_spl_off107[106:110] = b'n\x00\x00\x00'
b_spl_off107[110:112] = b'\x01\x00'
b_spl_off107[130:138] = b"TEST\0\0\0\0"
assert cita(bytes(b_spl_off107), "spl") == [(1, "test")]

# tipo "spl"/"itm" - slice o-20:o+28 em vez de o+20:o+28 (mutacao): buffer 205
b_spl_sl_m20 = bytearray(205)
b_spl_sl_m20[106:110] = b'n\x00\x00\x00'
b_spl_sl_m20[110:112] = b'\x01\x00'
b_spl_sl_m20[90:98] = b"TEST\0\0\0\0"
b_spl_sl_m20[130:138] = b"WRONG\0\0\0"
assert cita(bytes(b_spl_sl_m20), "spl") == [(1, "wrong")]

# tipo "spl"/"itm" - slice o+20:o-28 em vez de o+20:o+28 (mutacao): buffer 205
b_spl_sl_inv = bytearray(205)
b_spl_sl_inv[106:110] = b'n\x00\x00\x00'
b_spl_sl_inv[110:112] = b'\x01\x00'
b_spl_sl_inv[130:138] = b"TEST\0\0\0\0"
assert cita(bytes(b_spl_sl_inv), "spl") == [(1, "test")]

# tipo "spl"/"itm" - unpack offset 21 em vez de 20 (mutacao): buffer 205
# Normal le 130:138, mutante le 131:139. Overlap faz normal ler 'wtest'
b_spl_unpk21 = bytearray(205)
b_spl_unpk21[106:110] = b'n\x00\x00\x00'
b_spl_unpk21[110:112] = b'\x01\x00'
b_spl_unpk21[130] = ord('w')
b_spl_unpk21[131:139] = b"TEST\0\0\0\0"
assert cita(bytes(b_spl_unpk21), "spl") == [(1, "wtest")]

# tipo "spl"/"itm" - slice o+20:o+29 em vez de o+20:o+28 (mutacao): buffer 205
# Extra byte nao muda split[0] se null ja esta nos primeiros 8 bytes
b_spl_sl29 = bytearray(205)
b_spl_sl29[106:110] = b'n\x00\x00\x00'
b_spl_sl29[110:112] = b'\x01\x00'
b_spl_sl29[130:138] = b"TEST\0\0\0\0"
assert cita(bytes(b_spl_sl29), "spl") == [(1, "test")]

print("CERTO")
