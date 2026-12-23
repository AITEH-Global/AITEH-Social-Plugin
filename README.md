# AITEH Social: pluginul pentru Claude

Marketplace-ul de pluginuri AITEH și pluginul **`aiteh-social`**: agenții de social media ai aplicației AITEH Social, care lucrează în Claude-ul clientului, pe abonamentul lui, și vorbesc cu aplicația prin conectorul ei MCP.

Un singur plugin pentru toți clienții. Pluginul nu conține nicio valoare de brand: la pornire, fiecare agent cere profilul brandului ales cu unealta MCP `get_brand_profile` și lucrează după el (culori, fonturi, logo, outro, stilul tăieturilor, ton, rețele, frecvență).

Marketplace-ul mai conține pluginul **`aiteh-wordpress`**: patru agenți (redactor de conținut, manager de magazin WooCommerce, sănătatea site-ului, SEO) pentru site-urile WordPress administrate de AITEH, prin conectorul AITEH WordPress. Descrierea lui e în `plugins/aiteh-wordpress/README.md`, iar scenariile de test în `tests/aiteh-wordpress/scenarii.md`.

## Ce face

| Skill                    | Ce face                                                                                                                                                                                                        | Unelte MCP folosite                                                                                                                                                                                                                                                                           |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `social-media-video`     | Montează filmarea brută într-un clip vertical (tăieturi, hook, subtitrări, logo, inserturi, outro) în stilul brandului și scrie fișa postării; cu acordul omului, pune clipul în biblioteca brandului ca draft | `list_brands`, `get_brand_profile`, `get_brand_profile_file_url`, `list_files`, `get_file_url`, `open_file_upload`, `register_content`                                                                                                                                                        |
| `social-media-carusel`   | Generează caruselul (PNG 1080×1350 și PDF pentru LinkedIn) în culorile, fonturile și cu logo-ul brandului, plus fișa postării; cu acordul omului, îl pune în bibliotecă ca draft                               | `list_brands`, `get_brand_profile`, `get_brand_profile_file_url`, `list_files`, `get_file_url`, `open_file_upload`, `register_content`                                                                                                                                                        |
| `social-media-publicare` | Programează elementele aprobate pe rețelele conectate, la orele din profil verificate cu rezultatele, și raportează calendarul; mută, anulează și rezolvă postările eșuate la cererea omului                   | `list_brands`, `get_brand_profile`, `list_social_connections`, `list_library_items`, `list_files`, `get_file_url`, `list_content_awaiting_approval`, `list_posts`, `get_best_posting_times`, `schedule_post`, `reschedule_post`, `cancel_post`, `retry_post_target`, `confirm_post_target_published`, `abandon_post_target` |
| `social-media-analist`   | Raportul săptămânal din rezultatele postărilor, trecerea prin conturile de reper și ideile pentru săptămâna următoare                                                                                          | `list_brands`, `get_brand_profile`, `get_post_analytics`, `get_best_posting_times`, `list_posts`                                                                                                                                                                                              |
| `interviu-profil-brand`  | Interviul profilului brandului: întreabă clientul, pe grupe și cu exemple, doar ce lipsește din profil (întâi câmpurile minime) sau ce vrea să schimbe, îi arată rezumatul și salvează grupa după confirmare; logo-ul, fonturile și outro-ul le alege din stocarea legată a contului; interviul întrerupt se reia de unde a rămas | `list_brands`, `get_brand_profile`, `save_brand_profile_group`, `get_brand_profile_file_url`, `list_files`, `get_file_url`, `open_file_upload` |

Fișierele din profil (logo, fonturi, outro) stau în stocarea legată a contului clientului (Google Drive sau SharePoint); profilul ține doar referința `{ storage, fileId, name }`, unde `storage` e id-ul furnizorului ca text (`google_drive`, `sharepoint`), luat de interviu din câmpul `storage` al răspunsului `list_files`. Agentul cere un link de descărcare cu `get_brand_profile_file_url` (un GET fără autentificare, valabil 5 minute), descarcă fișierul imediat în mediul de lucru și dă calea scripturilor. Doar când unealta dă eroare îi cere omului fișierul (iar la stocarea nelegată îi dă linkul de conectare, `connectUrl`).

