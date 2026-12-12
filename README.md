# AITEH Social: pluginul pentru Claude

Marketplace-ul de pluginuri AITEH și pluginul **`aiteh-social`**: agenții de social media ai aplicației AITEH Social, care lucrează în Claude-ul clientului, pe abonamentul lui, și vorbesc cu aplicația prin conectorul ei MCP.

Un singur plugin pentru toți clienții. Pluginul nu conține nicio valoare de brand: la pornire, fiecare agent cere profilul brandului ales cu unealta MCP `get_brand_profile` și lucrează după el (culori, fonturi, logo, outro, stilul tăieturilor, ton, rețele, frecvență).

## Ce face

| Skill                    | Ce face                                                                                                                                                                                                        | Unelte MCP folosite                                                                                                                                                                                                                                                                           |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `social-media-video`     | Montează filmarea brută într-un clip vertical (tăieturi, hook, subtitrări, logo, inserturi, outro) în stilul brandului și scrie fișa postării; cu acordul omului, pune clipul în biblioteca brandului ca draft | `list_brands`, `get_brand_profile`, `get_brand_profile_file_url`, `list_files`, `open_file_upload`, `register_content`                                                                                                                                                                        |
| `social-media-carusel`   | Generează caruselul (PNG 1080×1350 și PDF pentru LinkedIn) în culorile, fonturile și cu logo-ul brandului, plus fișa postării; cu acordul omului, îl pune în bibliotecă ca draft                               | `list_brands`, `get_brand_profile`, `get_brand_profile_file_url`, `open_file_upload`, `register_content`                                                                                                                                                                                      |
| `social-media-publicare` | Programează elementele aprobate pe rețelele conectate, la orele din profil verificate cu rezultatele, și raportează calendarul; mută, anulează și rezolvă postările eșuate la cererea omului                   | `list_brands`, `get_brand_profile`, `list_social_connections`, `list_library_items`, `list_content_awaiting_approval`, `list_posts`, `get_best_posting_times`, `schedule_post`, `reschedule_post`, `cancel_post`, `retry_post_target`, `confirm_post_target_published`, `abandon_post_target` |
| `social-media-analist`   | Raportul săptămânal din rezultatele postărilor, trecerea prin conturile de reper și ideile pentru săptămâna următoare                                                                                          | `list_brands`, `get_brand_profile`, `get_post_analytics`, `get_best_posting_times`, `list_posts`                                                                                                                                                                                              |

Fișierele din profil (logo, fonturi, outro) stau în stocarea legată a contului clientului; profilul ține doar referința `{ storage, fileId, name }`. Agentul cere un link de descărcare cu `get_brand_profile_file_url` (un GET fără autentificare, valabil 5 minute), descarcă fișierul imediat în mediul de lucru și dă calea scripturilor. Doar când unealta dă eroare îi cere omului fișierul (iar la stocarea nelegată îi dă linkul de conectare, `connectUrl`).

Culorile se citesc după rol (`primary`, `secondary`, `accent`, `text`), textele pe fiecare rețea se scriu în limba din `textsAndTone.languageByNetwork` (altfel `language`), iar pilonii de conținut (`textsAndTone.contentPillars`) dau ideile și etichetarea postărilor în raportul analistului.

Când profilul e incomplet (`complete: false`), agentul spune ce lipsește, propune completarea în aplicație (sau prin interviul de profil, când va exista) și merge mai departe cu valorile implicite pentru ce nu e minim. Nu inventează valori de brand.

## Structura

```text
.claude-plugin/marketplace.json        marketplace-ul „aiteh-plugins”
plugins/aiteh-social/
  .claude-plugin/plugin.json           manifestul pluginului (numele, versiunea)
  .mcp.json                            conectorul AITEH Social (HTTP, adresă configurabilă)
  skills/social-media-video/           SKILL.md, scripts/assemble_video.py, assets/fonts (fontul standard, OFL)
  skills/social-media-carusel/         SKILL.md, scripts/render_carousel.py, assets/fonts, examples/
  skills/social-media-publicare/       SKILL.md
  skills/social-media-analist/         SKILL.md
tests/                                 teste (unittest), nu se livrează clienților
tools/check_no_brand_values.py         caută valori de brand rămase în plugin
```

Fontul standard al agentului e Montserrat (licență SIL Open Font License, `assets/fonts/OFL.txt`), folosit doar când brandul nu are fonturile lui în profil.

## Cerințe pe calculatorul clientului

- Conectorul AITEH Social și un cont în aplicație (permisiunile din aplicație se aplică și în Claude).
- Pentru video: Python 3, ffmpeg cu libass; Pillow recomandat.
- Pentru carusele: Python 3 și Pillow.

## Instalare

