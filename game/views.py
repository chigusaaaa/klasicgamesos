import os
import uuid
from django.conf import settings
from django.shortcuts import render, redirect
from assets.board import Board, BOARD_SIZES, S, O
from assets.game_state import GameState
from assets.cpu_move import pilih_langkah_cpu, TINGKAT_KESULITAN

BOARD_SKINS = [
    ("classic", "Klasik"),
    ("dark", "Dark Neon"),
    ("mint", "Mint Pop"),
    ("coral", "Pink Candy"),
    ("custom", "Custom PNG"),
]
VALID_SKINS = {kode for kode, _ in BOARD_SKINS}
MAX_PNG_BYTES = 5 * 1024 * 1024  # maksimal 5 MB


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


def _init_session(request, size=3, difficulty="easy", status="menyetting"):
    board = Board(size=size)
    state = GameState(ukuran_papan=size, status=status)
    request.session["grid"] = board.grid
    request.session["state"] = state.to_dict()
    request.session["size"] = size
    request.session["difficulty"] = difficulty
    request.session.setdefault("selected_letter", S)
    request.session.setdefault("skin", "classic")
    print("sedang menyetting game" if status == "menyetting" else status)


def _load_game(request):
    if "grid" not in request.session or "state" not in request.session:
        _init_session(request, status="menyetting")

    state_data = request.session["state"]
    board = Board(size=state_data["ukuran_papan"])
    board.grid = request.session["grid"]
    state = GameState(**state_data)
    return board, state


def _save_game(request, board, state):
    request.session["grid"] = board.grid
    request.session["state"] = state.to_dict()


def landing(request):
    request.session.pop("grid", None)
    request.session.pop("state", None)
    return render(request, "landingpage.html")


def play_game(request):
    board, state = _load_game(request)
    status_info = state.ambil_status()
    popup_msg = request.session.pop("popup_msg", "")

    context = {
        "papan": board.grid,
        "size": board.size,
        "board_sizes": list(BOARD_SIZES.values()),
        "difficulties": list(TINGKAT_KESULITAN),
        "difficulty": request.session.get("difficulty", "easy"),
        "selected_letter": request.session.get("selected_letter", S),
        "skin": request.session.get("skin", "classic"),
        "skins": BOARD_SKINS,
        "custom_bg_url": request.session.get("custom_bg_url", ""),
        "skor_player": status_info["skor_player"],
        "skor_cpu": status_info["skor_cpu"],
        "giliran": status_info["giliran"],
        "status": status_info["status"],
        "pemenang": status_info["pemenang"],
        "popup_msg": popup_msg,
    }
    return render(request, "Gamesos.html", context)


def set_letter(request):
    if request.method == "POST":
        letter = request.POST.get("letter", S)
        if letter in (S, O):
            request.session["selected_letter"] = letter
    return redirect("play")


def customize_board(request):
    if request.method == "POST":
        skin = request.POST.get("skin", "classic")
        bg_file = request.FILES.get("bg_png")

        if bg_file:
            if not bg_file.name.lower().endswith(".png"):
                request.session["popup_msg"] = "File background harus berformat .png"
                return redirect("play")
            if bg_file.size > MAX_PNG_BYTES:
                request.session["popup_msg"] = "Ukuran file PNG maksimal 5 MB"
                return redirect("play")

            folder = os.path.join(settings.MEDIA_ROOT, "board_bg")
            os.makedirs(folder, exist_ok=True)
            filename = f"{uuid.uuid4().hex}.png"
            filepath = os.path.join(folder, filename)

            with open(filepath, "wb+") as dest:
                for chunk in bg_file.chunks():
                    dest.write(chunk)

            request.session["custom_bg_url"] = f"{settings.MEDIA_URL}board_bg/{filename}"
            request.session["skin"] = "custom"
            return redirect("play")

        if skin == "custom" and not request.session.get("custom_bg_url"):
            request.session["popup_msg"] = "Upload file PNG dulu untuk pakai skin Custom"
            return redirect("play")

        if skin in VALID_SKINS:
            request.session["skin"] = skin

    return redirect("play")


def move(request):
    if request.method == "POST":
        board, state = _load_game(request)

        if state.status == "menyetting":
            request.session["popup_msg"] = (
                "Silahkan pilih ukuran papan dan tingkat kesulitan terlebih dahulu"
            )
            return redirect("play")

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

        _init_session(request, size=size, difficulty=difficulty, status="berlangsung")

    return redirect("play")