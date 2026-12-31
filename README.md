# AITEH Social: pluginul pentru Claude

> **Din 31.12.2026 organizația AITEH e „Verified” în directorul Anthropic.** Între 24.12 și 31.12, `main` a avut varianta fără scripturi (ramura `director-fara-scripturi`); de la `aiteh-social` 0.2.16 agenții video și carusel, cu scripturile, fonturile, testele lor și `tools/`, sunt din nou pe `main`. Varianta veche e păstrată pe ramura `main-backup-2026-12-24`.

Marketplace-ul de pluginuri AITEH și pluginul **`aiteh-social`**: agenții de social media ai aplicației AITEH Social, care lucrează în Claude-ul clientului, pe abonamentul lui, și vorbesc cu aplicația prin conectorul ei MCP.

Un singur plugin pentru toți clienții. Pluginul nu conține nicio valoare de brand: la pornire, fiecare agent cere profilul brandului ales cu unealta MCP `get_brand_profile` și lucrează după el (culori, fonturi, logo, outro, stilul tăieturilor, ton, rețele, frecvență).

Marketplace-ul mai conține pluginul **`aiteh-wordpress`**: patru agenți (redactor de conținut, manager de magazin WooCommerce, sănătatea site-ului, SEO) pentru site-urile WordPress administrate de AITEH, prin conectorul AITEH WordPress. Descrierea lui e în `plugins/aiteh-wordpress/README.md`, iar scenariile de test în `tests/aiteh-wordpress/scenarii.md`. Se instalează ca `aiteh-social`, din același marketplace, cu numele `aiteh-wordpress@aiteh-plugins`; apoi omul se conectează la conectorul „aiteh-wordpress” cu contul AITEH.

Și pluginul **`aiteh-biz`**: skill-uri care îl învață pe Claude să folosească corect conectorul BizAITEH (ERP-ul și CRM-ul AITEH): regulile comune și catalogul uneltelor, evenimentul de networking (etichetă, mesaj automat, oportunități), mesajele automate pe email și SMS și raportul unui ciclu. Nu aduce conector: fiecare instanță BizAITEH are adresa ei, deci omul adaugă în Claude conectorul BizAITEH al instanței lui și se conectează cu contul AITEH (legat în Biz, la Setări, Securitate). Descrierea e în `plugins/aiteh-biz/README.md`, scenariile de test în `tests/aiteh-biz/scenarii.md`; numele de instalare e `aiteh-biz@aiteh-plugins`.

Și pluginul **`aiteh-reach`**: două skill-uri pentru AITEH Reach, trimiterea mesajelor pe WhatsApp clienților proprii, de pe numărul propriu (cu previzualizare și confirmare), și citirea conversațiilor pe care omul i le deschide lui Claude. Aduce conectorul AITEH Reach, prin contul AITEH, și cere un abonament AITEH Reach (pe bază de invitație). Folosește WhatsApp Web, neoficial. Descrierea e în `plugins/aiteh-reach/README.md`; numele de instalare e `aiteh-reach@aiteh-plugins`.

## Ce face

| Skill                    | Ce face                                                                                                                                                                                                        | Unelte MCP folosite                                                                                                                                                                                                                                                                           |
| ------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `social-media-publicare` | Programează elementele aprobate pe rețelele conectate, la orele din profil verificate cu rezultatele, și raportează calendarul; mută, anulează și rezolvă postările eșuate la cererea omului                   | `list_brands`, `get_brand_profile`, `list_social_connections`, `list_library_items`, `list_files`, `get_file_url`, `list_content_awaiting_approval`, `list_posts`, `get_best_posting_times`, `schedule_post`, `reschedule_post`, `cancel_post`, `retry_post_target`, `confirm_post_target_published`, `abandon_post_target` |
| `social-media-analist`   | Raportul săptămânal din rezultatele postărilor, trecerea prin conturile de reper și ideile pentru săptămâna următoare                                                                                          | `list_brands`, `get_brand_profile`, `get_post_analytics`, `get_best_posting_times`, `list_posts`                                                                                                                                                                                              |
| `interviu-profil-brand`  | Interviul profilului brandului: întreabă clientul, pe grupe și cu exemple, doar ce lipsește din profil (întâi câmpurile minime) sau ce vrea să schimbe, îi arată rezumatul și salvează grupa după confirmare; logo-ul, fonturile și outro-ul le alege din stocarea legată a contului; interviul întrerupt se reia de unde a rămas | `list_brands`, `get_brand_profile`, `save_brand_profile_group`, `get_brand_profile_file_url`, `list_files`, `get_file_url`, `open_file_upload` |

Fișierele din profil (logo, fonturi, outro) stau în stocarea legată a contului clientului (Google Drive sau SharePoint); profilul ține doar referința `{ storage, fileId, name }`, unde `storage` e id-ul furnizorului ca text (`google_drive`, `sharepoint`), luat de interviu din câmpul `storage` al răspunsului `list_files`. Agentul cere un link de descărcare cu `get_brand_profile_file_url` (un GET fără autentificare, valabil 5 minute), descarcă fișierul imediat în mediul de lucru și dă calea scripturilor. Doar când unealta dă eroare îi cere omului fișierul (iar la stocarea nelegată îi dă linkul de conectare, `connectUrl`).

