import random
from .board import Board, S, O

TINGKAT_KESULITAN = ("easy", "medium", "hard", "expert")
PELUANG_SERANG_EASY = 30
PELUANG_HINDAR_MEDIUM = 75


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


def _daftar_sel_kosong(papan):
    return [
        (r, c)
        for r in range(len(papan))
        for c in range(len(papan[r]))
        if papan[r][c] == " "
    ]


def _cari_kandidat_sos(papan, sel_kosong):
    kandidat = []
    for r, c in sel_kosong:
        for emoji in (S, O):
            skor = hitung_sos(papan, r, c, emoji)
            if skor > 0:
                kandidat.append((r, c, emoji, skor))
    return kandidat


def _pilih_terbaik(pasangan_nilai_langkah):
    nilai_maks = max(nilai for nilai, _ in pasangan_nilai_langkah)
    terbaik = [langkah for nilai, langkah in pasangan_nilai_langkah if nilai == nilai_maks]
    return random.choice(terbaik)


def _jarak_ke_pusat(papan, r, c):
    pusat = (len(papan) - 1) / 2.0
    return abs(r - pusat) + abs(c - pusat)


def _hitung_ancaman_lawan_lokal(papan, r, c, emoji):
    """Menghitung peluang SOS baru untuk lawan akibat menaruh (r, c, emoji)."""
    sel_terdampak = {
        (r + langkah * dr, c + langkah * dc)
        for dr, dc in Board.UJUNG
        for langkah in (1, 2)
        if _in_bounds(papan, r + langkah * dr, c + langkah * dc)
        and papan[r + langkah * dr][c + langkah * dc] == " "
    }
    if not sel_terdampak:
        return 0, 0

    skor_sebelum = {
        (nr, nc, e_lawan): hitung_sos(papan, nr, nc, e_lawan)
        for nr, nc in sel_terdampak
        for e_lawan in (S, O)
    }

    ancaman_maks = 0
    total_peluang = 0
    papan[r][c] = emoji
    try:
        for (nr, nc, e_lawan), sebelum in skor_sebelum.items():
            selisih = hitung_sos(papan, nr, nc, e_lawan) - sebelum
            if selisih > 0:
                total_peluang += 1
                if selisih > ancaman_maks:
                    ancaman_maks = selisih
    finally:
        papan[r][c] = " "

    return ancaman_maks, total_peluang


def _simulasi_rantai_sos(papan_awal, batas_langkah=6):
    """Simulasi kombo SOS beruntun secara greedy dan mengembalikan total skor + papan akhir."""
    papan_sim = [baris[:] for baris in papan_awal]
    total_skor = 0

    for _ in range(batas_langkah):
        sel_kosong = _daftar_sel_kosong(papan_sim)
        kandidat = _cari_kandidat_sos(papan_sim, sel_kosong)
        if not kandidat:
            break

        r, c, emoji, skor = max(kandidat, key=lambda item: item[3])
        papan_sim[r][c] = emoji
        total_skor += skor

    return total_skor, papan_sim


def _evaluasi_langkah_expert(papan, r, c, emoji):
    """Evaluasi nilai bersih langkah dengan lookahead kombo CPU vs balasan rantai lawan."""
    skor_cpu_langsung = hitung_sos(papan, r, c, emoji)

    if skor_cpu_langsung > 0:
        papan_setelah = [baris[:] for baris in papan]
        papan_setelah[r][c] = emoji
        kombo_lanjutan, papan_setelah_kombo = _simulasi_rantai_sos(papan_setelah, batas_langkah=5)
        total_cpu = skor_cpu_langsung + kombo_lanjutan
        balasan_lawan, _ = _simulasi_rantai_sos(papan_setelah_kombo, batas_langkah=6)
        return (total_cpu - balasan_lawan, total_cpu, -_jarak_ke_pusat(papan, r, c))

    ancaman_maks, total_peluang = _hitung_ancaman_lawan_lokal(papan, r, c, emoji)
    if ancaman_maks == 0:
        balasan_lawan = 0
    else:
        papan_setelah = [baris[:] for baris in papan]
        papan_setelah[r][c] = emoji
        balasan_lawan, _ = _simulasi_rantai_sos(papan_setelah, batas_langkah=6)

    return (-balasan_lawan, -ancaman_maks, -total_peluang, -_jarak_ke_pusat(papan, r, c))


