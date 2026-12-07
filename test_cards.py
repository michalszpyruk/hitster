"""Card layout checks and the deck lock. Run: python test_cards.py"""
import csv, hashlib, json
from make_cards import back_order, palette_class, split_year, PALETTES, COLS


def test_duplex_alignment():
    """Every answer must land physically behind its own QR after a long-edge flip.

    Turning a portrait sheet over on its long edge mirrors it left-to-right, so the
    card printed at front (row, col) ends up against back (row, COLS-1-col).
    """
    for n in (12, 11, 7, 1):                       # full sheet, and partial last sheets
        page = list(range(n))
        rows = back_order(page, COLS)
        for i, card in enumerate(page):            # walk the fronts, in print order
            r, c = divmod(i, COLS)
            assert rows[r][COLS - 1 - c] == card, (
                f'n={n}: card {card} printed at front ({r},{c}) is not behind its own QR')
        assert sorted(x for row in rows for x in row if x is not None) == page, \
            f'n={n}: mirroring lost or duplicated a card'


def test_palette_is_stable_and_year_independent():
    """A card must keep its colour forever, or a reprint won't match the deck."""
    import subprocess, sys
    tid = '6CwbrtZnJNqef5CqSLqPdX'
    # Across separate processes: catches anyone swapping crc32 for salted hash().
    out = subprocess.run(
        [sys.executable, '-c',
         'from make_cards import palette_class; print(palette_class(%r))' % tid],
        capture_output=True, text=True, check=True).stdout.strip()
    assert out == palette_class(tid), 'palette changed between processes'

    ids = ['%022d' % i for i in range(400)]
    used = {palette_class(t) for t in ids}
    assert used == {f'c{i}' for i in range(PALETTES)}, f'palettes unused: {used}'
    # Spread should be roughly even -- no palette starved or dominant.
    counts = [sum(palette_class(t) == f'c{i}' for t in ids) for i in range(PALETTES)]
    assert max(counts) < 2 * min(counts), f'lopsided palette spread: {counts}'


def test_unconfirmed_year_marker():
    """A trailing '*' means "nobody has verified this" and must survive to the card."""
    assert split_year('1984') == ('1984', '')
    assert split_year('1984*') == ('1984', '*')
    assert split_year('1984**') == ('1984', '**')   # searched the web, still unknown
    assert split_year(' 1984* ') == ('1984', '*')
    assert split_year(1984) == ('1984', '')
    # Every consumer strips the star before doing arithmetic; if one forgets, it throws.
    for y in ('1984', '1984*'):
        assert int(y.rstrip('*')) == 1984


# sha256 of the sorted track IDs. Printed cards depend on this set.
LOCKED = 'ff51ff635314743ff57de71e2708946506f69413323c186d7bfad6ebf1f435fb'


def test_deck_is_locked():
    with open('songs.csv', encoding='utf-8') as f:
        songs = list(csv.DictReader(f))
    ids = '\n'.join(sorted(s['track_id'] for s in songs))
    assert hashlib.sha256(ids.encode()).hexdigest() == LOCKED, 'the set of songs changed'
    with open('docs/deck.json', encoding='utf-8') as f:
        deck = json.load(f)
    assert deck == {s['track_id']: {'a': s['artist'], 't': s['title'], 'y': s['year']}
                    for s in songs}, 'docs/deck.json is stale -- run make_cards.py'


if __name__ == '__main__':
    test_unconfirmed_year_marker()
    test_palette_is_stable_and_year_independent()
    test_duplex_alignment()
    test_deck_is_locked()
    print('ok')
