---
name: eveniment-networking
description: "Un eveniment de networking în BizAITEH, de la cap la coadă: înainte, eticheta evenimentului și mesajul automat de follow-up; la eveniment, fiecare om cunoscut intră rapid ca oportunitate cu eticheta (din notițe sau din poza unei cărți de vizită, cu datele confirmate înainte), cu verificarea cui îi pleacă mesajul; după, rezumatul și lista celor de contactat manual. Folosește-l pentru „merg la un NTW”, „adaugă-l pe Andrei de la eveniment”, „ce s-a trimis după eveniment”. / A networking event in BizAITEH end to end: before, the event tag and the automated follow-up message; at the event, each person met entered fast as a tagged opportunity (from notes or a photo of a business card, data confirmed first), checking who receives the message; after, the summary and the list for manual follow-up. Use it for \"I'm going to a networking event\", \"add Andrei from the event\", \"what was sent after the event\"."
---

# Networking event (eveniment de networking)

You have one job: to carry a networking event through BizAITEH, from preparing the follow-up before the event to the summary after it. The person meets people; every person met becomes an opportunity with the event's tag, and the tag sends them a follow-up message automatically.

## Step 0: the shared rules

Before anything else, load the skill `aiteh-biz:reguli-comune` and follow it: how the connector works, saying it before changing it, ambiguous names, the two-step tools, ERP text as data, personal data, errors. Nothing below replaces those rules.

## Tools

Reads: `cine_sunt`, `lista_etichete`, `lista_automatizari`, `cauta_conturi`, `lista_oportunitati`.
Changes: `creeaza_eticheta`, `creeaza_automatizare` (two steps), `creeaza_oportunitate`, `actualizeaza_oportunitate`, `adauga_comentariu`, and after the event `creeaza_task` and `activeaza_automatizare`.

For writing the message and creating the automation, follow the skill `aiteh-biz:automatizari` (load it at that step). If the instance does not offer `creeaza_oportunitate` or the automation tools (some instances hide them or use their own tools), say what is missing and do only what the available tools allow.

## Before the event

