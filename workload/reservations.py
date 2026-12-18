"""Purely synthetic meeting-room inventory fixture for the reference demo."""


def available_rooms(room_ids, booked_ids, maintenance_ids):
    """Return eligible room IDs in input order without duplicates."""
    forbidden = set(booked_ids)
    # Reference exercise: also exclude rooms closed for maintenance.
    return list(dict.fromkeys(room for room in room_ids if room not in forbidden))
