from funcao import do_dialogo

# Helper bytes (little-endian)
N1 = b"\x01\x00\x00\x00"
N2 = b"\x02\x00\x00\x00"
N3 = b"\x03\x00\x00\x00"
O18 = b"\x18\x00\x00\x00"
O30 = b"\x30\x00\x00\x00"
O40 = b"\x40\x00\x00\x00"
F0 = b"\x00\x00\x00\x00"
F10 = b"\x10\x00\x00\x00"
F30 = b"\x30\x00\x00\x00"
F50 = b"\x50\x00\x00\x00"
FFF = b"\xff\xff\xff\xff"
V100 = b"\x64\x00\x00\x00"
V200 = b"\xc8\x00\x00\x00"
V42 = b"\x2a\x00\x00\x00"
V77 = b"\x4d\x00\x00\x00"
V55 = b"\x37\x00\x00\x00"
V88 = b"\x58\x00\x00\x00"
V1 = b"\x01\x00\x00\x00"
V2 = b"\x02\x00\x00\x00"
V3 = b"\x03\x00\x00\x00"
V999 = b"\xe7\x03\x00\x00"
VN5 = b"\xfb\xff\xff\xff"
V10 = b"\x0a\x00\x00\x00"
V99 = b"\x63\x00\x00\x00"
PAD4 = b"\x00\x00\x00\x00"
PAD20 = b"\x00" * 20
ENTRY10 = F10 + PAD4 + V100 + PAD20
ENTRY200 = F30 + PAD4 + V200 + PAD20
ENTRY0 = F0 + PAD4 + V999 + PAD20
ENTRY42 = F10 + PAD4 + V42 + PAD20
ENTRY77 = FFF + PAD4 + V77 + PAD20
ENTRY55 = F10 + PAD4 + V55 + PAD20
ENTRY88 = F10 + PAD4 + V88 + PAD20
ENTRY1 = F10 + PAD4 + V1 + PAD20
ENTRY2 = F0 + PAD4 + V2 + PAD20
ENTRY3 = F30 + PAD4 + V3 + PAD20
ENTRYN5 = F10 + PAD4 + VN5 + PAD20
ENTRY10B = F10 + PAD4 + V10 + PAD20
ENTRY99 = F50 + PAD4 + V99 + PAD20

# Empty bytes
assert do_dialogo(b"") == []

# Short (< 0x30)
assert do_dialogo(b"DLG ") == []

# Wrong magic
assert do_dialogo(b"XXXX" + b"\x00" * 44) == []

# Valid header, n=0, o=0x30, len=48
HDR_N0_O30 = b"DLG " + b"\x00" * 12 + N1 + O30  # wait, n=0
HDR_N0_O30 = b"DLG " + b"\x00" * 12 + b"\x00\x00\x00\x00" + O30 + b"\x00" * 24
assert do_dialogo(HDR_N0_O30) == []

# n=1, o=0x30, entry with bit 0x10 -> [100]
HDR_N1_O30 = b"DLG " + b"\x00" * 12 + N1 + O30 + b"\x00" * 24
assert do_dialogo(HDR_N1_O30 + ENTRY10) == [100]

# n=1, o=0x30, entry without bit 0x10 -> []
assert do_dialogo(HDR_N1_O30 + ENTRY0) == []

# n=1, o=0x30, flags=0xFFFFFFFF (has bit 0x10) -> [77]
assert do_dialogo(HDR_N1_O30 + ENTRY77) == [77]

# n=1, o=0x18, i+32 == len boundary -> [55]
HDR_N1_O18 = b"DLG " + b"\x00" * 12 + N1 + O18  # 24 bytes, o=24
assert do_dialogo(HDR_N1_O18 + ENTRY55) == [55]

# n=1, o=0x40, i+32 > len (truncated) -> []
HDR_N1_O40 = b"DLG " + b"\x00" * 12 + N1 + O40 + b"\x00" * 40  # len=64
# Provide only 16 bytes of entry (less than 32), so i+32=96 > len=80
assert do_dialogo(HDR_N1_O40 + ENTRY88[:16]) == []

# n=3, o=0x30, three entries: [1, 3] (middle has no bit)
HDR_N3_O30 = b"DLG " + b"\x00" * 12 + N3 + O30 + b"\x00" * 24
assert do_dialogo(HDR_N3_O30 + ENTRY1 + ENTRY2 + ENTRY3) == [1, 3]

# Negative value -> [-5]
assert do_dialogo(HDR_N1_O30 + ENTRYN5) == [-5]

# n=2 but only one full entry provided (second would be at 80, len < 80)
# HDR_N2_O30 = 24 + 24 = 48, first entry at 48-79, second at 80-111
# Provide only 80 bytes total (header 48 + first entry 32 = 80)
HDR_N2_O30 = b"DLG " + b"\x00" * 12 + N2 + O30 + b"\x00" * 24
assert do_dialogo(HDR_N2_O30 + ENTRY10B) == [10]

# flags with bit 0x10 plus other bits (0x50) -> [99]
assert do_dialogo(HDR_N1_O30 + ENTRY99) == [99]

print("CERTO")
