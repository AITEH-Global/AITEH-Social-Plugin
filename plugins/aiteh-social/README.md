# AITEH Social

The social media agents of the AITEH Social app, inside Claude. They work from the brand profile you keep in AITEH Social (colors, fonts, logo, tone, networks, posting frequency) and use the app through its MCP connector.

**You need an AITEH Social account.** The plugin does nothing on its own: every skill reads the brand profile and the brand's data from the app, with the permissions you have there.

## Skills

| Skill | What it does |
| --- | --- |
| `interviu-profil-brand` | Asks you, group by group, for what is missing in the brand profile and saves each group in the app after you confirm it. |
| `social-media-video` | Edits raw footage into vertical clips (TikTok, Reels, LinkedIn) with cuts, opening text, subtitles, logo, inserts and outro, in the brand's style, and writes the post sheet. |
| `social-media-carusel` | Creates carousels (Instagram, Facebook, TikTok photo, LinkedIn PDF) in the brand's style, and writes the post sheet. |
| `social-media-publicare` | Schedules approved clips and carousels from the brand library through the app, on the connected networks, at the right times. Nothing is scheduled without approval. |
| `social-media-analist` | Weekly report from the brand's post results in the app, a review of benchmark accounts and post ideas for the next week. |

## Requirements

- An AITEH Social account, signed in to the AITEH Social connector (sign-in with your AITEH account is handled by Claude; the plugin stores no sign-in data).
- For video, on the computer where Claude works (Claude Code, or Cowork running on your computer): Python 3 and ffmpeg with libass. Pillow is recommended. Optional, for automatic subtitles: faster-whisper. The plugin installs none of these; if faster-whisper is missing, Claude asks you whether you want to add it, and without it subtitles come from a transcript or subtitle file you give.
- For carousels: Python 3 and Pillow.

## What the plugin runs, sends and fetches

- **AITEH Social connector** (`https://social.aitehglobal.com/mcp`): every skill reads and writes brand data only through the app's MCP tools. Reads: brands, brand profile, library items, posts, post analytics, best posting times, social connections, files in the app's storage area. Writes: brand profile groups (interview, after you confirm), uploaded files (finished clips and carousel images, brand files added in the interview), library items, scheduled posts (only approved items). The app applies your account's permissions.
- **Brand files** (logo, fonts, outro): the files stay in the customer's own storage (Google Drive or SharePoint), connected in the app. The interview only checks that a chosen file is reachable, with a short-lived link (valid 5 minutes) that the app issues, and keeps neither the file nor the link. The video and carousel agents fetch the logo, fonts and outro they need from such a link, into the working folder.
- **Footage and images** (video and carousel agents): the raw clips and pictures the customer put in the app's storage area are fetched into the working folder, from short-lived links (valid 5 minutes) that the app issues. The links are not stored or written anywhere.
- **Uploads**: brand files added in the interview, finished clips and carousel images are sent with a plain PUT to an upload link that the app opens directly in the customer's own storage (Google Drive or SharePoint); clips and carousels are then added to the brand library as drafts that wait for approval in the app.
- **Local programs** (video and carousel agents only): the video script in the video skill runs ffmpeg and ffprobe; the carousel script in the carousel skill draws the slides with Pillow. Both read only the files they are given and write only their output files (plus temporary files they delete). They open no network connections and install nothing. Automatic subtitles use faster-whisper only if it is already on the computer; on its first use it fetches its speech recognition model from its own source.
- **Public web pages** (analyst only): Meta Ad Library, public pages of the benchmark accounts, YouTube channels and blogs, read in the browser as page text (no code is run in the pages). For Instagram, LinkedIn and TikTok it uses the browser session you are already signed in to; it never asks for passwords, does not solve CAPTCHAs and refuses optional cookies.
- Nothing else: no telemetry, no other servers, and the plugin adds nothing to your computer by itself.

## Fonts

The plugin ships no fonts. Clips and carousels use the brand's fonts from the profile; without them, a font already on the computer (Arial, DejaVu Sans or Liberation Sans).

## Privacy, license, contact

- Privacy policy: https://www.aitehglobal.com/social-agent/politica-de-confidentialitate
- License: proprietary, see `LICENSE`.
- Contact: office@aitehglobal.com

---

## Pe scurt, în română

Agenții de social media ai aplicației AITEH Social, în Claude: interviul profilului de brand, video, carusele, publicare și analist. Lucrează după profilul brandului din aplicație, prin conectorul AITEH Social, și au nevoie de un cont AITEH Social. Pluginul vorbește doar cu aplicația AITEH Social, ia fișierele brandului și filmările prin linkuri semnate de aplicație, rulează local ffmpeg și Pillow pentru clipuri și carusele (fără să instaleze nimic), iar analistul citește pagini publice (Meta Ad Library, conturile de reper) în browser.
