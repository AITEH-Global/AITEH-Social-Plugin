# Pluginurile AITEH pentru Claude: reguli de lucru

Repo-ul ține marketplace-ul `aiteh-plugins` și pluginurile `aiteh-social`, `aiteh-wordpress`, `aiteh-biz` și `aiteh-reach`. Notele de mai jos sunt pentru oricine (om sau Claude) schimbă ceva aici.

## Ramuri

- `main` e ramura implicită și e **urmărită de directorul Anthropic**: orice commit împins aici e preluat și scanat ca versiune nouă. Nu împinge lucruri neterminate pe `main`.
- Pentru `aiteh-social`, directorul a urmărit `director-fara-scripturi` până pe 31.12.2026, când a fost trecut pe `main`. Un push făcut înainte de schimbarea ramurii nu e preluat după ea: e nevoie de un push nou (sau de verificarea periodică, cam la 6 ore).
- Din 24.12.2026, `main` a avut varianta fără scripturi, cât timp organizația AITEH nu era „Verified”. AITEH e „Verified” din 31.12.2026; agenții video și carusel revin în `aiteh-social` 0.2.16. Varianta veche e păstrată pe `main-backup-2026-12-24`.
- La fiecare release se ridică `version` din `plugin.json` al pluginului schimbat.
- Validarea din portal ține pentru un singur commit: după un push, se apasă din nou Validate.

## Înainte de orice push pe `main`

```bash
claude plugin validate plugins/<plugin> --strict
claude plugin validate . --strict
```

- Fără `.DS_Store` sau `Thumbs.db` în repo: blochează trimiterea.
- Cod care rulează pe calculatorul omului doar ca scripturi pe care un skill îi spune lui Claude să le ruleze (scripturile video și carusel). Fără hook-uri, fără `bin/`.
- Imaginile și fonturile rămân exact cele din versiunea publicată, sau se scot toate: o actualizare care adaugă, schimbă sau scoate doar o parte din ele e refuzată (0.2.16, cu fonturile Montserrat). Iconița contează și ea dacă un text din plugin numește un fișier imagine (0.2.17), de aceea de la 0.2.18 `aiteh-social` nu mai are nicio imagine; iconița din director vine din pagina pluginului.
- Pluginul nu instalează nimic: fără instalări de pachete la rulare (directorul le refuză chiar și la organizațiile „Verified”). Un pachet npm sau PyPI ar intra doar fixat pe versiune, cu fișierul de blocare al versiunilor în plugin, și ar trimite pluginul la verificarea unui om.
- Testele scripturilor: `python3 -m unittest discover -s tests` și `python3 tools/check_no_brand_values.py`. Testele de montaj real se sar fără ffmpeg cu libass (ffmpeg de la Homebrew nu mai are libass).
- Fără liniuțe lungi sau medii în texte (regula repo-ului).

## Directorul Anthropic: ce cere

Sursa: https://claude.com/docs/directory/publish și paginile legate (`/docs/plugins/submit`, `/docs/plugins/pre-submission-checklist`, `/docs/connectors/building/submission`, `/docs/connectors/building/review-criteria`), citite pe 24.12.2026. Regulile se pot schimba: recitește paginile înainte de o trimitere nouă.

### Cine trimite

- Planuri Pro, Max, Ultra, Team sau Enterprise; la Team și Enterprise trimite un Owner.
- Cel mult 10 trimiteri în 24 de ore pe organizație; ciornele și trimiterile retrase se numără.
- Prima organizație care trimite un folder de plugin îl ține. **Repo-ul și folderul nu se mai pot schimba după trimitere.**
- „Verified” se cere din Help and appeals > Request verified (plan plătit și domeniu dovedit; decide un om de la Anthropic). Deblochează pachete npm/PyPI fixate pe versiune în pluginuri și conectori cu URL per client.

### Plugin (Submit new > plugin)

Pași: Source (repo, calea pluginului, ramura sau tag-ul, apoi Validate), Content, Listing, Data handling, Compliance, Review and submit.

