import random
from django.shortcuts import render, redirect

# Sesuaikan nama fungsi import dengan isi folder assets/ tim lo
from assets.board import papan, taruh_huruf, kotak_kosong, reset_papan
from assets.game_state import ambil_status, reset_game
# Kalau cpu_move.py udah jadi, tinggal import di sini:
# from assets.cpu_move import pilih_langkah_cpu


def landing(request):
    return render(request, 'landingpage.html')


def play_game(request):
    state = ambil_status()  # pastikan return dict: skor_player, skor_cpu, giliran, status, pemenang
    size = request.session.get('size', len(papan))
    difficulty = request.session.get('difficulty', 'easy')
    selected_letter = request.session.get('selected_letter', 'S')

    context = {
        'papan': papan,
        'size': size,
        'difficulty': difficulty,
        'selected_letter': selected_letter,
        'skor_player': state['skor_player'],
        'skor_cpu': state['skor_cpu'],
        'giliran': state['giliran'],
        'status': state['status'],
        'pemenang': state.get('pemenang', ''),
    }
    return render(request, 'Gamesos.html', context)


def set_letter(request):
    if request.method == 'POST':
        letter = request.POST.get('letter', 'S')
        if letter in ('S', 'O'):
            request.session['selected_letter'] = letter
    return redirect('play')


def move(request):
    if request.method == 'POST':
        posisi = request.POST.get('posisi', '')
        huruf = request.session.get('selected_letter', 'S')

        if ',' in posisi:
            baris, kolom = map(int, posisi.split(','))
            berhasil = taruh_huruf(baris, kolom, huruf)

            # Kalau langkah player valid & giliran pindah ke CPU, jalanin CPU
            if berhasil:
                state = ambil_status()
                while state['status'] == 'berlangsung' and state['giliran'] == 'CPU':
                    # Fallback sementara sebelum cpu_move.py lengkap selesai:
                    kosong = kotak_kosong()
                    if not kosong:
                        break
                    b_cpu, k_cpu = random.choice(kosong)
                    h_cpu = random.choice(['S', 'O'])
                    taruh_huruf(b_cpu, k_cpu, h_cpu)
                    state = ambil_status()

    return redirect('play')


def reset(request):
    if request.method == 'POST':
        size = int(request.POST.get('size', 3))
        difficulty = request.POST.get('difficulty', 'easy')
        request.session['size'] = size
        request.session['difficulty'] = difficulty

        reset_papan(size)  # sesuaikan kalau reset_papan tim lo belum nerima parameter size
        reset_game()

    return redirect('play')