# AITEH WordPress

*Versiunea în română e mai jos.*

The Claude plugin for working on your WordPress sites managed by AITEH. It brings the **AITEH WordPress** connector and four agents:

| Agent | What it does | Does it change the site? |
|---|---|---|
| **Content editor** (`redactor-continut`) | Writes posts and pages in the site's tone and saves them as drafts. Changes title, excerpt, address, categories and tags. | Yes, only with your confirmation |
| **Shop manager** (`manager-magazin`) | Today's orders, sales reports, stock, products (WooCommerce). | Order status, order note and stock, only with your confirmation |
| **Site health** (`sanatate-site`) | Versions, plugins with updates, what the site holds. A report with priorities and recommended steps. | No |
| **SEO and content review** (`seo-revizie`) | Concrete proposals: SEO title, meta description, focus keyword, structure, internal links, thin or duplicate content. Reads the fields of Yoast SEO or Rank Math. | SEO title, meta description and focus keyword, only with your confirmation; the content editor applies the rest |

## How the agents work

- **They see only your sites**: the ones your AITEH account has access to and where AITEH turned on "Claude (MCP)".
- **They work with your rights.** Each site decides what you may do by your WordPress role. What you cannot do in wp-admin, you cannot do through Claude.
- **They ask which site** you mean, when you have several and did not say.
- **They change nothing without confirmation.** Before a change they show exactly what changes (the value now and the new one) and, for orders, which email the customer receives. Reading needs no confirmation.
- **They follow the site's instructions**, written by its administrators.
- **They do not work around a refusal.** If the site refuses something, they explain why and stop.
- **They do not invent figures.** Every report says which tool, which site and which period the data comes from.
- **They protect customers' data.** Reports use aggregate figures; names, addresses and phones appear only when the task needs them.
- **They never ask for passwords or keys.**
- Every call is logged on the site, under your name.

## What cannot be done through Claude

There are no tools for: deleting, prices and product editing, payments, refunds, cancelling orders, noindex and the canonical URL, users, plugins, themes, settings. The agents tell you so and point you to wp-admin.

Other current limits:

- The agents read an article's text without its formatting. So the content editor rewrites the text only of articles created in the same conversation; for the others it gives you the new text to paste in the editor.
- The SEO agent sees the SEO fields only on sites with Yoast SEO or Rank Math. It does not see the headings and links inside the text, or traffic data.
- The site health agent does not see server errors, site speed or backups.

## What data the plugin sends

- **It runs no code on your computer** and keeps nothing on it. The plugin holds only instructions for Claude and the connector's address.
- **One server:** Claude's requests go to the AITEH WordPress connector (`https://accounts.aitehglobal.com/mcp/wordpress`). AITEH Accounts checks which sites you have access to and passes the request to the chosen WordPress site, which runs it with your role.
- **What goes to the site:** what Claude asks for your task, for example the id of a post, a report period, or the text of a draft you agreed to save.
- **What comes back:** your site's content (posts, pages, products, orders, versions), which Claude uses in the conversation. Orders can hold customers' personal data; the agents show it only when the task needs it.
- **Sign-in** is with your AITEH account, through OAuth, in the browser. The plugin never sees your password.
- **The log:** every call is written to the site's log, under your name, and kept for 90 days.
- The connector's privacy policy: https://aiteh.net/wordpress-connector/privacy-policy
- The connector's documentation: https://aiteh.net/wordpress-connector

## Installation

### Claude (the app) and Cowork

1. Open the plugins page and add the AITEH marketplace from GitHub: `AITEH-Global/AITEH-Social-Plugin`.
2. Install **AITEH WordPress**.
3. On the plugin's page, under Connectors, press **Connect** next to "aiteh-wordpress" and sign in with your AITEH account.

### Claude Code

```bash
claude plugin marketplace add AITEH-Global/AITEH-Social-Plugin
claude plugin install aiteh-wordpress@aiteh-plugins
```

Then, in a session, type `/mcp`, choose `aiteh-wordpress` and sign in with your AITEH account.

## Signing in

You sign in with your **AITEH account** (accounts.aitehglobal.com), in the browser window Claude opens. The plugin never receives or keeps your password.

If no site appears: your account has no site with "Claude (MCP)" turned on yet. Write to the AITEH team.
If a site appears as unavailable: Claude tells you the reason the site gave.

If you had already added the "AITEH WordPress" connector by hand in Claude, you may see it twice. Keep the plugin's one and remove the other.

## Example requests

**Content editor**
- "Write an article about choosing an accountant for a new company and save it as a draft."
- "Publish the draft 'Invoicing guide' tomorrow at 9."
- "Change the title of post 124."

