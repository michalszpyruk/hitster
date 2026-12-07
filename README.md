# Hitster PL

A personal-use Hitster clone for Polish music. Printed cards carry a QR code on one side and
artist, title and year on the other. A phone app scans a card, plays the song through Spotify
and hides the answer until you tap Reveal.

**App:** https://michalszpyruk.github.io/hitster/

## Play

1. Open Spotify on the phone and press play once, so Spotify can see the device.
2. Open the app, tap **Connect Spotify** and allow the camera.
3. Scan a card's QR side, tap **Play**, guess, tap **Reveal**.

Clips start at a random point. Change the clip length, or play the full song, under ⚙.

The player needs Spotify Premium. So does the owner of the Spotify app registration.

## Let a friend sign in

In the [Spotify dashboard](https://developer.spotify.com/dashboard), open the app and add their
name and Spotify email under **User Management**. The limit is 5 people.

The app's redirect URI must be exactly `https://michalszpyruk.github.io/hitster/`.

## The deck

525 songs, 75 per decade from the 1960s to the 2020s, in `songs.csv`. The set is locked:
`test_cards.py` fails if a song is added, removed or swapped.

To correct a year, edit `songs.csv`, then rebuild and test. Years are the single or first
release, not the album. A `*` after a year means nobody has confirmed it.

## Print

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python make_cards.py --test-page
.venv/bin/python make_cards.py
.venv/bin/python test_cards.py
```

`make_cards.py` writes `cards.html` (print this) and `docs/deck.json` (the app's answer key).
Print on A4, margins **None**, scale **100%**, two-sided, flipping on the **long** edge. Print
the test page first and check that a card measures 65 mm.

## Secrets

The app needs none. `docs/index.html` holds the Spotify client ID, which is public by design,
and signs in with PKCE. Never commit a client secret. `.env` is ignored by git.

The scripts that gathered songs and checked years were removed after the deck was locked.
They are in the git history.
