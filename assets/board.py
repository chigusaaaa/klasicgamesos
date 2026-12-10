BOARD_SIZES = {
    "3x3": 3,
    "5x5": 5,
    "7x7": 7,
    "12x12": 12
}
DEFAULT_SIZE = 0

S = "𝐒"
O = "⭕"

class Board:
    # Arah garis lewat tengah (dipakai kalau sel yang ditaruh = O)
    TENGAH = [(0, 1), (1, 0), (1, 1), (1, -1)]
    # Semua arah dari ujung (dipakai kalau sel yang ditaruh = S)
    
    UJUNG = [(-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (1, 1), (-1, 1), (1, -1)]

    def __init__(self, size=DEFAULT_SIZE):
        if size not in BOARD_SIZES.values():
            raise ValueError(
                f"Ukuran papan tidak valid: {size}. "
                f"Pilihan: {list(BOARD_SIZES.values())}"
            )
        self.size = size
        self.grid = [[" "] * size for _ in range(size)]

    def in_bounds(self, r, c):
        return 0 <= r < self.size and 0 <= c < self.size

    def is_full(self):
        return all(cell != " " for row in self.grid for cell in row)

    def count_sos(self, r, c):
        """Hitung berapa pola S-O-S yang kebentuk gara-gara sel (r, c) barusan diisi."""
        s = self.grid[r][c]
        count = 0

        if s == O:
            # O di tengah: kedua sisinya harus S
            for dr, dc in self.TENGAH:
                a, b = (r - dr, c - dc), (r + dr, c + dc)
                if self.in_bounds(*a) and self.in_bounds(*b):
                    if self.grid[a[0]][a[1]] == S and self.grid[b[0]][b[1]] == S:
                        count += 1

        elif s == S:
            # S di ujung: tetangga = O, setelahnya = S
            for dr, dc in self.UJUNG:
                a, b = (r + dr, c + dc), (r + 2 * dr, c + 2 * dc)
                if self.in_bounds(*a) and self.in_bounds(*b):
                    if self.grid[a[0]][a[1]] == O and self.grid[b[0]][b[1]] == S:
                        count += 1

        return count

    # alias biar kode lama yang manggil count_line nggak error
    count_line = count_sos

    def place(self, r, c, symbol):
        """Taruh simbol, return jumlah SOS yang kebentuk."""
        if not self.in_bounds(r, c):
            raise ValueError("Di luar papan")
        if self.grid[r][c] != " ":
            raise ValueError("Sel sudah terisi")
        self.grid[r][c] = symbol
        return self.count_sos(r, c)

    def render(self):
        tampil = {S: "S", O: "O", " ": "·"}
        lines = ["    " + "   ".join(str(i) for i in range(self.size))]
        for i, row in enumerate(self.grid):
            lines.append(f"{i}   " + "   ".join(tampil.get(c, c) for c in row))
        return "\n".join(lines)