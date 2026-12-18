import unittest

from reservations import available_rooms


class ReservationsTest(unittest.TestCase):
    def test_booking_is_excluded(self):
        self.assertEqual(available_rooms(["A", "B"], ["A"], []), ["B"])

    def test_first_occurrence_order(self):
        self.assertEqual(available_rooms(["B", "A", "B"], [], []), ["B", "A"])

    def test_empty_room_inventory(self):
        self.assertEqual(available_rooms([], ["A"], ["B"]), [])

    def test_maintenance_is_excluded(self):
        self.assertEqual(available_rooms(["A", "B", "C"], ["A"], ["B"]), ["C"])
