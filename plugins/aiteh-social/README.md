# AITEH Social

The social media agents of the AITEH Social app, inside Claude. They work from the brand profile you keep in AITEH Social (colors, fonts, logo, tone, networks, posting frequency) and use the app through its MCP connector.

**You need an AITEH Social account.** The plugin does nothing on its own: every skill reads the brand profile and the brand's data from the app, with the permissions you have there.

## Skills

| Skill | What it does |
| --- | --- |
| `interviu-profil-brand` | Asks you, group by group, for what is missing in the brand profile and saves each group in the app after you confirm it. |
| `social-media-publicare` | Schedules approved clips and carousels from the brand library through the app, on the connected networks, at the right times. Nothing is scheduled without approval. |
| `social-media-analist` | Weekly report from the brand's post results in the app, a review of benchmark accounts and post ideas for the next week. |

## Requirements

- An AITEH Social account, signed in to the AITEH Social connector (sign-in with your AITEH account is handled by Claude; the plugin stores no sign-in data).

## What the plugin runs, sends and fetches

- **AITEH Social connector** (`https://social.aitehglobal.com/mcp`): every skill reads and writes brand data only through the app's MCP tools. Reads: brands, brand profile, library items, posts, post analytics, best posting times, social connections, files in the app's storage area (list and download). Writes: brand profile groups (interview, after you confirm), uploaded files, library items, scheduled posts (only approved items). The app applies your account's permissions.
- **Brand files** (logo, fonts, outro): the files stay in the customer's own storage (Google Drive or SharePoint), connected in the app. The interview only checks that a chosen file is reachable, with a short-lived link (valid 5 minutes) that the app issues; it does not download the file and does not keep the link.
- **Files in the app's storage area** (raw videos, photos, documents the customer put there): the interview and the publishing agent may download a file with a plain GET from a short-lived link (valid 5 minutes) that the app issues and serves from its own address, to look at it (the chosen logo, the colors in it, whether a post text matches its video). The file is used only for that task; the link is not stored or written anywhere.
- **Uploads** (interview only, when the customer adds a logo, font or outro): the file is sent with a plain PUT to an upload link that the app opens directly in the customer's own storage (Google Drive or SharePoint).
- **Local programs**: none. The plugin holds only text instructions for Claude.
- **Public web pages** (analyst only): Meta Ad Library, public pages of the benchmark accounts, YouTube channels and blogs, read in the browser as page text (no code is run in the pages). For Instagram, LinkedIn and TikTok it uses the browser session you are already signed in to; it never asks for passwords, does not solve CAPTCHAs and refuses optional cookies.
- Nothing else: no telemetry, no other servers, nothing added to your computer.

## Privacy, license, contact

- Privacy policy: https://www.aitehglobal.com/social-agent/politica-de-confidentialitate
- License: proprietary, see `LICENSE`.
- Contact: office@aitehglobal.com

---

## Pe scurt, în română

Agenții de social media ai aplicației AITEH Social, în Claude: interviul profilului de brand, publicare și analist. Lucrează după profilul brandului din aplicație, prin conectorul AITEH Social, și au nevoie de un cont AITEH Social. Pluginul vorbește doar cu aplicația AITEH Social, verifică fișierele brandului prin linkuri semnate de aplicație, nu rulează programe locale, iar analistul citește pagini publice (Meta Ad Library, conturile de reper) în browser.
