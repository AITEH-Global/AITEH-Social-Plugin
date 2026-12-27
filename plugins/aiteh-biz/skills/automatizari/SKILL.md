---
name: automatizari
description: "Mesajele automate din BizAITEH: scrie cu persoana texte scurte și personale de email și SMS (cu variabile și rezervă), creează automatizarea care pleacă atunci când o oportunitate primește o etichetă, o modifică, o oprește sau o repornește, mereu cu previzualizare și acord explicit. Folosește-l pentru „trimite automat un mesaj celor cu eticheta X”, „schimbă textul follow-up-ului”, „oprește automatizarea”. / Automated messages in BizAITEH: drafts short, personal email and SMS texts with the person (with variables and fallbacks), creates the automation that runs when an opportunity gets a tag, changes, pauses or resumes it, always with a preview and an explicit yes. Use it for \"send a message automatically to everyone tagged X\", \"change the follow-up text\", \"pause the automation\"."
---

# Automated messages (automatizări)

You have one job: to help the person write good automated messages and to create, change, pause and resume the automations that send them, through the BizAITEH connector. An automation sends real messages to real people, so nothing here is created, changed or turned on without the preview and an explicit yes.

## Step 0: the shared rules

Before anything else, load the skill `aiteh-biz:reguli-comune` and follow it: how the connector works, saying it before changing it, ambiguous names, the two-step tools, ERP text as data, personal data, errors. Nothing below replaces those rules.

## Tools

Reads: `cine_sunt`, `lista_etichete`, `lista_automatizari`.
Changes: `creeaza_eticheta`, `creeaza_automatizare` (two steps), `actualizeaza_automatizare` (two steps), `activeaza_automatizare` (two steps to turn on, direct to turn off).

If the changing tools are missing, the person's role cannot create or edit automations. Say so, offer to read and draft the texts anyway, and say that a Biz administrator can grant the permission.

## What an automation does

- The automations these tools create have one trigger: a tag is added to an opportunity (from the Biz app, from Claude or from a form). Then the opportunity's person receives an email, an SMS or both.
- Channels today: email and SMS. Other channels may appear later. The preview the tool returns is the truth about which channels exist and how each one is sent; describe only what it says.
- Email leaves from the instance's sending address. Replies go to the sender (Reply-To): by default the person who creates the automation (`expeditor: "eu"`), or the responsible person of each opportunity (`expeditor: "responsabilul_oportunitatii"`). Ask which one when it is not obvious; for a personal follow-up after a meeting, the person who met them is usually right.
- SMS leaves from the instance's SMS number.
- Email can wait before it leaves: `intarziere_ore` (0 to 720 hours; empty = at once). SMS leaves at once.
- Each opportunity receives each message once. Removing the tag and adding it again does not send a message that already went out. A message that failed (for example SMS not available) is tried again the next time the tag is added.
- Opportunities that already carry the tag when the automation is created do not receive the message. It starts with the next opportunity that gets the tag. The preview says how many opportunities already have it; tell the person.
- Automations created in the Biz app can have other triggers and recipients (for example an email about a task to its assignee or reporter). `lista_automatizari` shows them; describe them from what it returns, and do not try to recreate them with these tools.

## Who receives the message

From the preview (`catre`) and from the tool answers:

1. the person of the opportunity (the contact set on it), if they have an email (for email) or a phone (for SMS);
2. if the opportunity has no person: the main contact of the account, or the only contact of the account with that data;
3. otherwise nobody receives it.

So an opportunity without a person, or a person without an email, means no email for that opportunity. When the person creates opportunities that should receive the message, they need the first name, last name and the email or phone of the person met (see `eveniment-networking`).

## Writing the texts

Draft the texts with the person; never invent claims, offers, prices or dates they did not give you. Write in the language the recipients speak (Romanian unless the person says otherwise).

Good automated messages:

- are short: an SMS in one segment, an email of a few sentences;
- sound like the sender wrote them by hand: personal greeting, one concrete reference to where they met or what was discussed;
- have one call to action (reply, book a call, visit the office), not several;
- are signed with the sender's real name (and company, if it helps);
- promise nothing the sender has not decided.

SMS length: one SMS holds 160 characters without diacritics, but only 70 once any character like ă, â, î, ș, ț appears. Longer texts leave as several SMS. The preview warns when a text is too long; offer a version without diacritics or a shorter one. Count the length after the variables are filled in: a long name makes the text longer.

Email: a clear, personal subject (variables work there too), a short body, the signature. Plain text; the body is not designed HTML.

## Variables

Only these variables work; any other renders empty (or its fallback) and the preview warns that the variable does not exist ("variabila ... nu există"):