- Repo-ul trebuie să fie public până la publicare.
- `plugin.json`: `name` cu litere mici, cifre și cratime, cel mult 64 de caractere; se verifică și `displayName`, `description`, `author.name`, `version`, `license` (sau un fișier LICENSE).
- README de cel puțin 40 de cuvinte, de preferat `README.md`. **Textul lui apare ca descriere în director**, deci începutul contează. Trebuie să spună ce face pluginul și ce date trimite.
- Iconiță în `plugin.json` și `privacyPolicyUrl` când pluginul vorbește cu un server: le cere pagina Source din portal. `privacyPolicyUrl`, `documentationUrl`, `supportUrl` apar la validare ca „Unrecognized field”; sunt câmpuri de listare și rămân.
- Limite: cel mult 512 fișiere, fișiere text sub 256 KiB, fișier de plugin sub 5 MiB, repo sub 50 MiB arhivat.
- Server MCP la distanță doar cu `https://`; niciun secret în fișiere.
- Rezultatele verificărilor: Blocks (nu poți trimite), Will be refused (versiunea e refuzată după trimitere), Policy hold (o citește un om), Warning, Note.
- Scanarea de siguranță caută trimiteri de date nedeclarate, cod ascuns și schimbări de permisiuni. Tot ce face pluginul se descrie în README.
- Data handling întreabă: date personale (citite sau stocate), trimiteri către alte servicii decât conectorii declarați, cât se păstrează datele, dacă e pentru sub 18 ani.
- Versiuni noi: directorul verifică ramura urmărită periodic (în portal scria „about every 6 hours”) sau la push, dacă e legată aplicația Claude GitHub. „Auto-publish passing versions” publică singur versiunile care trec.
- O versiune nouă refuzată nu atinge versiunea publicată. Contestația („Appeal this decision”) se face o singură dată pe decizie și **înainte** de a edita sau retrimite.

### Conector MCP (Submit new > MCP connector)

- Se pornește de la un conector adăugat în Claude cu adresa de **producție** și conectat. Lista de unelte se citește din contul celui care trimite, deci în producție trebuie să existe cel puțin un site cu pachetele dorite pornite.
- Listing: nume până la 100 de caractere, one-liner până la 200, descriere până la 2000, 1-5 categorii, documentație, politică de confidențialitate, suport. Slug-ul e definitiv după publicare.
- Fiecare unealtă **trebuie** să aibă `annotations.title` și hint-ul potrivit (`readOnlyHint: true` la citire, `destructiveHint: true` la modificare sau ștergere).
- Descrierile uneltelor spun ce face unealta, nu cum să se poarte Claude: „Describe what the tool does, and don't tell Claude how to behave.” Fără îndemnuri de tip „ask the person”, fără trimiteri la alte unelte, fără text ascuns.
- Fiecare unealtă se încearcă înainte de trimitere (MCP Inspector sau conector în Claude); pasul Test & launch cere confirmarea.
- Compliance are șapte bife obligatorii: ghidurile, API proprii, fără transfer de bani, fără generare de imagini/video/audio cu AI, descrieri fără instrucțiuni, fără colectare de date din conversație peste necesar, documentație publică.
- Politica de confidențialitate lipsă sau incompletă duce la respingere imediată.
- Pentru conectorii cu autentificare, recenzentul cere pe email acces de test. Escaladări: mcp-review@anthropic.com.

### Verificarea de politică a textului (a refuzat aiteh-wordpress 0.1.2 pe 24.12.2026)

Verificarea e automată, caută cuvinte și se aplică tuturor fișierelor din folderul pluginului, inclusiv README și `plugin.json`. În folderul unui plugin nu se scriu:

- pași de instalare, comenzi de terminal sau de descărcare, nume de manageri de pachete, blocuri de cod cu comenzi;
- variabile de tip `$NUME` și `${...}`;
- nume de fișiere de setări, de secrete, de hook-uri sau de agenți (de exemplu fișierul de conectori al pluginului, manifestul, `CLAUDE.md`);
- opțiuni de linie de comandă ale Claude Code, comenzi cu slash, pași care pornesc alt agent AI;
- coduri de caractere HTML și linkuri care nu sunt `[text](adresă)` simple.

Adresele web nu opresc un plugin nou. După publicare pot opri o actualizare, dacă nu stau doar în README-ul pluginului, în changelog, în licență sau în câmpuri de link din manifest. Deci: fără adrese web în skill-uri.

Modelul de README care a trecut e cel de la `aiteh-social`: ce face, cerințe, ce rulează, trimite și aduce, confidențialitate, un rezumat în română. Instrucțiunile de instalare și notele pentru echipă stau în afara folderului pluginului (README-ul repo-ului și acest fișier).

