# Void Survival Stories (repository: Life of Space)

**Setting up on a new machine or agent:** [HANDOFF.md](HANDOFF.md).

**Start here:** [PRODUCTION_GUIDE.md](PRODUCTION_GUIDE.md) (locked style) and [topics-50.md](topics-50.md). Logo and banner are in `brand/`.

Space documentary videos: scripts, sources and edit code.

**Locked final (first part):** `apollo13/output/apollo13-final-hook.mp4` (2:48), tag `apollo13-v1-final`.

## Layout
- `apollo13/script-v2-energetic.md`: final script and shot list
- `apollo13/output/`: final video and earlier versions
- `apollo13/sources/`: AI clips, start images and final narration
- `apollo13/footage/`, `photos/`, `images/`, `music/`, `sfx/`: other material, with credits
- `apollo13/tools/energetic/`: edit code used for the final (`hook.py`, `ed.py`, `ui.py`, `r3d.py`, `cams.py`)
- `apollo13/tools/*.py`: code of the earlier cut
- `demo/`: channel study, style tests and first 1-minute demo

## Rebuilding
See the pipeline section of the production guide. Paths are relative to the project. Needs Windows fonts (Bahnschrift), Rajdhani, Python with PyTorch (CUDA), NumPy, Pillow and FFmpeg. API keys are read from the environment and are not stored here.

## Rights and sound effects
The scripts, videos, artwork and code here belong to the channel owner. No licence is given to reuse or re-upload them.
Sound effect files are not included: download the ids listed in `apollo13/sfx/CREDITS.txt` from mixkit.co into `apollo13/sfx/` before running the edit code.
Music: Kevin MacLeod (incompetech.com), CC BY 4.0. NASA material: public domain, credit NASA, no implied endorsement.
