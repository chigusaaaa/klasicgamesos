import random

S = "❌"
O = "⭕"
PLAYER = S  # alias lama, biar import di board.py nggak error

ARAH_8 = [(-1, 0), (1, 0), (0, -1), (0, 1),
          (-1, -1), (1, 1), (-1, 1), (1, -1)]
PASANGAN_ARAH = [((-1, 0), (1, 0)), ((0, -1), (0, 1)),
                 ((-1, -1), (1, 1)), ((-1, 1), (1, -1))]


def hitung_sos(papan, baris, kolom, huruf):
    """Hitung berapa SOS yang terbentuk kalau 'huruf' ditaruh di (baris, kolom)."""
    ukuran = len(papan)
    papan[baris][kolom] = huruf
    jumlah = 0

    def valid(r, c):
        return 0 <= r < ukuran and 0 <= c < ukuran

    if huruf == S:
        # S di ujung: S-O-S ke segala arah
        for dr, dc in ARAH_8:
            r1, c1 = baris + dr, kolom + dc
            r2, c2 = baris + 2 * dr, kolom + 2 * dc
            if valid(r1, c1) and valid(r2, c2):
                if papan[r1][c1] == O and papan[r2][c2] == S:
                    jumlah += 1
    else:
        # O di tengah: dua sisi harus S
        for (dr1, dc1), (dr2, dc2) in PASANGAN_ARAH:
            r1, c1 = baris + dr1, kolom + dc1
            r2, c2 = baris + dr2, kolom + dc2
            if valid(r1, c1) and valid(r2, c2):
                if papan[r1][c1] == S and papan[r2][c2] == S:
                    jumlah += 1

    papan[baris][kolom] = " "
    return jumlah


def _ada_peluang(papan, sel_kosong):
    """Cek apakah masih ada langkah yang bisa nyetak SOS."""
    for r, c in sel_kosong:
        if papan[r][c] != " ":
            continue
        for huruf in (S, O):
            if hitung_sos(papan, r, c, huruf) > 0:
                return True
    return False


def pilih_langkah_cpu(papan):
    ukuran = len(papan)
    sel_kosong = [(r, c) for r in range(ukuran) for c in range(ukuran)
                  if papan[r][c] == " "]

    if not sel_kosong:
        return None

    # Prioritas 1: ATTACK, ambil langkah dengan poin terbanyak
    terbaik = None
    for r, c in sel_kosong:
        for huruf in (S, O):
            poin = hitung_sos(papan, r, c, huruf)
            if poin > 0 and (terbaik is None or poin > terbaik[3]):
                terbaik = (r, c, huruf, poin)
    if terbaik:
        return terbaik

    # Prioritas 2: DEFENSE, langkah aman, hurufnya dipilih acak dulu
    aman = {S: [], O: []}
    for r, c in sel_kosong:
        for huruf in (S, O):
            papan[r][c] = huruf
            if not _ada_peluang(papan, sel_kosong):
                aman[huruf].append((r, c))
            papan[r][c] = " "

    huruf_tersedia = [h for h in (S, O) if aman[h]]
    if huruf_tersedia:
        huruf = random.choice(huruf_tersedia)
        r, c = random.choice(aman[huruf])
        return r, c, huruf, 0

    # Prioritas 3: semua langkah berbahaya, random
    r, c = random.choice(sel_kosong)
    return r, c, random.choice((S, O)), 0