## aiteh-wordpress: cum e construit

- `skills/reguli-comune` ține regulile tuturor agenților și catalogul uneltelor, într-un singur loc. Un agent nu le repetă și nu le slăbește.
- Un agent nou = un folder nou în `skills/`, cu o singură responsabilitate, „Step 0” care încarcă regulile comune, uneltele lui, fluxul și ce livrează. Se adaugă în secțiunea 12 din regulile comune și în README-ul pluginului.
- O unealtă nouă în `aiteh-mcp` = un rând nou în catalogul din regulile comune (secțiunea 10) și pașii din agentul care o folosește.
- Instrucțiunile din skill-uri sunt în engleză; descrierile skill-urilor sunt în română și engleză.
- Scenariile de test: `tests/aiteh-wordpress/scenarii.md`.

## aiteh-biz: cum e construit

- De la 0.2.0, pluginul aduce conectorul BizAITEH, `https://accounts.aitehglobal.com/mcp/biz`: gateway-ul din AITEH Accounts care duce fiecare apel la instanța aleasă (argumentul `instanta`, unealta `instante_biz`). Conectorul propriu al unei instanțe merge în continuare; regulile din `reguli-comune` 1a se aplică doar gateway-ului.
- Nu se pune pe `main` până nu e gateway-ul în producție: directorul încearcă uneltele conectorului.
- Același tipar ca `aiteh-wordpress`: `skills/reguli-comune` (regulile și catalogul uneltelor conectorului, secțiunea 10), plus `eveniment-networking`, `automatizari`, `raport-ciclu`, fiecare cu „Step 0”.
- Sursa adevărului pentru unelte e codul conectorului din Biz (`app/Domains/Mcp/`); o unealtă nouă = un rând nou în catalog. Uneltele proprii ale unei instanțe nu se numesc în plugin.
- Scenariile de test: `tests/aiteh-biz/scenarii.md`.

## aiteh-reach: cum e construit

- Conectorul e `https://accounts.aitehglobal.com/mcp/reach`, din AITEH Accounts; uneltele lui sunt sursa adevărului (`docs/reach-api.md` în repo-ul Accounts).
- Pagina AITEH Reach din Accounts dă același plugin ca zip, cu adresa mediului ei. După fiecare versiune nouă de aici, în Accounts se rulează `npx tsx scripts/reach-plugin-files.ts <acest repo>`.
- Folosește WhatsApp Web, neoficial. La trimiterea spre director, bifa „API proprii sau pe care ai voie să le folosești” trebuie răspunsă cinstit; nu ascunde legătura neoficială.
- Paginile din manifest (politica, termenii, documentația) trebuie să fie publicate înainte de trimitere.

## Starea trimiterilor AITEH (24.12.2026)

- `aiteh-social`: publicat ca plugin și ca conector MCP (`social.aitehglobal.com`). O versiune mai nouă a pluginului a fost refuzată de politica directorului; motivul nu a fost încă citit („See what to fix”).
- `aiteh-wordpress`, conectorul MCP `https://accounts.aitehglobal.com/mcp/wordpress`: publicat în director pe 24.12.2026. A fost publicat cu sugestia „Missing title annotation” deschisă la toate uneltele și cu îndemnuri de comportament în descrierile din `aiteh-mcp`; cele două reparații (în gateway-ul din Accounts și în `aiteh-mcp`) rămân de făcut, fiindcă criteriile le cer.
- `aiteh-wordpress`, pluginul: publicat în director pe 24.12.2026, live la versiunea 0.1.3 (commit f78da71), din acest repo, folderul `plugins/aiteh-wordpress`, ramura `main`. Versiunea 0.1.2 fusese refuzată de verificarea de politică a textului (comenzi și pași de instalare în README). Repo-ul și folderul nu se mai pot schimba.
- Linkuri publice în directorul Claude: pluginul AITEH WordPress la https://claude.ai/customize/plugins/id/b65f4d81-144c-439f-8a1a-3bca3fa6e1db%40anthropic-plugin-directory?via=directory și conectorul AITEH WordPress la https://claude.ai/directory/aiteh-wordpress (din „Copy public link”, 24.12.2026).
- Paginile conectorului WordPress: https://aiteh.net/wordpress-connector (documentație) și https://aiteh.net/wordpress-connector/privacy-policy.
