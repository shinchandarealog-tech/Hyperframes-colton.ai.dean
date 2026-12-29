# Arun Vastra Bhandar: promo reel
**Style prompt:** Royal Indian wedding boutique. Emerald plaques with fine gold borders and gold foil lettering, echoing the store's own green and gold signboard. Real footage leads; text only names what is on screen.
## Colors
- Emerald `#0B4A2E`, deep emerald `#052617` (plaque)
- Gold `#E9C46A`, light gold `#FFF1B8`, dark gold `#B07D25` (lettering, borders)
- Cream `#FFF6DC` (kicker line)
## Typography
Rozha One (main, Devanagari + Latin), Poppins 600 (kicker)
## What NOT to do
No text over faces, no text outside the Reels safe area (x 65-1015, y 270-1250), no transition effects (straight cuts), no other accent colours, no claims he does not say.

## v4 (client reference received)
- Tag: `#00301f -> #00231a`, only top-left + bottom-right corners rounded (44px), cream-to-gold Noto Serif Display 700 / Noto Serif Devanagari 700. Fixed low position, bottom edge y=1440 (user asked for lower than the usual y<=1250).
- Behind-person text: gold gradient, dark green outline, repeated outlined rows; person cut-outs from `edit-data/matte.py`.
- Song: client's pick, 125 BPM (0.48 s per beat). All cuts in `edit-data/build-cut-v4.py` are in beats.
- Build order: build-vo -> build-cut-v4 -> matte -> mix -> build-html-v4 -> render.

## v5 (client feedback)
- No beat pulse, no punch-ins; only a slow in/out zoom per shot. Moving transitions on 8 cuts only, the rest are plain cuts on the beat.
- Behind-person text is gold only (no green outline). Footage background never changes colour.
- Song: one unbroken sung take from 151.20 s, low and steady under the voice (~15 dB under), up only for the chorus (54.72 s) and the logo.
- Chorus: flash cuts on the person, a new pose every half beat, soft white flash on the beat.

## v6 (client feedback)
- Behind-person text: gold letters with a dark green outline (the v4 look; confirmed by the client, final).
- "जरूर देखना" shot must show the whole अरुण sign (clip 0394); text sits below the sign.
- KURTA label goes on the host in a kurta (3927), not on another person. Seller swirling the lehenga (3936 @13.4, slow) at 0:37.
- Louder: about -11 LUFS overall, song about 12 dB under the voice.

## v8 / v9 (client feedback)
- v8: the 1:00 sherwani shot plays as a full turn (beats 124-130); hand close-up removed.
- v9: client found it "too simple". Lower captions ~30% bigger and pop in; more big words behind the person; a sound on every caption, big word and transition.
- Chorus = client's own photos (`edit-data/photos.py`): a print lands on a pile with each camera click, 3 per outfit.
- 13 transitions, each tied to the story. Camera moves (whip, zoom-through, spin) are baked by `edit-data/fx.py`: never a shake inside a shot.
- Build order: build-cut-v4 -> matte -> photos -> fx -> mix -> build-html-v4 -> render.
- Never place a tween before 0 s: GSAP then shifts the whole timeline (caused a blank frame at some cuts).

## v10 (client feedback)
- Logo end card removed; ends on the host's smile at 77.28 s with the song fading out.
- Optional final look from `edit-data/filter.py`, applied on the finished render. Delivery: 1080p, 300+ MB.
