# Void Survival Stories: locked production guide

Read this before making any video. It records the style the channel owner approved on the Apollo 13 video (`apollo13/output/apollo13-final-hook.mp4`). Watch that file first.

## 1. Brand
- Channel: **Void Survival Stories** (`@VoidSurvivalStories`). Tagline: *True stories when there is no way home*. Video titles keep the "Life Inside ..." format.
- Logo and banner: `brand/`. Colours: navy `#0B1424`, amber `#FFB03E`, off-white `#ECF2FA`, ice `#68D6FF`, alert red `#FF5242`.
- Start with space stories. Later topics may widen (deep sea, polar, underground).
- Audience language: English (US). The owner is spoken to in Hinglish.

## 2. Title
`Life Inside [place or craft]: [people / days] + [danger]`
Example: *Life Inside Apollo 13's Frozen Lifeboat: 3 Men, 4 Days, No Heat*
US audience: American spelling and units, under about 65 characters. Upload times are in `SEO.md`.
Do not copy another channel's titles, sentences or thumbnails.

## 3. Hook (first 25 seconds)
1. Real archive sound or footage in the very first second. No greeting, no logo sting.
2. One concrete, huge number.
3. Three short stakes on screen (AIR: LEAKING / POWER: DYING / RESCUE: NONE).
4. Put the viewer on board and give a two-way choice with one-word comments (TURN / MOON).
5. Promise the answer, and pay it off later in the video ("What did you choose?").

## 4. Script
- Energetic, short sentences, "you", about 180 words a minute.
- A strange concrete fact, then stakes, then the story in time order.
- Every number gets a daily-life comparison.
- End each section on a question that opens the next.
- One human story with names and a decision in the last third. End: one-word comment prompt and next-video tease.
- Verify every date, figure and quote against a primary source. Label recreations and estimates.

## 5. Voice and sound
| Item | Setting |
|---|---|
| Voice | ElevenLabs v4 **David**, id `asDeXBMC8hUkhqqL7agO`, provider `elevenlabs_v4` |
| Settings | stability 0.35, similarity 0.75, style 0.35, speed 1.08 |
| Audio tags | **Never** (owner rejected them) |
| Music | **One** quiet continuous bed, about 15 dB under the voice. No mood switching |
| Sound effects | Real recorded files only (`apollo13/sfx/`), never synthetic tones |
| Loudness | -14 LUFS, true peak -1.5 dB |

## 6. Picture
- **No captions.** Text annotations only, one idea at a time, never over the subject.
- Open with real archive photos, film and radio wherever they exist. Label them.
- Mix per minute: real archive material, AI video clips, AI stills with slow pan and zoom, 3D explainers, motion infographics. Change the picture every 3 to 6 seconds.
- **AI-safe shots:** wide and medium; no recognisable AI faces; people from behind or far; one slow camera move and one action; no walking, no fine hand work; mouths not speaking. Real people appear only in real photos and film.
- Generate the reference asset images first, then start frames, then image-to-video. See `apollo13/agent-instructions.txt` for the format.

## 7. Design system (`ui.py`)
- Type: Bahnschrift condensed (headings, labels), Rajdhani (numbers).
- Lower third: amber bar, glass panel, letters write on one by one.
- Big number: huge figure, amber unit, thin rule, spaced caption.
- 3D callout: pulsing ring, elbow line draws, then label.
- Infographics: dark field, glow, moving particles: gauge, flow diagram, liquid tanks, trajectory with textured globes.
- "Mission status" panel after the accident, marked *approximate values*.
- Finish: bloom, vignette, fine grain, zoom-through transitions, flash and shake on the big impact.

## 8. 3D (`r3d.py`)
Ray-marched on the GPU (PyTorch): soft shadow, ambient occlusion, metal reflections, Earth behind. New subjects need new shape functions. Render every second frame and blend to 24 fps to save time.

## 9. Thumbnail
One giant object, bright blue sky, a cutaway window with warm light and people inside, heavy white number with black outline top-left, readable on a phone. Generate without text (Nano Banana 3) and add text in code. Sample: `apollo13/thumbnail/thumb-A-38F.jpg`.

## 10. Pipeline
1. Research and fact list. 2. Script and shot table (`apollo13/script-v2-energetic.md` is the model). 3. Ask the owner before downloading files; record source and licence in a CREDITS file. 4. Asset images, start frames, clips. 5. `tts.py` for narration. 6. Edit (below). 7. Watch every second of frames and check loudness before delivering.

Edit code is in `apollo13/tools/energetic/`. Run from `apollo13/build/`:
```
python ../tools/energetic/ed.py test     # still frames of every non-3D shot
python ../tools/energetic/ed.py audio    # build/mix.wav
python ../tools/energetic/ed.py r3       # 3D shots (CUDA GPU)
python ../tools/energetic/ed.py segs     # picture segments and first assembly
python ../tools/energetic/hook.py all    # hook, affected segments, final video
```
`hook.py` needs `apollo13/build/houston.webm`: the 240p copy of Wikimedia Commons file "Apollo 13 Houston, We've Got a Problem.ogv" (public domain). For a new video, copy these scripts and change the shot table `S`, the overlays and the hook's shot list.

## 11. Before upload
Fact check; credits (Kevin MacLeod CC BY 4.0, NASA, Mixkit); "altered or synthetic content" disclosure; pinned comment with the hook question. API keys come from the environment variable `ELEVENCHIME_API_KEY`; never write them into files.
