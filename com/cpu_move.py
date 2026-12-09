import random
from game_engine.board import Board, S, O

# Peluang CPU mengambil langkah SOS dalam persen (0 = acak penuh, 100 = selalu serang)
PELUANG_SERANG = 50

# Mengecek apakah koordinat (r, c) berada di dalam batas papan
def _in_bounds(papan, r, c):
    return 0 <= r < len(papan) and 0 <= c < len(papan[r])

# Menghitung jumlah pola SOS yang terbentuk jika simbol ditaruh di sel kosong (baris, kolom)
def hitung_sos(papan, baris, kolom, emoji):
    if len(papan) == 0 or not _in_bounds(papan, baris, kolom):
        return 0
    if papan[baris][kolom] != " " or emoji not in (S, O):
        return 0

    jumlah_sos = 0

    if emoji == S:
        for dr, dc in Board.UJUNG:
            r1 = baris + dr
            c1 = kolom + dc
            r2 = baris + 2 * dr
            c2 = kolom + 2 * dc
            if _in_bounds(papan, r1, c1) and _in_bounds(papan, r2, c2):
                if papan[r1][c1] == O and papan[r2][c2] == S:
                    jumlah_sos += 1

    elif emoji == O:
        for dr, dc in Board.TENGAH:
            r1 = baris - dr
            c1 = kolom - dc
            r2 = baris + dr
            c2 = kolom + dc
            if _in_bounds(papan, r1, c1) and _in_bounds(papan, r2, c2):
                if papan[r1][c1] == S and papan[r2][c2] == S:
                    jumlah_sos += 1

    return jumlah_sos

# Menentukan langkah CPU pada mode mudah (acak dan sesekali mengambil peluang SOS)
def pilih_langkah_cpu(papan):
    if len(papan) == 0:
        return None

    sel_kosong = []
    for r in range(len(papan)):
        for c in range(len(papan[r])):
            if papan[r][c] == " ":
                sel_kosong.append((r, c))

    if len(sel_kosong) == 0:
        return None

    # Mode mudah: tanpa defense, dan hanya sesekali mengambil peluang SOS
    if random.randint(1, 100) <= PELUANG_SERANG:
        kandidat_sos = []
        for r, c in sel_kosong:
            for emoji in (S, O):
                skor = hitung_sos(papan, r, c, emoji)
                if skor > 0:
                    kandidat_sos.append((r, c, emoji, skor))

        if len(kandidat_sos) > 0:
            return random.choice(kandidat_sos)

    r, c = random.choice(sel_kosong)
    emoji = random.choice((S, O))
    skor = hitung_sos(papan, r, c, emoji)
    return r, c, emoji, skor