**Shop manager**
- "Which orders do I have today?"
- "Sales report for November."
- "Which products are out of stock?"
- "Complete order 1532."

**Site health**
- "How is my site doing?"
- "Which plugins have updates?"

**SEO and content review**
- "Review the article 'How to write a business plan'."
- "Which are the weakest posts in the Guides category?"

You can also call an agent by name: `/aiteh-wordpress:redactor-continut`, `/aiteh-wordpress:manager-magazin`, `/aiteh-wordpress:sanatate-site`, `/aiteh-wordpress:seo-revizie`.

---

# AITEH WordPress (română)

Pluginul pentru Claude cu care lucrezi pe site-urile tale WordPress administrate de AITEH. Aduce conectorul **AITEH WordPress** și patru agenți:

| Agent | Ce face | Schimbă ceva pe site? |
|---|---|---|
| **Redactor de conținut** (`redactor-continut`) | Scrie articole și pagini în tonul site-ului și le salvează ca ciornă. Schimbă titlul, rezumatul, adresa, categoriile și etichetele. | Da, doar cu confirmarea ta |
| **Manager de magazin** (`manager-magazin`) | Comenzile de azi, rapoarte de vânzări, stocuri, produse (WooCommerce). | Starea comenzii, nota comenzii și stocul, doar cu confirmarea ta |
| **Sănătatea site-ului** (`sanatate-site`) | Versiuni, pluginuri neactualizate, ce ține site-ul. Raport cu priorități și pași recomandați. | Nu |
| **SEO și revizie de conținut** (`seo-revizie`) | Propuneri concrete: titlu SEO, meta descriere, cuvânt-cheie, structură, linkuri interne, conținut slab sau duplicat. Citește câmpurile din Yoast SEO sau Rank Math. | Titlul SEO, meta descrierea și cuvântul-cheie, doar cu confirmarea ta; restul îl aplică redactorul |

## Cum lucrează agenții

- **Văd doar site-urile tale.** Adică site-urile la care ai acces cu contul AITEH și pe care AITEH a pornit „Claude (MCP)”.
- **Lucrează cu drepturile tale.** Fiecare site hotărăște ce ai voie după rolul tău din WordPress. Ce nu poți face în wp-admin nu poți face nici prin Claude.
- **Întreabă pe ce site lucrezi**, dacă ai mai multe și nu ai spus.
- **Nu schimbă nimic fără confirmare.** Înainte de o schimbare îți arată exact ce se schimbă (valoarea de acum și cea nouă) și, la comenzi, ce email primește clientul. Citirea se face fără confirmare.
- **Respectă instrucțiunile site-ului**, scrise de administratorii lui.
- **Nu ocolesc un refuz.** Dacă site-ul refuză ceva, îți explică de ce și se opresc.
- **Nu inventează cifre.** Fiecare raport spune din ce unealtă, de pe ce site și pe ce perioadă vin datele.
- **Protejează datele clienților.** Rapoartele folosesc cifre agregate; numele, adresele și telefoanele apar doar când sarcina le cere.
- **Nu cer parole sau chei.**
- Fiecare apel se scrie în jurnalul site-ului, pe numele tău.

## Ce nu se poate face prin Claude

Nu există unelte pentru: ștergeri, prețuri și editarea produselor, plăți, rambursări, anulări de comenzi, noindex și adresa canonică, utilizatori, pluginuri, teme, setări. Agenții îți spun asta și te trimit în wp-admin.

Alte limite de acum:

- Agenții citesc textul unui articol fără formatare. De aceea redactorul rescrie textul doar la articolele create în aceeași conversație; la celelalte îți dă textul nou ca să-l pui tu în editor.
- Agentul SEO vede câmpurile de SEO doar pe site-urile cu Yoast SEO sau Rank Math. Nu vede titlurile și linkurile din text și nici date de trafic.
- Agentul de sănătate nu vede erorile serverului, viteza site-ului sau copiile de siguranță.

## Ce date trimite pluginul