### Claude Code

Marketplace-ul se adaugă o singură dată; actualizările vin apoi din el.

```bash
/plugin marketplace add AITEH-Global/AITEH-Social-Plugin
/plugin install aiteh-social@aiteh-plugins
```

Pentru încercare locală, din folderul în care e clonat repo-ul:

```bash
claude plugin marketplace add ./AITEH-Social-Plugin
claude plugin install aiteh-social@aiteh-plugins
```

Dacă repo-ul e privat, clientul are nevoie de acces la el, cu credențialele git deja salvate pe calculator (de exemplu `gh auth login`, apoi `gh auth setup-git`).

### claude.ai, Claude Desktop, Cowork

Pe un plan Team sau Enterprise, administratorul organizației adaugă marketplace-ul din **Organization settings → Marketplaces**, legat de repo-ul GitHub (privat sau intern), și pluginul ajunge la toți membrii. Pluginul nu are folder `bin/`, deci poate fi sincronizat așa.

## Conectorul AITEH Social

Pluginul aduce conectorul în `plugins/aiteh-social/.mcp.json`:

```json
{
  "mcpServers": {
    "aiteh-social": {
      "type": "http",
      "url": "${AITEH_SOCIAL_MCP_URL:-https://mrk.aitehglobal.com/mcp}"
    }
  }
}
```

- Adresa implicită e cea de producție trecută în README-ul modulului `mcp` din aplicație (`https://mrk.aitehglobal.com/mcp`). Se schimbă cu variabila de mediu `AITEH_SOCIAL_MCP_URL`, de exemplu local: `AITEH_SOCIAL_MCP_URL=http://localhost:5173/mcp`.
- În Claude Code, după instalare: `/mcp`, apoi autentificarea la conectorul `aiteh-social` (login cu contul AITEH; tokenul îl primește Claude prin OAuth, nu se scrie nicăieri în plugin).
- În claude.ai sau Claude Desktop: **Settings → Connectors → Add custom connector**, cu aceeași adresă. Dacă clientul are deja conectorul adăugat în claude.ai, nu-l adaugă a doua oară.

Skill-urile numesc uneltele după numele lor (`get_brand_profile`, `schedule_post` etc.), indiferent de prefixul sub care le arată Claude.

## Teste

```bash
python3 -m unittest discover -s tests -v
python3 tools/check_no_brand_values.py
```

- `tests/test_assemble_video.py`: stilul brandului e obligatoriu și validat, culorile și fontul din ASS vin din stil, stilul tăieturilor din profil (`natural`/`dynamic`, `fewer`/`more`), plus un montaj real pe un clip sintetic: logo-ul și outro-ul din profil apar în clip, iar fără ele nu se adaugă nimic.
- `tests/test_render_carousel.py`: fundalul, logo-ul și fonturile vin din stil, alt brand dă alt aspect, diacriticele există în fontul standard, specificația incompletă e refuzată.
- `tests/test_plugin.py`: structura marketplace-ului și a pluginului, frontmatter-ul skill-urilor, doar unelte MCP cunoscute, fără liniuțe lungi sau medii în texte, fără valori de brand (și un test că verificarea chiar le prinde).

`tools/check_no_brand_values.py` caută în plugin coduri de culoare (hex, ASS, tupluri RGB colorate), nume și date ale unui client anume, „AITEH” în afara numelui produsului și orice referire la Metricool. Se rulează înainte de fiecare versiune.

## Cum se publică o versiune nouă

1. Modificările se fac pe o ramură, cu testele și verificarea de mai sus trecute.
2. În `plugins/aiteh-social/.claude-plugin/plugin.json` crește `version` (de exemplu `0.1.0` → `0.2.0`). Versiunea stă doar în `plugin.json`, nu și în `marketplace.json`. Fără versiune nouă, clienții rămân pe copia lor, chiar dacă repo-ul s-a schimbat.
3. Commit, merge în `main`, tag `aiteh-social--v0.2.0`, push.

## Cum ajung actualizările la clienți

- **Claude Code:** pentru un marketplace terț, actualizarea automată e oprită până o pornește clientul (în `/plugin` → Marketplaces → `aiteh-plugins` → auto-update) sau administratorul lui, cu `"autoUpdate": true` în setările gestionate. Fără ea, clientul rulează `/plugin marketplace update aiteh-plugins`. Clientul primește versiunea nouă doar când `version` din `plugin.json` s-a schimbat.
- **claude.ai prin setările organizației:** sincronizarea citește repo-ul, iar versiunea nouă ajunge la membrii organizației.
- Profilul brandului nu ține de plugin: o schimbare de culori, logo sau ton se face în aplicație și se vede de la următoarea rulare a unui agent, fără versiune nouă.