Filmările brute și imaginile clientului stau în zona aplicației din aceeași stocare. Agenții video și carusele le găsesc cu `list_files` și le descarcă întregi cu `get_file_url` (după `id`, același link de 5 minute); nu le judecă după miniatură (`thumbnailUrl`) și nu i le cer omului din nou decât dacă unealta dă eroare. Interviul folosește `get_file_url` ca să vadă logo-ul ales sau să citească culorile din el, iar publicarea ca să verifice textul față de clip, fără să-l schimbe.

Culorile se citesc după rol (`primary`, `secondary`, `accent`, `text`), textele pe fiecare rețea se scriu în limba din `textsAndTone.languageByNetwork` (altfel `language`), iar pilonii de conținut (`textsAndTone.contentPillars`) dau ideile și etichetarea postărilor în raportul analistului.

Când profilul e incomplet (`complete: false`), agentul spune ce lipsește, propune completarea în aplicație sau în Claude, cu interviul de profil (`interviu-profil-brand`), și merge mai departe cu valorile implicite pentru ce nu e minim. Nu inventează valori de brand.

### Interviul de profil, pas cu pas

1. Clientul cere, de exemplu, „completează profilul brandului”. Claude alege brandul (`list_brands`) și citește profilul (`get_brand_profile`).
2. Spune ce e completat și ce lipsește. Ce e deja completat (și în aplicație) nu se mai întreabă, doar se poate schimba la cerere.
3. Întreabă întâi câmpurile minime (numele și descrierea firmei, logo-ul, culorile, tonul), apoi, dacă clientul vrea, câmpurile opționale lipsă, grupă cu grupă: `company`, `visualIdentity`, `video`, `carousels`, `textsAndTone`, `publishing`.
4. La fiecare grupă arată rezumatul și, după confirmare, salvează cu `save_brand_profile_group`. Salvarea înlocuiește grupa, deci Claude trimite valorile existente plus cele noi.
5. Logo-ul, fonturile și outro-ul se aleg din stocarea legată a contului (`list_files`) sau se urcă acolo (`open_file_upload`); profilul primește referința reală. Fără stocare legată, Claude îi spune clientului s-o lege în aplicație și sare câmpurile cu fișiere.
6. O valoare refuzată de server (de exemplu o culoare care nu e hex sau un rol dublat) e explicată pe înțeles și reîntrebată.
7. Interviul întrerupt se reia de unde a rămas: starea vine din profil (`missingRequired`, `missingOptional`), nu dintr-un fișier local.

## Structura

```text
.claude-plugin/marketplace.json        marketplace-ul „aiteh-plugins”
plugins/aiteh-social/
  .claude-plugin/plugin.json           manifestul pluginului (numele, versiunea, linkurile)
  .claude-plugin/icon.png              iconița din directorul Anthropic (1024 px)
  .mcp.json                            conectorul AITEH Social (HTTP, adresă fixă)
  README.md                            descrierea din directorul Anthropic, cu tot ce rulează, trimite și descarcă pluginul
  LICENSE                              licența proprietară (fonturile rămân sub OFL)
  skills/social-media-video/           SKILL.md, scripts/assemble_video.py, assets/fonts (fontul standard, OFL)
  skills/social-media-carusel/         SKILL.md, scripts/render_carousel.py, assets/fonts, examples/
  skills/social-media-publicare/       SKILL.md
  skills/social-media-analist/         SKILL.md
  skills/interviu-profil-brand/        SKILL.md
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
      "url": "https://social.aitehglobal.com/mcp"
    }
  }
}
```

- Adresa e cea de producție a aplicației, `social.aitehglobal.com` (aceeași trebuie să fie în aplicație, la `MCP_RESOURCE_URL`, și în Accounts, la `OIDC_MCP_RESOURCES`). E fixă, fără variabile de mediu, pentru că directorul Anthropic acceptă doar o adresă `https://` fixă. Pentru teste locale, se pornește Claude Code cu `--plugin-dir` pe o copie a pluginului în care `.mcp.json` are adresa locală (de exemplu `http://localhost:5173/mcp`).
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
- `tests/test_plugin.py`: structura marketplace-ului și a pluginului, frontmatter-ul skill-urilor, doar unelte MCP cunoscute, fișierele din profil prin `get_brand_profile_file_url`, filmările și imaginile clientului din zonă prin `get_file_url`, doar id-urile reale ale furnizorului de stocare (`google_drive`, `sharepoint`, `local` în dezvoltare) și `storage` luat din `list_files`, culorile pe rol, limba pe rețea și pilonii, trimiterea la interviu când profilul e incomplet, interviul (doar ce lipsește, câmpurile minime întâi, grupa întreagă la salvare, starea în profil, fișiere reale din stocare, erorile de validare), fără liniuțe lungi sau medii în texte, fără valori de brand (și un test că verificarea chiar le prinde).