def pilih_langkah_cpu_easy(papan):
    """Tingkat Easy: bergerak acak dan sesekali (30%) mengambil peluang SOS."""
    sel_kosong = _daftar_sel_kosong(papan)
    if not sel_kosong:
        return None

    if random.randint(1, 100) <= PELUANG_SERANG_EASY:
        kandidat_sos = _cari_kandidat_sos(papan, sel_kosong)
        if kandidat_sos:
            return random.choice(kandidat_sos)

    r, c = random.choice(sel_kosong)
    emoji = random.choice((S, O))
    return r, c, emoji, hitung_sos(papan, r, c, emoji)


def pilih_langkah_cpu_medium(papan):
    """Tingkat Medium: selalu ambil SOS terbaik jika ada, dan sering menghindari umpan SOS."""
    sel_kosong = _daftar_sel_kosong(papan)
    if not sel_kosong:
        return None

    kandidat_sos = _cari_kandidat_sos(papan, sel_kosong)
    if kandidat_sos:
        return _pilih_terbaik([(k[3], k) for k in kandidat_sos])

    if random.randint(1, 100) <= PELUANG_HINDAR_MEDIUM:
        langkah_aman = [
            (r, c, emoji, 0)
            for r, c in sel_kosong
            for emoji in (S, O)
            if _hitung_ancaman_lawan_lokal(papan, r, c, emoji)[0] == 0
        ]
        if langkah_aman:
            return random.choice(langkah_aman)

    r, c = random.choice(sel_kosong)
    emoji = random.choice((S, O))
    return r, c, emoji, 0


def pilih_langkah_cpu_hard(papan):
    """Tingkat Hard: selalu ambil SOS terbanyak dan meminimalkan peluang SOS untuk lawan."""
    sel_kosong = _daftar_sel_kosong(papan)
    if not sel_kosong:
        return None

    kandidat_sos = _cari_kandidat_sos(papan, sel_kosong)
    if kandidat_sos:
        return _pilih_terbaik([(k[3], k) for k in kandidat_sos])

    kandidat_defensif = []
    for r, c in sel_kosong:
        for emoji in (S, O):
            ancaman_maks, total_peluang = _hitung_ancaman_lawan_lokal(papan, r, c, emoji)
            nilai = (-ancaman_maks, -total_peluang, -_jarak_ke_pusat(papan, r, c))
            kandidat_defensif.append((nilai, (r, c, emoji, 0)))

    return _pilih_terbaik(kandidat_defensif)


def pilih_langkah_cpu_expert(papan):
    """Tingkat Expert: lookahead rantai SOS (combo) dan antisipasi serangan balik lawan."""
    sel_kosong = _daftar_sel_kosong(papan)
    if not sel_kosong:
        return None

    kandidat_sos = _cari_kandidat_sos(papan, sel_kosong)
    if kandidat_sos:
        kandidat = [
            (_evaluasi_langkah_expert(papan, r, c, emoji), (r, c, emoji, skor))
            for r, c, emoji, skor in kandidat_sos
        ]
        return _pilih_terbaik(kandidat)

    kandidat = [
        (_evaluasi_langkah_expert(papan, r, c, emoji), (r, c, emoji, 0))
        for r, c in sel_kosong
        for emoji in (S, O)
    ]
    return _pilih_terbaik(kandidat)


def pilih_langkah_cpu(papan, tingkat="easy"):
    """Memilih langkah CPU sesuai tingkat kesulitan: easy, medium, hard, atau expert."""
    level = str(tingkat).strip().lower()
    pemetaan_level = {
        "easy": pilih_langkah_cpu_easy,
        "medium": pilih_langkah_cpu_medium,
        "hard": pilih_langkah_cpu_hard,
        "expert": pilih_langkah_cpu_expert,
    }
    if level not in pemetaan_level:
        raise ValueError(
            f"Tingkat kesulitan tidak valid: {tingkat!r}. "
            f"Pilihan: {list(TINGKAT_KESULITAN)}"
        )
    return pemetaan_level[level](papan)
