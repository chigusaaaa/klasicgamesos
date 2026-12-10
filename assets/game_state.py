from .board import DEFAULT_SIZE


class GameState:
    PEMAIN = ["Player", "CPU"]

    def __init__(
        self,
        ukuran_papan=DEFAULT_SIZE,
        giliran=0,
        skor_player=0,
        skor_cpu=0,
        status="berlangsung",
        jumlah_langkah=0,
        pemenang="",
    ):
        self.ukuran_papan = ukuran_papan
        self.giliran = giliran
        self.skor_player = skor_player
        self.skor_cpu = skor_cpu
        self.status = status
        self.jumlah_langkah = jumlah_langkah
        self.pemenang = pemenang

    def proses_giliran(self, jumlah_sos):
        if self.status != "berlangsung":
            print(self.status)
            return self.status

        if self.giliran == 0:
            self.skor_player += jumlah_sos
        else:
            self.skor_cpu += jumlah_sos

        self.jumlah_langkah += 1

        # Jika papan sudah penuh, tentukan pemenang
        if self.jumlah_langkah >= self.ukuran_papan * self.ukuran_papan:
            self.status = "selesai"
            if self.skor_player > self.skor_cpu:
                self.pemenang = "Player"
            elif self.skor_cpu > self.skor_player:
                self.pemenang = "CPU"
            else:
                self.pemenang = "Seri"
            print(self.status)
            return self.status

        # Jika tidak mendapat SOS, ganti giliran
        if jumlah_sos == 0:
            self.giliran = 1 if self.giliran == 0 else 0

        print(self.status)
        return self.status

    def ambil_status(self):
        return {
            "giliran": self.PEMAIN[self.giliran],
            "giliran_idx": self.giliran,
            "skor_player": self.skor_player,
            "skor_cpu": self.skor_cpu,
            "jumlah_langkah": self.jumlah_langkah,
            "status": self.status,
            "pemenang": self.pemenang,
            "ukuran_papan": self.ukuran_papan,
        }

    def reset_game(self, ukuran_papan=None):
        if ukuran_papan is not None:
            self.ukuran_papan = ukuran_papan
        self.giliran = 0
        self.skor_player = 0
        self.skor_cpu = 0
        self.jumlah_langkah = 0
        self.status = "berlangsung"
        self.pemenang = ""
        print(self.status)
        return self.status

    def to_dict(self):
        """Ubah objek ke dict agar bisa disimpan di request.session."""
        return {
            "ukuran_papan": self.ukuran_papan,
            "giliran": self.giliran,
            "skor_player": self.skor_player,
            "skor_cpu": self.skor_cpu,
            "status": self.status,
            "jumlah_langkah": self.jumlah_langkah,
            "pemenang": self.pemenang,
        }