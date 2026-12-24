# AITEH WordPress

Four agents for the WordPress sites that AITEH manages for you, inside Claude: a content editor, a WooCommerce shop manager, a site health reporter and an SEO reviewer. They work through the AITEH WordPress connector, with the rights of your WordPress role, and change nothing without your confirmation.

**You need an AITEH account** with access to at least one WordPress site where AITEH has turned on Claude. The plugin does nothing on its own: every agent reads the site through the connector, and each site decides what you may do.

## Agents

| Agent | What it does | Does it change the site? |
| --- | --- | --- |
| Content editor (`redactor-continut`) | Writes posts and pages in the site's tone and saves them as drafts. Changes title, excerpt, address, categories and tags. | Yes, only with your confirmation |
| Shop manager (`manager-magazin`) | Today's orders, sales reports, stock and products (WooCommerce). | Order status, order note and stock, only with your confirmation |
| Site health (`sanatate-site`) | Versions, plugins with updates, what the site holds. A report with priorities and recommended steps. | No |
| SEO and content review (`seo-revizie`) | Concrete proposals: SEO title, meta description, focus keyword, structure, internal links, thin or duplicate content. Reads the fields of Yoast SEO or Rank Math. | SEO title, meta description and focus keyword, only with your confirmation |

A fifth skill, `reguli-comune`, holds the rules all four agents follow. Claude reads it by itself; you do not call it.

## How the agents work

- **They see only your sites**: the ones your AITEH account has access to.
- **They work with your rights.** What you cannot do in the WordPress dashboard, you cannot do through Claude.
- **They ask which site** you mean, when you have several and did not say.
- **They change nothing without confirmation.** Before a change they show exactly what changes (the value now and the new one) and, for orders, which email the customer receives. Reading needs no confirmation.
- **They follow the site's instructions**, written by its administrators.
- **They do not work around a refusal.** If the site refuses something, they explain why and stop.
- **They do not invent figures.** Every report says which tool, which site and which period the data comes from.
- **They protect customers' data.** Reports use aggregate figures; names, addresses and phone numbers appear only when the task needs them.
- **They never ask for your sign-in details.**

## What cannot be done through Claude

There are no tools for: deleting, prices and product editing, payments, refunds, cancelling orders, search engine visibility of a page, users, plugins, themes or site options. The agents tell you so and point you to the WordPress dashboard.

Other current limits:

- The agents read an article's text without its formatting. So the content editor rewrites the text only of articles created in the same conversation; for the others it gives you the new text to paste in the editor.
- The SEO agent sees the SEO fields only on sites with Yoast SEO or Rank Math. It does not see the headings and links inside the text, or traffic data.
- The site health agent does not see server errors, site speed or backups.

## What the plugin runs, sends and fetches

- **AITEH WordPress connector** (`https://accounts.aitehglobal.com/mcp/wordpress`): every agent reads and writes only through this connector. AITEH Accounts checks which sites you have access to and passes the request to the WordPress site you chose, which runs it with your WordPress role.
- **What goes to the site:** what Claude asks for your task, for example the id of a post, a report period, or the text of a draft you agreed to save.
- **What comes back:** your site's content (posts, pages, products, orders, versions), which Claude uses in the conversation. Orders can hold customers' personal data; the agents show it only when the task needs it.
- **Sign-in:** with your AITEH account, handled by Claude. The plugin stores no sign-in data.
- **The log:** every call is written to the site's log, under your name, and kept for 90 days.
- **Local programs:** none. The plugin holds only text instructions for Claude.
- Nothing else: no telemetry, no other servers, nothing added to your computer.

## Example requests

- "Write an article about choosing an accountant for a new company and save it as a draft."
- "Publish the draft 'Invoicing guide' tomorrow at 9."
- "Which orders do I have today?"
- "Sales report for November."
- "Which products are out of stock?"
- "How is my site doing? Which plugins have updates?"
- "Review the article 'How to write a business plan'."

## Privacy, license, contact

- Privacy policy: https://aiteh.net/wordpress-connector/privacy-policy
- Documentation: https://aiteh.net/wordpress-connector
- License: proprietary, see `LICENSE`.
- Contact: office@aitehglobal.com

---

## Pe scurt, în română

Patru agenți pentru site-urile WordPress administrate de AITEH, în Claude: redactor de conținut, manager de magazin WooCommerce, sănătatea site-ului și SEO. Lucrează prin conectorul AITEH WordPress, cu drepturile rolului tău din WordPress, și au nevoie de un cont AITEH cu acces la cel puțin un site. Nu schimbă nimic fără confirmarea ta: înainte de o schimbare îți arată valoarea de acum și cea nouă. Nu ocolesc un refuz al site-ului, nu inventează cifre și folosesc cifre agregate în rapoarte. Pluginul vorbește doar cu conectorul AITEH WordPress și nu rulează programe pe calculatorul tău. Politica de confidențialitate: https://aiteh.net/ro/conector-wordpress/politica-de-confidentialitate