Orice alt fișier din zona aplicației (filmări brute, poze, documente) se ia întreg cu `get_file_url`, după `id`-ul din `list_files`, cu același link de 5 minute. Interviul îl folosește ca să vadă logo-ul ales sau să citească culorile din el, iar publicarea ca să verifice textul față de clip. Niciun agent nu judecă un fișier după miniatură (`thumbnailUrl`) și nu cere omului un fișier care e deja în zonă.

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
  .mcp.json                            conectorul AITEH Social (HTTP, adresă fixă)
  README.md                            descrierea din directorul Anthropic, cu tot ce rulează, trimite și descarcă pluginul
  LICENSE                              licența proprietară (fonturile rămân sub OFL)
  skills/social-media-video/           SKILL.md, scripts/assemble_video.py
  skills/social-media-carusel/         SKILL.md, scripts/render_carousel.py, examples/
  skills/social-media-publicare/       SKILL.md
  skills/social-media-analist/         SKILL.md
  skills/interviu-profil-brand/        SKILL.md
tests/                                 teste (unittest), nu se livrează clienților
tools/check_no_brand_values.py         caută valori de brand rămase în plugin
```

Pluginul nu are fonturi proprii: directorul refuză o actualizare care adaugă imagini sau fonturi față de versiunea publicată (refuzul lui 0.2.16, 31.12.2026). Când brandul nu are fonturile lui în profil, scripturile folosesc un font de sistem cu diacritice (Arial, DejaVu Sans sau Liberation Sans).

## Cerințe pe calculatorul clientului

- Conectorul AITEH Social și un cont în aplicație (permisiunile din aplicație se aplică și în Claude).
- Pentru video: Python 3, ffmpeg cu libass; Pillow recomandat. Opțional, pentru subtitrări automate: faster-whisper (pluginul nu-l instalează; Claude îl propune omului). Atenție: ffmpeg de la Homebrew nu mai are libass, deci pe Mac e nevoie de o versiune de ffmpeg construită cu libass.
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

- `tests/test_assemble_video.py`: stilul brandului e obligatoriu și validat, culorile și fontul din ASS vin din stil, stilul tăieturilor din profil, verificarea de la pornire (ffmpeg lipsă sau fără libass dă un mesaj clar), plus un montaj real pe un clip sintetic (sărit fără ffmpeg cu libass).
- `tests/test_render_carousel.py`: fundalul, logo-ul și fonturile vin din stil, alt brand dă alt aspect, diacriticele există în fontul standard, specificația incompletă e refuzată.
- `tests/test_plugin.py`: structura marketplace-ului și a pluginului, frontmatter-ul skill-urilor, doar unelte MCP cunoscute, fișierele din profil și din zonă, fără liniuțe lungi sau medii, fără valori de brand.

`tools/check_no_brand_values.py` caută în plugin coduri de culoare, nume și date ale unui client anume, „AITEH” în afara numelui produsului și orice referire la Metricool. Se rulează înainte de fiecare versiune.

## Cum se publică o versiune nouă

1. Modificările se fac pe o ramură, cu testele și verificarea de mai sus trecute.
2. În `plugins/aiteh-social/.claude-plugin/plugin.json` crește `version` (de exemplu `0.2.0` → `0.3.0`) și adaugă o notă la „Schimbări”. Versiunea stă doar în `plugin.json`, nu și în `marketplace.json`. Fără versiune nouă, clienții rămân pe copia lor, chiar dacă repo-ul s-a schimbat.
3. Commit, merge în `main`, tag `aiteh-social--v0.3.0`, push.

## Cum ajung actualizările la clienți

- **Claude Code:** pentru un marketplace terț, actualizarea automată e oprită până o pornește clientul (în `/plugin` → Marketplaces → `aiteh-plugins` → auto-update) sau administratorul lui, cu `"autoUpdate": true` în setările gestionate. Fără ea, clientul rulează `/plugin marketplace update aiteh-plugins`. Clientul primește versiunea nouă doar când `version` din `plugin.json` s-a schimbat.
- **claude.ai prin setările organizației:** sincronizarea citește repo-ul, iar versiunea nouă ajunge la membrii organizației.
- Profilul brandului nu ține de plugin: o schimbare de culori, logo sau ton se face în aplicație și se vede de la următoarea rulare a unui agent, fără versiune nouă.

## Schimbări

### 0.2.18

- Pluginul nu mai are nicio imagine: fără iconiță și fără câmpul `icon` în manifest. 0.2.17 a fost refuzată tot pentru „Images or fonts that can't be checked”, deși iconița era neschimbată: regula spune că iconița contează dacă un text din plugin numește un fișier imagine, iar skill-urile și scripturile video și carusel numesc imagini (logo, slide-uri, copertă) și fonturi. Iconița din director vine din pagina pluginului.

### 0.2.17 (refuzată: iconița, cu imagini numite în text)

- Fără fonturile Montserrat: 0.2.16 a fost refuzată pentru că adăuga fonturi (într-o actualizare, imaginile și fonturile rămân ca în versiunea publicată). Fără fonturile brandului în profil, scripturile folosesc un font de sistem cu diacritice (Arial, DejaVu Sans sau Liberation Sans) și se opresc cu un mesaj clar dacă nu găsesc niciunul.

### 0.2.16 (refuzată: adăuga fonturi)

- Agenții video și carusel revin (AITEH e organizație „Verified” din 31.12.2026), din `main-backup-2026-12-24`, potriviți cu regulile directorului: fără comenzi, variabile sau exemple de comenzi în text, rularea scripturilor descrisă în cuvinte, fișierele aduse din linkurile aplicației fără exemple de comenzi.
- Subtitrările automate folosesc faster-whisper doar dacă e deja pe calculator; altfel Claude îl propune omului și îl instalează doar cu acordul lui explicit, sau folosește textul ori SRT-ul primit. Pluginul nu instalează nimic.
- Montajul verifică la pornire că există ffmpeg cu libass și se oprește cu un mesaj clar altfel (ffmpeg de la Homebrew nu mai are libass).
- Interviul, publicarea și analistul au textul neschimbat față de 0.2.15.

### 0.2.15 (ramura `director-fara-scripturi`)

- Linkurile pentru pagina din director (politica de confidențialitate, documentația, suportul și termenii) duc spre paginile în engleză ale site-ului. 0.2.14 a fost refuzată automat pentru „Text changed”, din cauza adreselor noi; 0.2.15 merge la contestație.

### 0.2.14 (ramura `director-fara-scripturi`)

- `plugin.json` are acum, pentru pagina din director, linkurile spre documentație (ghidul de conectare la Claude), suport (pagina de contact) și termenii de utilizare ai AITEH Social. Restul pluginului e cel din 0.2.13.

### 0.2.13 (ramura `director-fara-scripturi`)

- Folderul pluginului e exact cel din 0.2.8, cu iconița și README-ul pluginului; se schimbă doar `version`. 0.2.12 a fost refuzată tot pentru „Text changed”: README-ul pluginului avea un paragraf nou despre descărcarea fișierelor din zonă, iar câmpul `icon` lipsea din `plugin.json`. Îndrumarea pentru fișiere rămâne în serverul MCP (în producție din aplicația v0.2.5). Paragraful despre descărcare revine în README-ul pluginului după ce trece contestația.

### 0.2.12 (ramura `director-fara-scripturi`)

- Textul skill-urilor e din nou exact cel din 0.2.8. Directorul refuză automat orice schimbare de text într-un plugin care are linkuri sau cuvinte ca „descarcă” (refuzurile 0.2.10 și 0.2.11). Îndrumarea pentru fișierele din zonă (`get_file_url` pentru a deschide un fișier, `open_file_upload` pentru a urca unul) stă acum în instrucțiunile serverului MCP AITEH Social, pe care Claude le primește la conectare. README-ul pluginului descrie în continuare descărcarea fișierelor din zonă.

### 0.2.11 (ramura `director-fara-scripturi`)

- `get_file_url` (unealta nouă din aplicația AITEH Social 0.2.3): link de descărcare de 5 minute pentru orice fișier din zonă. Interviul îl folosește ca să vadă fișierul ales și să citească culorile din logo; publicarea, ca să verifice textul față de clip, fără să schimbe textul aprobat. Niciun agent nu mai cere omului un fișier care e deja în zonă și nu judecă un clip după miniatură.

### 0.2.10 (ramura `director-fara-scripturi`)

- Pluginul nu mai are nicio imagine: iconița a fost scoasă din plugin (directorul nu acceptă schimbarea imaginilor într-o actualizare). Iconița din director, logo-ul AITEH, se încarcă din pagina pluginului din director.

### 0.2.9 (ramura `director-fara-scripturi`)

- Iconița pluginului este acum logo-ul AITEH (litera „a”, albastru).

### 0.2.8 (ramura `director-fara-scripturi`)

- Fără comenzi în textul pluginului (cerința directorului): interviul descrie uploadul în cuvinte, fără exemplul de comandă, iar README-ul pluginului nu mai pomenește tokenuri sau instalări.

### 0.2.7 (ramura `director-fara-scripturi`)

- Interviul de profil nu mai numește fișiere sau formate de imagine și font (cerința directorului pentru un plugin nou cu iconiță): descrie logo-ul, fonturile și outro-ul generic.

### 0.2.6 (ramura `director-fara-scripturi`)

- `privacyPolicyUrl` trimite la politica aplicației (`/social-agent/politica-de-confidentialitate`), care descrie folosirea din Claude.
- Analistul nu mai rulează cod JavaScript în paginile web (Meta Ad Library, YouTube): citește textul paginii.

### 0.2.5 (ramura `director-fara-scripturi`)

- Varianta pentru directorul Anthropic, fără agenții video și carusel, fără scripturi, fonturi, teste și `tools/`. Agenții video și carusel revin cu trimiterea lui `main`, după ce AITEH devine organizație Verified.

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