- **Nu rulează cod pe calculatorul tău** și nu păstrează nimic pe el. Pluginul conține doar instrucțiuni pentru Claude și adresa conectorului.
- **Un singur server:** cererile lui Claude merg la conectorul AITEH WordPress (`https://accounts.aitehglobal.com/mcp/wordpress`). AITEH Accounts verifică la ce site-uri ai acces și trimite cererea site-ului WordPress ales, care o execută cu rolul tău.
- **Ce pleacă spre site:** ce cere Claude pentru sarcina ta, de exemplu id-ul unui articol, o perioadă de raport sau textul unei ciorne pe care ai acceptat s-o salvezi.
- **Ce vine înapoi:** conținutul site-ului tău (articole, pagini, produse, comenzi, versiuni), pe care Claude îl folosește în conversație. Comenzile pot conține date personale ale clienților; agenții le arată doar când sarcina le cere.
- **Autentificarea** se face cu contul AITEH, prin OAuth, în browser. Pluginul nu vede parola.
- **Jurnalul:** fiecare apel se scrie în jurnalul site-ului, pe numele tău, și se păstrează 90 de zile.
- Politica de confidențialitate a conectorului: https://aiteh.net/ro/conector-wordpress/politica-de-confidentialitate
- Documentația conectorului: https://aiteh.net/ro/conector-wordpress

## Instalare

### Claude (aplicația) și Cowork

1. Deschide pagina de pluginuri și adaugă marketplace-ul AITEH din GitHub: `AITEH-Global/AITEH-Social-Plugin`.
2. Instalează **AITEH WordPress**.
3. Pe pagina pluginului, la Connectors, apasă **Connect** la „aiteh-wordpress” și intră cu contul AITEH.

### Claude Code

```bash
claude plugin marketplace add AITEH-Global/AITEH-Social-Plugin
claude plugin install aiteh-wordpress@aiteh-plugins
```

Apoi, într-o sesiune, scrie `/mcp`, alege `aiteh-wordpress` și intră cu contul AITEH.

## Autentificare

Intri cu **contul AITEH** (accounts.aitehglobal.com), în fereastra de browser pe care o deschide Claude. Pluginul nu primește și nu păstrează parola ta.

Dacă nu apare niciun site: contul tău nu are încă un site cu „Claude (MCP)” pornit. Scrie-i echipei AITEH.
Dacă un site apare ca indisponibil: Claude îți spune motivul primit de la site.

Dacă aveai deja conectorul „AITEH WordPress” adăugat de mână în Claude, s-ar putea să-l vezi de două ori. Păstrează-l pe cel al pluginului și scoate-l pe celălalt.

## Exemple de cereri

**Redactor de conținut**
- „Scrie un articol despre cum alegi un contabil pentru un SRL nou și salvează-l ca ciornă.”
- „Publică ciorna «Ghid de facturare» mâine la 9.”
- „Schimbă titlul articolului 124.”

**Manager de magazin**
- „Ce comenzi am azi?”
- „Raport de vânzări pentru noiembrie.”
- „Ce produse nu mai sunt pe stoc?”
- „Finalizează comanda 1532.”

**Sănătatea site-ului**
- „Cum stă site-ul meu?”
- „Ce pluginuri au actualizări?”

**SEO și revizie de conținut**
- „Revizuiește articolul «Cum îți faci un plan de afaceri».”
- „Care sunt cele mai slabe articole din categoria Ghiduri?”

Poți chema un agent și pe nume: `/aiteh-wordpress:redactor-continut`, `/aiteh-wordpress:manager-magazin`, `/aiteh-wordpress:sanatate-site`, `/aiteh-wordpress:seo-revizie`.

## Pentru echipa AITEH

```text
.claude-plugin/plugin.json     manifestul (nume, versiune, descriere)
.mcp.json                      conectorul AITEH WordPress (HTTP, OAuth cu contul AITEH)
skills/reguli-comune/          regulile tuturor agenților și catalogul uneltelor, într-un singur loc
skills/redactor-continut/      agentul redactor
skills/manager-magazin/        agentul de magazin
skills/sanatate-site/          agentul de sănătate
skills/seo-revizie/            agentul SEO
```

- **Regulile comune stau doar în `reguli-comune`.** Un agent nu le repetă și nu le slăbește; își descrie doar treaba lui.
- **Un agent nou** = un folder nou în `skills/`, cu: o singură responsabilitate, „Step 0” care încarcă `aiteh-wordpress:reguli-comune`, uneltele lui, fluxul, ce livrează. Adaugă-l în secțiunea 12 din `reguli-comune` și în acest README.
- **O unealtă nouă în `aiteh-mcp`** = un rând nou în catalogul din `reguli-comune` (secțiunea 10) și pașii din agentul care o folosește.
- Instrucțiunile din skill-uri sunt în engleză; descrierile și acest README sunt în română și engleză. Agenții răspund în limba omului.
- Verificare: `claude plugin validate plugins/aiteh-wordpress --strict`. Test local: `claude --plugin-dir plugins/aiteh-wordpress`.
- Scenariile de test sunt în `tests/aiteh-wordpress/scenarii.md`, la rădăcina repo-ului.
