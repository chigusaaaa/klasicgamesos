from django.test import TestCase
from django.urls import reverse

from com.cpu_move import pilih_langkah_cpu
from game_engine.board import Board


class SmokeTests(TestCase):
    def test_landing_page_status_ok(self):
        response = self.client.get(reverse('game:landing_page'))
        self.assertEqual(response.status_code, 200)

    def test_game_page_status_ok(self):
        response = self.client.get(reverse('game:game_page'))
        self.assertEqual(response.status_code, 200)

    def test_engine_and_cpu_import_and_move(self):
        board = Board(3)
        move = pilih_langkah_cpu(board.grid)
        self.assertIsNotNone(move)
