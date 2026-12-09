from django.shortcuts import render


def landing_page(request):
    """Menampilkan halaman landing page."""
    return render(request, 'landingpage.html')


def game_page(request):
    """Menampilkan halaman utama permainan SOS."""
    return render(request, 'Gamesos.html')