`tools/check_no_brand_values.py` caută în plugin coduri de culoare (hex, ASS, tupluri RGB colorate), nume și date ale unui client anume, „AITEH” în afara numelui produsului și orice referire la Metricool. Se rulează înainte de fiecare versiune.

## Cum se publică o versiune nouă

1. Modificările se fac pe o ramură, cu testele și verificarea de mai sus trecute.
2. În `plugins/aiteh-social/.claude-plugin/plugin.json` crește `version` (de exemplu `0.2.0` → `0.3.0`) și adaugă o notă la „Schimbări”. Versiunea stă doar în `plugin.json`, nu și în `marketplace.json`. Fără versiune nouă, clienții rămân pe copia lor, chiar dacă repo-ul s-a schimbat.
3. Commit, merge în `main`, tag `aiteh-social--v0.3.0`, push.

## Cum ajung actualizările la clienți

- **Claude Code:** pentru un marketplace terț, actualizarea automată e oprită până o pornește clientul (în `/plugin` → Marketplaces → `aiteh-plugins` → auto-update) sau administratorul lui, cu `"autoUpdate": true` în setările gestionate. Fără ea, clientul rulează `/plugin marketplace update aiteh-plugins`. Clientul primește versiunea nouă doar când `version` din `plugin.json` s-a schimbat.
- **claude.ai prin setările organizației:** sincronizarea citește repo-ul, iar versiunea nouă ajunge la membrii organizației.
- Profilul brandului nu ține de plugin: o schimbare de culori, logo sau ton se face în aplicație și se vede de la următoarea rulare a unui agent, fără versiune nouă.

## Schimbări

### 0.2.6

- Interviul și publicarea folosesc și ele `get_file_url`: interviul ca să vadă fișierul ales și să citească culorile din logo, publicarea ca să verifice textul față de clip, fără să schimbe textul aprobat (aceeași schimbare ca 0.2.11 pe ramura `director-fara-scripturi`).

### 0.2.5

- Agenții video și carusele iau filmările brute și imaginile clientului din zona aplicației: `list_files`, apoi `get_file_url` (unealta nouă din aplicația AITEH Social 0.2.3) dă un link de descărcare de 5 minute pentru orice fișier din zonă. Nu mai cer omului un fișier care e deja acolo și nu judecă un clip după miniatură.

### 0.2.1

- Id-urile furnizorului de stocare sunt cele reale, cum le dă aplicația (din AITEH Accounts): `google_drive` și `sharepoint` (`local` doar în dezvoltare), nu un id inventat.
- Interviul ia `storage` pentru referința de fișier din câmpul `storage` al răspunsului `list_files`; nu mai întreabă clientul și nu presupune Google Drive.
- Agenții video și carusele spun că stocarea poate fi Google Drive sau SharePoint și nu depind de furnizor: fișierele vin prin `get_brand_profile_file_url`.

### 0.2.0

- Skill nou, `interviu-profil-brand` (US-P10-05): interviul care completează profilul brandului din Claude, doar cu ce lipsește, grupă cu grupă, cu salvare după confirmare și reluare de unde a rămas.
- Skill-urile urmează contractul final al profilului: culorile pe rol (`primary`, `secondary`, `accent`, `text`), fonturile `{ heading, body }` cu `{ name, file }`, referințele de fișiere cu stocare generică („stocarea legată a contului”).
- Fișierele din profil (logo, fonturi, outro) se descarcă prin `get_brand_profile_file_url` (link de 5 minute); conectorul stocării din sesiune nu mai e folosit, iar omului i se cere fișierul doar când unealta dă eroare.
- `textsAndTone.languageByNetwork`: textul fiecărei rețele se scrie în limba ei; publicarea semnalează limba greșită, nu o traduce.
- `textsAndTone.contentPillars`: ideile video, de carusel și ale analistului pornesc de la piloni, iar analistul etichetează postările cu pilonii din profil.
- Când profilul e incomplet, agenții trimit la aplicație sau la interviul de profil.

### 0.1.0

- Prima versiune (US-P10-03): marketplace-ul `aiteh-plugins`, pluginul `aiteh-social` cu agenții video, carusele, publicare și analist, după profilul brandului.
