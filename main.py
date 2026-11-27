import sys, os
import hashlib
import hmac

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "game_engine"))

import board
import game_state as gs
import cpu_move

# Kunci rahasia untuk mengacak kode lisensi (bisa kamu ganti bebas)
SECRET_SALT = b"SOS_PLUS_RAHASIA_2026"
LICENSE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".license")


def make_key(name: str) -> str:
    """Membuat kode lisensi unik berdasarkan nama pembeli."""
    clean_name = name.strip().lower().encode("utf-8")
    digest = hmac.new(SECRET_SALT, clean_name, hashlib.sha256).hexdigest().upper()
    # Format output contoh: SOS-4A1B-9C2D-8E3F
    return f"SOS-{digest[:4]}-{digest[4:8]}-{digest[8:12]}"


def verifikasi_lisensi():
    """Mengecek apakah user sudah mengaktifkan lisensi sebelum bermain."""
    # 1. Cek apakah sudah ada file lisensi yang tersimpan dan valid
    if os.path.exists(LICENSE_FILE):
        try:
            with open(LICENSE_FILE, "r", encoding="utf-8") as f:
                lines = [line.strip() for line in f.readlines()]
                if len(lines) >= 2:
                    saved_name, saved_key = lines[0], lines[1]
                    if hmac.compare_digest(saved_key, make_key(saved_name)):
                        print(f"Lisensi aktif untuk: {saved_name}")
                        return True
        except Exception:
            pass

    # 2. Jika belum ada lisensi, tahan user di layar aktivasi
    print("==========================================")
    print("         🔒 AKTIVASI SOS PLUS 🔒          ")
    print("==========================================")
    print("Game ini berbayar. Silakan lakukan pembayaran")
    print("untuk mendapatkan Kode Lisensi permainan.\n")

    nama = input("Masukkan Nama Pembeli : ").strip()
    kode = input("Masukkan Kode Lisensi : ").strip().upper()

    if not nama or not kode:
        print("\n[!] Nama dan kode tidak boleh kosong.")
        sys.exit(1)

    # Cocokkan kode yang diinput dengan hasil make_key(nama)
    if hmac.compare_digest(kode, make_key(nama)):
        try:
            with open(LICENSE_FILE, "w", encoding="utf-8") as f:
                f.write(f"{nama}\n{kode}\n")
        except Exception:
            pass
        print("\n[+] Aktivasi berhasil! Selamat bermain.")
        return True
    else:
        print("\n[!] Kode lisensi tidak valid! Silakan hubungi penjual.")
        sys.exit(1)


def baca_langkah(b):
    """Baca langkah player: baris, kolom, dan huruf (S atau O)."""
    while True:
        teks = input("Langkah kamu (baris kolom huruf, contoh: 0 1 S): ").split()
        if len(teks) != 3 or not teks[0].isdigit() or not teks[1].isdigit():
            print("Format salah. Contoh: 0 1 S  (huruf: S atau O)")
            continue

        huruf = teks[2].upper()
        if huruf not in ("S", "O"):
            print("Huruf harus S atau O.")
            continue

        r, c = int(teks[0]), int(teks[1])
        if not b.in_bounds(r, c):
            print("Di luar papan.")
            continue
        if b.grid[r][c] != " ":
            print("Sel sudah terisi.")
            continue

        emoji = cpu_move.S if huruf == "S" else cpu_move.O
        return r, c, emoji


def nama_huruf(emoji):
    return "S" if emoji == cpu_move.S else "O"


def main():
    # Panggil pengecekan lisensi sebelum game dimulai
    verifikasi_lisensi()

    gs.reset_game()
    b = board.Board(gs.ukuran_papan)

    while gs.status == "berlangsung":
        s = gs.ambil_status()
        print()
        print(b.render())
        print("Keterangan: 𝐒 = S, ⭕ = O")
        print(f"Skor: Player {s['skor_player']} - {s['skor_cpu']} CPU | Giliran: {s['giliran']}")

        if gs.giliran == 0:
            r, c, emoji = baca_langkah(b)
            poin = b.place(r, c, emoji)
            print(f"Kamu taruh {nama_huruf(emoji)} di {r} {c}")
        else:
            langkah = cpu_move.pilih_langkah_cpu(b.grid)
            if langkah is None:
                break
            r, c, emoji, _ = langkah
            poin = b.place(r, c, emoji)
            print(f"CPU taruh {nama_huruf(emoji)} di {r} {c}")

        if poin > 0:
            print(f"+{poin} poin! Jalan lagi.")
        gs.proses_giliran(poin)

    s = gs.ambil_status()
    print()
    print(b.render())
    print(f"SELESAI. Player {s['skor_player']} - {s['skor_cpu']} CPU")
    print("Hasil:", "Seri" if s["pemenang"] == "Seri" else f"{s['pemenang']} menang")


if __name__ == "__main__":
    main()