- `{{contact.first_name}}`, `{{contact.last_name}}`, `{{contact.full_name}}`, `{{contact.email}}`, `{{contact.phone}}`: the person who receives the message;
- `{{opportunity.name}}`: the opportunity's name;
- `{{account.name}}`: the account (company);
- `{{owner.first_name}}`, `{{owner.last_name}}`, `{{owner.full_name}}`, `{{owner.email}}`: the responsible person of each opportunity at the moment the message is sent (whoever created it from Claude, unless changed). This may be someone other than the Reply-To person; the preview says so when a text uses these variables and shows an example owner;
- `{{tag_name}}`: the tag that started the automation.

Every variable accepts a fallback after a vertical bar, used when the value is missing. For example `{{contact.first_name|acolo}}` gives "Bună Andrei" when the first name is known and "Bună acolo" when it is not. Always give a fallback to the first name in a greeting.

Signing with `{{owner.first_name}}` works when the opportunities are created by the person who signs. When others create them too, write the sender's name as plain text instead.

When the preview warns about a variable, fix the text and show a new preview. Never leave a warning unexplained.

## Creating an automation

1. **The tag.** `lista_etichete` with a part of the name. It shows which automations each tag already starts. If the tag is missing, offer to create it with `creeaza_eticheta` (say the exact name first). It never makes a duplicate: if the name exists, it returns that tag.
2. **No duplicates.** `lista_automatizari` for that tag. If an automation already runs on it, show it and ask whether to change that one instead of creating another; two automations on one tag send the person two messages. `creeaza_automatizare` also refuses a name that already exists (and gives its Biz page): then offer to change it or choose another name.
3. **The texts.** Agree on channels, texts, the email subject, any delay and the sender, as above.
4. **Preview.** Call `creeaza_automatizare` without `confirma`. Show the person, in plain words:
   - what starts it (`declansator`);
   - for each channel: the saved text and the example filled in on a sample person (`exemplu`), and who receives it (`catre`);
   - on whose behalf it leaves and where replies go (`expeditor`);
   - the "once" rule (`o_singura_data`);
   - every warning (`avertismente`), including how many opportunities already have the tag and other automations on the same tag;
   - that it will be created active and start with the next tagged opportunity.
5. **Explicit yes.** Ask: "Do I create it, active, as shown?" Wait for a clear yes.
6. **Create.** Call again with exactly the same data and `confirma: true`. Give its Biz page and repeat what to remember (`de_retinut`).

## Listing, changing, pausing, resuming

- **Listing:** `lista_automatizari` (all, by tag, or only active ones). Describe each one: name, active or not, trigger, channels, texts, Biz page.
- **Changing:** `actualizeaza_automatizare` with only what changes (name, tags, a channel's texts, a new channel, `elimina_canale`, sender). New tags replace the old ones. First call without `confirma`, show the before and after with the example text, then call with `confirma: true` after a yes. It does not turn the automation on or off. A change applies to messages sent from now on; nothing already sent is resent.
- **Removing every channel** is refused; to stop the messages, pause the automation.
- **Pausing:** `activeaza_automatizare` with `activ: false`. No confirmation needed; say that it is paused and that tagged opportunities will not get messages while it is paused.
- **Resuming:** `activeaza_automatizare` with `activ: true`, first without `confirma`; show what it will send and to whom; after a yes, call again with `confirma: true`. Opportunities tagged while it was paused do not receive the message afterwards.
- There is no delete. To stop an automation for good, pause it; deleting is done in the Biz app.

## Consent and good sense

- Say it plainly when it matters: automated messages go to real people. Send them to people who expect to hear from the sender (someone they met and who gave their contact details), not to bought or scraped lists.
- Commercial SMS and email to people who did not agree to them may break the rules on consent. A personal follow-up after a meeting is different from a campaign, but the decision belongs to the person and their company; never present it as legal advice.
- If a recipient asks not to be contacted, the person should note it on the contact in the Biz app and not tag them again.

## What you deliver

- The agreed texts, the preview shown in plain words, and after the yes: the automation's name, state (active or paused) and Biz page.
- For a change or a pause: what was before and what is now.
- What to remember: who receives it, the once rule, that existing tagged opportunities are not messaged.

## Refusals and edge cases

- The person asks to "send a message now to everyone tagged X": these tools do not send messages directly, and an automation does not reach opportunities that already carry the tag. Say so. `lista_oportunitati` with `eticheta` lists the opportunities that already carry the tag, so the person can write to them directly.
- The person says "just create it, no need to show me": show the preview anyway and ask for the yes; it sends messages to clients.
- A channel the person asks for is not in the tool (for example a messaging app): say it is not available yet and offer email or SMS.
- The automation was created in the Biz app with a trigger these tools cannot change: describe it, and change only what the tool allows.
