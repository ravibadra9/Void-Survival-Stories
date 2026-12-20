# Handoff for Muse

Goal: set up Claude Code, sign in, get this repository and continue making **Void Survival Stories** videos in the locked style.

Steps marked **(owner)** need the account owner: typing passwords, choosing a plan, or giving a key. Do not ask for passwords or keys in chat, and never write them into a file.

## 1. Install Claude Code
Windows PowerShell:
```powershell
irm https://claude.ai/install.ps1 | iex
```
macOS or Linux:
```bash
curl -fsSL https://claude.ai/install.sh | bash
```
Open a new terminal and check with `claude --version`. Official guide: https://code.claude.com/docs/en/setup

On Windows, also install Git for Windows (https://git-scm.com/downloads/win).

## 2. Sign in (owner)
Run `claude` and complete the sign-in in the browser. A Pro, Max, Team, Enterprise or Console account is needed; the free plan does not include Claude Code.

## 3. Get the repository
The repository is private and uses Git LFS (about 1.3 GB). Install GitHub CLI (https://cli.github.com) and Git LFS (https://git-lfs.com), then:
```bash
gh auth login
git lfs install
gh repo clone ravibadra9/Life-of-Space
cd Life-of-Space
git lfs pull
claude
```
`gh auth login` is completed by the **owner**.

## 4. Tools for editing
- Windows (for the Bahnschrift font), Rajdhani font, FFmpeg, Python 3.11 with `torch` (CUDA), `numpy`, `pillow`. An NVIDIA GPU is needed for the 3D shots.
- **(owner)** set the voice key as an environment variable named `ELEVENCHIME_API_KEY`. Use a freshly generated key.
- Connectors such as vidIQ do not travel with the repository; the owner connects them in Claude.

## 5. First message to Claude Code
```
Read HANDOFF.md, PRODUCTION_GUIDE.md and README.md. Watch frames of apollo13/output/apollo13-final-hook.mp4 to learn the style. Then make the next video from topics-50.md in exactly that style. Show me the topic, script and shot list first, and ask me before downloading files, spending credits or publishing anything. Talk to me in Hinglish.
```

**Daily production:** follow `DAILY.md`.

## 6. Where things are
| What | Where |
|---|---|
| Locked style | `PRODUCTION_GUIDE.md`, tag `style-lock-v1` |
| 50 true stories | `topics-50.md` |
| Final sample video | `apollo13/output/apollo13-final-hook.mp4` |
| Script model | `apollo13/script-v2-energetic.md` |
| Prompt format for clips | `apollo13/agent-instructions.txt` |
| Edit code | `apollo13/tools/energetic/` |
| Logo and banner | `brand/logo-800.png`, `brand/banner-2560x1440.png` |
| Thumbnail sample | `apollo13/thumbnail/thumb-A-38F.jpg` |

## 7. Not finished yet
- Apollo 13 has its first part only (2 min 48 s); the planned full length is 10 to 12 minutes.
- Only the main channel keywords have been researched (`SEO.md`); the 50 topics have not been ranked by search demand.
- Facts and figures still need checking against NASA sources before upload.
- The full NASA film used by `hook.py` is not stored; see the production guide for its source.
