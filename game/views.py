from django.shortcuts import render, redirect
from assets.board import Board, BOARD_SIZES, S, O
from assets.game_state import GameState
from assets.cpu_move import pilih_langkah_cpu, TINGKAT_KESULITAN


def _parse_size(raw_size, default=3):
    if not raw_size:
        return default
    raw_str = str(raw_size).strip().lower()
    if raw_str in BOARD_SIZES:
        return BOARD_SIZES[raw_str]
    try:
        val = int(raw_str)
        return val if val in BOARD_SIZES.values() else default
    except ValueError:
        return default


def _init_session(request, size=3, difficulty="easy"):
    board = Board(size=size)
    state = GameState(ukuran_papan=size)
    request.session["grid"] = board.grid
    request.session["state"] = state.to_dict()
    request.session["size"] = size
    request.session["difficulty"] = difficulty
    request.session.setdefault("selected_letter", S)


def _load_game(request):
    if "grid" not in request.session or "state" not in request.session:
        _init_session(request)

    state_data = request.session["state"]
    board = Board(size=state_data["ukuran_papan"])
    board.grid = request.session["grid"]
    state = GameState(**state_data)
    return board, state


def _save_game(request, board, state):
    request.session["grid"] = board.grid
    request.session["state"] = state.to_dict()


def landing(request):
    return render(request, "landingpage.html")


def play_game(request):
    raw_size = request.POST.get("size") or request.GET.get("size")
    raw_diff = request.POST.get("difficulty") or request.GET.get("difficulty")

    # Kalau datang dari landingpage sambil bawa pilihan size/difficulty, reset papan sesuai pilihan
    if raw_size or raw_diff:
        size = _parse_size(raw_size, default=request.session.get("size", 3))
        difficulty = (raw_diff or request.session.get("difficulty", "easy")).strip().lower()
        if difficulty not in TINGKAT_KESULITAN:
            difficulty = "easy"
        _init_session(request, size=size, difficulty=difficulty)

    board, state = _load_game(request)
    status_info = state.ambil_status()

    context = {
        "papan": board.grid,
        "size": board.size,
        "board_sizes": list(BOARD_SIZES.values()),
        "difficulties": list(TINGKAT_KESULITAN),
        "difficulty": request.session.get("difficulty", "easy"),
        "selected_letter": request.session.get("selected_letter", S),
        "skor_player": status_info["skor_player"],
        "skor_cpu": status_info["skor_cpu"],
        "giliran": status_info["giliran"],
        "status": status_info["status"],
        "pemenang": status_info["pemenang"],
    }
    return render(request, "Gamesos.html", context)


def set_letter(request):
    if request.method == "POST":
        letter = request.POST.get("letter", S)
        if letter in (S, O):
            request.session["selected_letter"] = letter
    return redirect("play")


def move(request):
    if request.method == "POST":
        board, state = _load_game(request)
        posisi = request.POST.get("posisi", "")
        huruf = request.session.get("selected_letter", S)
        difficulty = request.session.get("difficulty", "easy")

        if state.status == "berlangsung" and "," in posisi and huruf in (S, O):
            r, c = map(int, posisi.split(","))
            try:
                jumlah_sos = board.place(r, c, huruf)
                state.proses_giliran(jumlah_sos)
            except ValueError:
                return redirect("play")

            while state.status == "berlangsung" and state.PEMAIN[state.giliran] == "CPU":
                langkah_cpu = pilih_langkah_cpu(board.grid, tingkat=difficulty)
                if not langkah_cpu:
                    break
                r_cpu, c_cpu, huruf_cpu, _ = langkah_cpu
                sos_cpu = board.place(r_cpu, c_cpu, huruf_cpu)
                state.proses_giliran(sos_cpu)

            _save_game(request, board, state)

    return redirect("play")


def reset(request):
    if request.method == "POST":
        size = _parse_size(request.POST.get("size"), default=3)
        difficulty = request.POST.get("difficulty", "easy").strip().lower()
        if difficulty not in TINGKAT_KESULITAN:
            difficulty = "easy"

        _init_session(request, size=size, difficulty=difficulty)

    return redirect("play")