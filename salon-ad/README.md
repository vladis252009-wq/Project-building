# Inbox Overflow: 16-second ad for salon online booking

**Theme:** a salon's inbox is a falling-block game nobody can win. Switching on online booking ends the game: the messages turn into a calendar.
**Audience:** beauty salon owners in Chișinău who take bookings by phone or DM. **Languages:** Romanian, Russian (English for review).
**Offer shown:** a booking page where clients pick their own time.

The "gameplay" is a metaphor for the product, and a note on screen says it is simulated until the end card. There are no statistics, prices, testimonials or real businesses in the ad.

## 1. Hooks and script

The first 3 seconds change; everything after 3.0 s is pixel-identical, so a hook test compares only the hook.

| Hook | First 3 seconds | Romanian | Russian | English |
|---|---|---|---|---|
| **A: Unwinnable game** | Tilted close-up, stack already high | Nu poți câștiga jocul ăsta. E inbox-ul tău. | Эту игру не выиграть. Это ваш директ. | You can't win this game. It's your inbox. |
| **B: Ringing phone** | Phone shakes beside snipping scissors | Sună telefonul. Mâinile ocupate. Cine răspunde? | Звонит телефон. Руки заняты. Кто ответит? | Phone ringing. Hands full. Who picks up? |
| **C: Final boss** | Giant angry message with a health bar | Boss final: „Aveți liber azi?” | Финальный босс: «Есть место сегодня?» | Final boss: "Any free slots today?" |

| Time | Picture | Romanian voice and captions | Russian voice and captions | Voice slot |
|---|---|---|---|---|
| 0.0–3.0 | Hook | see above | see above | 0.1–3.0 |
| 3.0–6.5 | Blocks pile up, yellow turns red | Fiecare mesaj mai pune un bloc. Și nimeni nu le curăță. | Каждое сообщение — ещё один блок. И никто их не убирает. | 3.1–6.45 |
| 6.5–7.5 | GAME OVER, glitch, music cuts out | (silence) | (silence) | none |
| 7.5–10.0 | Switch flips at 8.3, blocks become a calendar | Pornește programarea online. | Включите онлайн-запись. | 7.65–9.95 |
| 10.0–13.0 | Client taps 14:30 and confirms, scissors keep working | Clienții își aleg ora. Tu lucrezi. | Клиенты сами выбирают время. Вы работаете. | 10.1–12.95 |
| 13.0–16.0 | Question and button | Vrei și pentru salonul tău? Apasă mai jos. | Хотите так же для салона? Жмите ниже. | 13.1–15.9 |

"Tap below" assumes a paid placement with a button under the video. For an organic post, change `button` and the last `vo` line in `src/copy.js`.

### Safe zones used (px)

| Ratio | Canvas | Text stays inside |
|---|---|---|
| 9:16 | 1080×1920 | x 65–940, y 270–1248 |
| 1:1 | 1080×1080 | 54 px margin |
| 16:9 | 1920×1080 | 96 px sides, 54 px top and bottom |

9:16 follows the strictest published Meta guidance (14% top, 35% bottom, 6% sides), with a wider right margin for TikTok's icons. These numbers come from third-party guides, not a platform page, so check the preview in Ads Manager.

## 2. Render it

Needs Node 20+ and FFmpeg on PATH. Same commands in PowerShell and macOS/Linux, run from this folder.

```
npm install
npx playwright install chromium
npm run build
npm run qa
node render.mjs --hook all --lang ro
node render.mjs --hook all --lang ru
node render.mjs --hook A --lang ro --ratio 1x1
node render.mjs --hook A --lang ro --ratio 16x9
```

Open `ad.html` in a browser for a live silent preview. Files go to `renders/`.

| Layer for CapCut | Command | Output |
|---|---|---|
| Captions and button | `node render.mjs --layer type --hook A --lang ro` | transparent MOV |
| Score bar | `node render.mjs --layer hud --lang ro` | transparent MOV |
| 1 s block explosion | `node render.mjs --layer impact --lang ro` | transparent MOV |
| 6 s gameplay loop | `node render.mjs --layer loop --lang ro` | MP4 with sound |
| Any overlay, no alpha | add `--key "#FF00FF"` | magenta MP4 for Chroma key |

Add your name to the end card with `--brand "YOUR NAME"`.

### Voiceover

The finished files have music and effects but **no voice**. Record seven files per language, `A.wav B.wav C.wav b1.wav b2.wav b3.wav b4.wav`, into `vo/ro/`, then:

```
node render.mjs --hook all --lang ro --vo vo
```

The script places each line, lowers the music under it, and stops with an error if a line is too long for its slot. `node voguide.mjs` makes a robotic timing guide (needs espeak-ng); don't publish it.

## 3. AI video shots (optional)

No AI video generator is used. For live-action b-roll, paste these into your generator: 9:16, no sound, no text.

1. **Hook B alternate, 3 s:** "Close-up in a small bright hair salon, daylight from a window on the left. A stylist's hands hold a section of wet hair and cut it with scissors. On the counter behind, a phone lights up and vibrates; its screen faces away. The hands do not stop. Locked camera, natural colour, real skin texture. No text, no logos."
2. **Payoff alternate, 2 s:** "Same salon, same light. The phone on the counter lies dark and still. The stylist's hands blow-dry finished hair, relaxed pace. Slow push-in. No text, no logos."

Place shot 1 at 0–3.0 s under the hook B captions layer, and shot 2 at 11.75–13.0 s. If the clip shows a realistic AI-made person, turn on the platform's AI-content label.

## CapCut Desktop checklist

**Quick route:** the MP4 is finished. Import it, add your recorded voice at the slots above, export.

**Custom route**
1. New project, 9:16, 30 fps. Put the full MP4 on the main track.
2. Overlays go on the track above. **Test one first:** put a transparent MOV over a bright clip. If its background is black, CapCut dropped the alpha; use the magenta version with Chroma key.
3. Cuts sit on the 120 BPM beat: 3.0, 6.5, 7.5, 10.0, 13.0 s.
4. Swap hooks by cutting at 3.0 s exactly (frame 90) and replacing the first piece.
5. If you add b-roll, put the explosion overlay at its cut.

| Sound (already in the MP4) | Time |
|---|---|
| Phone ring (hook B) / boss stomp (hook C) | 0, 1, 2 s / 1, 2 s |
| Whoosh, glitch | 2.7, 3.0 s |
| Riser | 5.3–6.5 s |
| Impact, falling tones | 6.5, 6.7 s |
| Switch, power-up | 8.25, 8.3 s |
| Taps, confirmation chime | 10.9, 11.6, 11.72 s |
| Button pop | 13.7 s |

**Speed ramps:** the blocks already accelerate, so leave the main clip alone. On b-roll only: 100% → 250% over the last 0.4 s before the 3.0 cut.

**Export:** 1080×1920, 30 fps, H.264, MP4, 12–16 Mbps, Rec.709 SDR. Turn off auto-captions, since captions are burned in.

## Files

`src/copy.js` words and voice slots · `src/ad.js` 3D scenes and layout · `audio.mjs` sound · `render.mjs` export · `qa.mjs` checks · `ad.html` built preview. Fonts: Sofia Sans (OFL, licence in `fonts/`).
