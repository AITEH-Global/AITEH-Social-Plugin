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

- An AITEH Social account, signed in to the AITEH Social connector (OAuth with your AITEH account; Claude receives the token, the plugin never stores it).
- For video: Python 3 and ffmpeg with libass on the computer where Claude works (Claude Code, or Cowork running on your computer). Pillow is recommended.
- For carousels: Python 3 and Pillow.

## What the plugin runs, sends and fetches

- **AITEH Social connector** (`https://social.aitehglobal.com/mcp`): every skill reads and writes brand data only through the app's MCP tools. Reads: brands, brand profile, library items, posts, post analytics, best posting times, social connections, files in the app's storage area (list and download). Writes: brand profile groups (interview, after you confirm), uploaded clips and carousel images, library items, scheduled posts (only approved items). The app applies your account's permissions.
- **Brand files** (logo, fonts, outro): the files stay in the customer's own storage (Google Drive or SharePoint), connected in the app. The skills download them with a plain GET from short-lived links (valid 5 minutes) that the app issues and serves from its own address, into the working folder. The links are not stored or written anywhere.
- **Files in the app's storage area** (raw videos, photos, documents the customer put there): the video and carousel agents download the footage and images they work on, the interview and the publishing agent may download a file to look at it (the chosen logo, the colors in it, whether a post text matches its video). Each download is a plain GET from a short-lived link (valid 5 minutes) that the app issues and serves from its own address, into the working folder; the link is not stored or written anywhere.
- **Uploads**: finished clips and carousel images are sent with a plain PUT to an upload link that the app opens directly in the customer's own storage (Google Drive or SharePoint), then registered in the brand library.
- **Local programs**: `skills/social-media-video/scripts/assemble_video.py` runs `ffmpeg` and `ffprobe` on your computer; `skills/social-media-carusel/scripts/render_carousel.py` draws the slides with Pillow. Both read only the files you give them and write only their output files (plus temporary files that are deleted afterwards). They open no network connections and install nothing.
- **Public web pages** (analyst only): Meta Ad Library, public pages of the benchmark accounts, YouTube channel RSS feeds and blogs, read in the browser. For Instagram, LinkedIn and TikTok it uses the browser session you are already signed in to; it never asks for passwords, does not solve CAPTCHAs and refuses optional cookies.
- Nothing else: no telemetry, no other servers, no packages installed.

## Fonts

The default fonts are Montserrat (SIL Open Font License 1.1, `assets/fonts/OFL.txt`), used only when the brand profile has no fonts of its own.

## Privacy, license, contact

- Privacy policy: https://www.aitehglobal.com/politica-de-confidentialitate
- License: proprietary, see `LICENSE`.
- Contact: office@aitehglobal.com

---

## Pe scurt, în română

Agenții de social media ai aplicației AITEH Social, în Claude: interviul profilului de brand, video, carusele, publicare și analist. Lucrează după profilul brandului din aplicație, prin conectorul AITEH Social, și au nevoie de un cont AITEH Social. Pluginul vorbește doar cu aplicația AITEH Social, descarcă fișierele brandului din linkuri semnate de aplicație, rulează local ffmpeg și Pillow pentru clipuri și carusele, iar analistul citește pagini publice (Meta Ad Library, conturile de reper) în browser.