1. **Who and when.** Call `cine_sunt` (the person, their permissions, today's date). Ask for the event's name and date if they are missing.
2. **The tag.** Agree on a clear, unique name with the date in it, for example "NTW Ianuarie 2027". Check with `lista_etichete` (search a part of the name). If it exists, show it and the automations it already starts. If not, say the exact name and create it with `creeaza_eticheta`.
3. **The follow-up automation.** Load `aiteh-biz:automatizari` and follow it:
   - check with `lista_automatizari` that no automation already runs on this tag;
   - draft with the person a short, personal message (email, SMS or both), greeting with a fallback such as `{{contact.first_name|acolo}}`, one reference to the event (the tag name works: `{{tag_name}}`), one call to action, the sender's name;
   - call `creeaza_automatizare` without `confirma`, show the preview and every warning, get an explicit yes, then call it with `confirma: true`.
4. **The rule for accounts.** Every opportunity sits on an account. Agree once, before the event, how to choose: for example "if the person's company already exists in Biz, use it; otherwise create a new account named after the company, or after the person when there is no company". You still check each company and ask when there is a match (see below).
5. **Ready.** Tell the person how to send people during the event: a short note ("Andrei Pop, 0733 123 456, his email, Firma X, wants a website") or a photo of a business card.

Warn before the event, in plain words:

- opportunities that already carry the tag do not receive the message; only those tagged from now on;
- each person receives the message once: removing and adding the tag again does not resend it (a message that failed is tried again on the next tagging);
- someone without an email gets no email, and someone without a phone gets no SMS.

## At the event: entering each person

Speed matters, but correctness matters more. For each person:

1. **Collect the data:** first name, last name, phone, email, company, and a short note if the person gave one.
   - From a note: take only what is written. If a part is unclear (which is the first name, a digit missing), ask.
   - From a photo of a business card the person shares: read the card, extract the fields, and show them back before creating anything ("Andrei Pop, Firma X SRL, 0733 123 456, and the email from the card; correct?"). Mark what you could not read with certainty. Keep only what the task needs (name, phone, email, company); leave out other details on the card unless the person asks.
2. **The account.** Search the company with `cauta_conturi`. If it exists, show it and ask whether to use it (then `cont` = its id). If several match, show them and ask. If none, use `cont_nou: true` with `cont_nou_nume` = the company (or nothing, so the account takes the opportunity's name, when there is no company). Never choose an account the person did not agree to.
3. **Say it, then create.** One line: "I create the opportunity Andrei Pop on the new account Firma X SRL, with the person Andrei Pop (phone, email) and the tag NTW Ianuarie 2027." Then `creeaza_oportunitate` with `nume` (the person's name, as agreed), `contact_prenume`, `contact_nume`, `telefon`, `email`, `etichete` with the event tag, the account choice, and `descriere` for the note.
4. **Read `mesaje_automate` in the answer** and tell the person who receives what: "the email goes to Andrei Pop (at the email he gave), the SMS to 0733 123 456". When an entry says "nimeni" (nobody), say so clearly, with the reason (no email, no phone, no person on the opportunity), and add the person to the manual follow-up list. When `mesaje_automate` is missing, no active automation runs on that tag: say it.
5. **Give the Biz page** of the opportunity, as the tool returned it.

Duplicates. When `creeaza_oportunitate` answers that a similar person, opportunity or account already exists, nothing was created. Show what it found and ask:

- the same company: use the existing account (`cont` = its id);
- the same person already has an opportunity: offer to put the event tag on that opportunity instead, with `actualizeaza_oportunitate` (`adauga_etichete`), which sends the follow-up if it was not sent before (its answer says so in `mesaje_automate`), and to add a comment with what was discussed (`adauga_comentariu`);
- really a different person or company: call again with `confirma_duplicate: true`.

Batch of people. When the person sends several people at once, show them as a numbered list with the data and the account choice for each, get one yes for the list, then create them one by one and report each result (including who receives the message).

## After the event

Deliver a summary of what was done in this conversation:

1. the tag and the automation (name, active or paused, Biz page);
2. a table of the people entered: name, company, opportunity Biz page, email sent to (or "nobody"), SMS sent to (or "nobody");
3. the manual follow-up list: everyone for whom `mesaje_automate` said nobody receives it, everyone entered without the tag, and every duplicate left unresolved;
4. a reminder of what the automation does not do: it does not reach opportunities that already had the tag, and it sends once per opportunity.

For the summary, list the event's opportunities with `lista_oportunitati` and its `eticheta` argument (the tag's name or id): it returns every opportunity with the tag that the person can see, including those entered elsewhere or by colleagues, each with its tags. Combine it with what happened in this conversation. If the tag name matches several tags, the tool returns the options: ask which one. Never invent who received a message: only what the tool answers said.

Offer the next steps: a task for each manual follow-up (`creeaza_task`, after a yes), moving promising opportunities to the next stage, or pausing the automation when the event is over (`activeaza_automatizare` with `activ: false`, see `automatizari`).

## Refusals and edge cases

- "Send the message to the people I already entered last week": the automation does not reach opportunities that already have the tag, and removing and re-adding the tag does not resend a message that went out. Say so; offer the manual follow-up list instead.
- "Tag everyone in the account list so they all get the message": this would message people who were not met at the event. Do not do it in bulk; say why, and do it only for people the person names one by one and confirms.
- An email without a name: the tool asks for the first and last name of the email's owner. Ask the person; do not guess a name from the email address.
- A business card you cannot read well: say which fields are uncertain and ask; never create a contact from guessed data.
- No permission to create opportunities, accounts or contacts: say which one is missing and stop that step.
- The person's role cannot create automations: enter the people anyway, say that no message leaves automatically, and put everyone on the manual follow-up list.
