# Daily video production

One run makes one video package for **Void Survival Stories** and puts it in the owner's Google Drive. Style: `PRODUCTION_GUIDE.md`. Topics: `topics-50.md`, in the order the owner agrees.

## One-time setup (owner)
1. Install Google Drive for desktop and sign in yourself.
2. Choose one output folder and give Claude Code its full path (`DRIVE_FOLDER`).
3. Set `ELEVENCHIME_API_KEY` as an environment variable.

## Folder layout
```
DRIVE_FOLDER/
  01 - <Video title>/
    script.md            voiceover, shot list, sources, facts checked
    video.mp4            finished 1920x1080
    thumbnail-1.jpg      1280x720 (2 and 3 if made)
    seo.txt              everything needed at upload (format below)
    thumbnail-prompts.txt   only if no thumbnail could be made: 3 full prompts
    clip-prompts.txt        only if AI clips are still missing
  02 - <Video title>/
```
Number folders in order. Never overwrite or delete an earlier folder. Keep working files outside the Drive folder.

## seo.txt (in every video folder)
```
TITLE:
ALTERNATE TITLES (2):
DESCRIPTION: first two lines carry the main keyword; then summary, chapters, sources and credits
TAGS: comma separated, under 500 characters
HASHTAGS: 3
PINNED COMMENT:
UPLOAD TIME: US Eastern, US Pacific and India time (see SEO.md)
THUMBNAIL TEXT:
UPLOAD SETTINGS: category, language English, not made for kids, altered or synthetic content = yes when AI scenes are used
KEYWORD NOTES: where each keyword figure came from; write "not checked" if none
```
American English. Every claim must be true and in the video. Chapter times must match the finished video. Use vidIQ for keyword figures only if the owner has connected it and agreed to the credit cost.

## Each run
1. Take the next topic. Research it and list every fact with its source in `script.md`.
2. Write the hook and script in the locked style.
3. Gather real footage and photos from public-domain or properly licensed sources; record each credit.
4. Write image and image-to-video prompts (format: `apollo13/agent-instructions.txt`). Clips come from whatever video generator the owner has; if clips are missing, save `clip-prompts.txt` and say so. Do not pass off a slideshow as the finished video without saying it.
5. Narration with `apollo13/tools/energetic/tts.py`.
6. Edit. 3D shots need an NVIDIA GPU; without one, use graphics and stills and note it.
7. Watch frames of the whole video and check loudness.
8. Thumbnail: try to make a real one first (Nano Banana 3, text added in code; see the guide). Make 3 if the image limit allows. Only if it fails, save 3 prompts.
9. Write `seo.txt`.
10. Copy the package into its folder and report: what is done, what is missing, credits used.

## Standing limits
- No uploading, publishing, commenting or subscribing. The owner does that.
- No passwords or keys in chat or files.
- Downloads only from NASA, Wikimedia Commons, incompetech.com and mixkit.co; ask for anything else.
- Stop and report if a paid limit or credit balance would be exceeded.

## Realistic pace
A 10 to 12 minute video needs about 50 to 60 clips. Daily is only possible if the clip generator keeps up; otherwise make one every two or three days, or a 3 to 5 minute video.
