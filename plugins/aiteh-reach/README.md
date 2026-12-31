# AITEH Reach

Send WhatsApp messages to your own customers, from your own number, by telling Claude who to write to and what to say, and, if you allow it, ask who wrote to you and what was said. Nothing is sent until you confirm a preview.

AITEH Reach works through WhatsApp Web, as a device linked to your number. It is not affiliated with, sponsored or approved by WhatsApp or Meta. WhatsApp may restrict or block a number, and AITEH cannot guarantee that it will not.

**You need** an AITEH account with an active AITEH Reach subscription (by invitation), a WhatsApp number of your own linked in that account, and the notice about the risks accepted there. The plugin does nothing on its own: it works through the AITEH Reach connector.

## Skills

| Skill | What it does | Does it send or change anything? |
| --- | --- | --- |
| Start with AITEH Reach (`incepe-cu-reach`) | Checks that everything is ready, names the one missing step, shows what you can ask for. | No |
| Send on WhatsApp (`trimite-pe-whatsapp`) | Chooses who receives, helps with the text, shows the preview, sends, reports the status, pauses, continues or stops. Manages lists and contacts. | Yes; a send starts only after your yes |
| WhatsApp conversations (`conversatii-whatsapp`) | Who wrote and when, whom you have not answered, a short summary of a conversation or a group. | No, it only reads |

## What cannot be done

- Nothing is sent without your confirmation, and Claude never answers anybody on its own.
- Messages leave slowly, only during the sending hours and within a daily limit.
- People who asked not to be written to, for example with "STOP", are skipped.
- Write only to people who agreed to receive messages from you.

## Messages of other people

If you choose to keep conversations, you also choose what Claude may read: nothing (the starting point), only the conversations you allow one by one, or all that are not hidden. A conversation you did not allow does not exist for Claude, not even its name. When you allow Claude a conversation, the messages in it, including those written by other people, their names and group names, pass through Claude. Of a received file Claude gets only its kind and caption. You are responsible for having the right to use them this way.

## What the plugin runs, sends and fetches

- **AITEH Reach connector** (`https://accounts.aitehglobal.com/mcp/reach`): the only server the plugin talks to.
- **What goes to it:** what is needed for your request, for example names and phone numbers you chose, message texts, the start time.
- **What comes back:** your lists, address book search results, previews, send status and, if you allow it, names, phone numbers and messages from your conversations. These pass through Claude.
- **Sign-in:** with your AITEH account and a second factor, handled by Claude. The plugin stores no sign-in data.
- **Local programs:** none. The plugin holds only text instructions for Claude.
- Nothing else: no telemetry, no other servers.

## Example requests

- "Help me with AITEH Reach."
- "I want to send my customers a holiday greeting."
- "Write to Ana that we meet tomorrow at 10."
- "Attach the offer as a PDF and send it on Friday at 10."
- "What is the status? Who did not get it?"
- "Pause." "Continue." "Stop."
- "Take Ana Pop off the list, she does not want messages."
- "Whom have I not answered?"

## Privacy, license, contact

- License: proprietary, see `LICENSE`.
- Privacy policy, terms and documentation: on the plugin's listing.
- Contact: AITEH, through the support page in the plugin's listing.

---

## Pe scurt, în română

Trimiți mesaje pe WhatsApp clienților tăi, de pe numărul tău, spunându-i lui Claude cui și ce. Nimic nu pleacă fără confirmarea ta. Ai nevoie de un cont AITEH cu abonamentul AITEH Reach (pe bază de invitație) și de numărul tău legat în cont. Serviciul folosește WhatsApp Web, nu este afiliat sau aprobat de WhatsApp ori Meta, iar WhatsApp poate restricționa sau bloca numărul. Claude nu vede nicio conversație până nu îi dai voie la ea. Dacă îi dai voie la una, mesajele din ea, inclusiv ce au scris alți oameni, trec prin Claude. Claude nu răspunde singur niciodată. Pluginul vorbește doar cu conectorul AITEH Reach și nu rulează programe pe calculatorul tău.
