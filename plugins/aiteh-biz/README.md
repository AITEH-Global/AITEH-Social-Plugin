# AITEH Biz

Teaches Claude to work correctly with BizAITEH, AITEH's ERP and CRM: accounts, contacts, opportunities, projects, tasks, sprints, comments, tags and automated follow-up messages. It adds three workflows: a networking event end to end, writing and managing automated messages, and the client report for a sprint or a maintenance month. It brings the AITEH Biz connector: one connection, through your AITEH account, to every BizAITEH instance you are linked to. Claude works with your Biz permissions in each instance, asks which instance when you have several, and tells you before it changes anything.

**You need a BizAITEH account.** The plugin holds instructions for Claude and the address of the AITEH Biz connector; every action goes through that connector, in the instance you choose.

## Skills

| Skill | What it does | Does it change data in Biz? |
| --- | --- | --- |
| `eveniment-networking` | Before a networking event: the event tag and the automated follow-up message. At the event: each person met becomes an opportunity with the tag, from your notes or a photo of a business card (the data is confirmed with you first), and Claude tells you who receives the message. After: a summary and the list of people to follow up by hand. | Yes: tag, automation, opportunities, accounts, contacts, after you agree |
| `automatizari` | Drafts short, personal email and SMS texts with you, then creates, changes, pauses or resumes the automation that sends them when an opportunity gets a tag. | Yes, only after you see a preview and say yes |
| `raport-ciclu` | The client report for a sprint or a maintenance month, written only from what Biz returns, with the link to the cycle. Closes the active sprint when you ask. | Only closing a sprint, after a preview and your yes |

A fourth skill, `reguli-comune`, holds the rules all of them follow and the list of the connector's tools. Claude reads it by itself; you do not call it. Everyday requests (a task, a comment, an account, a project) follow the same rules.

## Requirements

- A BizAITEH account in your company's instance.
- An AITEH account linked to your Biz user. If you sign in to Biz with your AITEH account, it is linked already; otherwise link it once in Biz, on the security settings page.
- The AITEH Biz connector, which this plugin brings, signed in with your AITEH account (Claude asks you to sign in the first time). It shows every instance where your AITEH account is linked and Claude is turned on by AITEH. Sign-in is handled by Claude and AITEH Accounts; the plugin stores no sign-in data.
- If you already use an instance's own BizAITEH connector, it keeps working; the same rules apply to it.

## How Claude works with Biz

- **It acts as you.** It sees and changes only what you may see and change in Biz. If your role cannot create or edit anything, Claude only reads.
- **It tells you before it changes anything,** and it waits for an explicit yes before closing a sprint or creating, changing or turning on an automation, because those cannot be undone or send messages to your clients.
- **It does not guess.** When a name matches several records, or you have several instances and did not say which, it shows you the options and asks.
- **It keeps instances apart.** Each instance is a different company: Claude names the instance for every change and does not copy data from one instance to another unless you ask for exactly that.
- **It does not delete.** The connector has no delete.
- **It does not invent.** Reports and summaries contain only what Biz returned.
- **It protects personal data.** Phone numbers and emails appear only when the task needs them.

## What the plugin runs, sends and reads

- **AITEH Biz connector** (https://accounts.aitehglobal.com/mcp/biz): the only service the plugin talks to. It is run by AITEH Accounts, which checks your sign-in and passes each call to the instance you chose; the instance applies your Biz permissions. AITEH Accounts keeps a log of each call (who, which instance, which tool, when, the outcome) for 90 days, never the data of the call. Claude reads and writes through its tools, as the signed-in person. Reads: your user and permissions, tasks, accounts, opportunities, projects, cycles, tags, automations. Writes, only after telling you: tasks, projects, accounts, opportunities with their contacts, comments, tags, automations, starting and closing sprints.
- **Automated messages:** an automation you approve sends email (from your instance's sending address, with replies going to the sender) or SMS (from your instance's SMS number) to the person of each opportunity that gets its tag. Biz sends them, not the plugin.
- **Business card photos** you share in the conversation are read by Claude to fill in the contact; only the fields you confirm are saved in Biz.
- **Local programs:** none. The plugin holds only text instructions for Claude.
- Nothing else: no telemetry, no other servers, nothing added to your computer.

## Example requests

- "I'm going to NTW in January: make the tag and a follow-up email."
- "Add Andrei Pop, 0733 123 456, andrei.pop@firmax.ro, Firma X, from the event."
- "Which automations are active? Pause the follow-up for NTW."
- "Make the November report for project Alfa."
- "Close the current sprint of project Beta."

## Privacy, license, contact

- License: proprietary, see `LICENSE`.
- Contact: office@aitehglobal.com

---

## Pe scurt, în română

Pluginul îl învață pe Claude să lucreze corect cu BizAITEH, ERP-ul și CRM-ul AITEH: conturi, oportunități, proiecte, task-uri, sprinturi, comentarii, etichete și mesaje automate. Are trei fluxuri: un eveniment de networking de la cap la coadă (eticheta, mesajul de follow-up, oamenii cunoscuți introduși ca oportunități, din notițe sau din poza unei cărți de vizită), mesajele automate pe email și SMS și raportul pentru client al unui sprint sau al unei luni de mentenanță. Ai nevoie de un cont BizAITEH și de contul AITEH legat de utilizatorul din Biz. Pluginul aduce conectorul AITEH Biz: o singură conexiune, prin contul AITEH, la toate instanțele BizAITEH în care ești legat; când ai mai multe, Claude te întreabă pe care lucrezi și nu amestecă datele lor. Claude lucrează cu drepturile tale din Biz, îți spune înainte ce schimbă, cere un „da” explicit înainte de a închide un sprint sau de a porni o automatizare, nu ghicește, nu șterge și nu inventează. Pluginul vorbește doar cu conectorul BizAITEH și nu rulează programe pe calculatorul tău.
