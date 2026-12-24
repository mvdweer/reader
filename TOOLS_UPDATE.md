# Toolpagina’s onderhouden

Controleer Obsidian, Readwise en Drafts eenmaal per week op zaterdagochtend,
binnen de bestaande Reader-taak in Europe/Amsterdam. De artikelselectie behoudt
woensdag en zaterdag. Maak geen nieuwe planning.
Lees dit bestand samen met de bestaande instructies voor de artikelselectie.

## Bronnen en selectie

- Obsidian: https://obsidian.md/changelog/ en https://obsidian.md/help/.
  Onderscheid openbare releases, early access, desktop, mobiel en betaalde diensten.
- Readwise: https://docs.readwise.io/changelog is het volledige wekelijkse
  overzicht; https://blog.readwise.io/ biedt grotere productaankondigingen.
  Onderscheid Reader (volledige documenten), Highlights (markeringen en reviews)
  en Books. Het oudere https://readwise.io/changelog is niet volledig voor Reader.
- Drafts: https://docs.getdrafts.com/changelog/ en https://docs.getdrafts.com/.
  Gebruik versienummers als releasedatums ontbreken. Verzin geen datums.
- Open iedere geselecteerde officiële bron. Gebruik eigen Nederlandse tekst,
  korte samenvattingen en geverifieerde HTTPS-links.
- Geef voorrang aan nieuwe mogelijkheden met gevolgen voor lezen, schrijven,
  kennisopbouw en de koppeling met Obsidian.
- Deel updates redactioneel in als major, navigation of fix. Menuverplaatsingen
  verdienen een eigen item met de nieuwe plek en, indien geverifieerd, de oude.
  Herclassificeer reparaties niet als nieuwe functie. Gebruik “docent” en “student”.
- Schrijf bij elke update wat de gebruiker ermee kan. Vermeld platform,
  versie, Pro-eisen, uitrol of apparaatbeperkingen waar relevant.
- Houd belangrijke recente wijzigingen zichtbaar; verwijder verouderde items
  waar nodig. Presenteer bestaande functies in het functieoverzicht, niet als nieuw.
- Bewaar stabiele les-ID’s zodat persoonlijke voortgang niet verloren gaat.
  Werk lessen bij als menupaden veranderen. De oefeningen zijn eigen suggesties.
- Werk checkedAt per tool alleen bij na een geslaagde inhoudelijke controle.
  Noteer onbereikbare bronnen in checkNote; laat bij volledige zoekuitval de vorige
  inhoud en datum intact. De datum van de artikelselectie staat los van toolcontrole.

## Bouwen en publiceren

Werk tools.json bij en voer python3 scripts/build.py uit. Controleer met
node scripts/verify.cjs index.html, node scripts/verify_tools.cjs en
python3 -m unittest discover -s scripts -p 'test_*.py' -v.
Publiceer via de bestaande GitHub/Antagonist-route en alleen bij inhoudelijke
wijzigingen. Wijzigingen uitsluitend aan een controledatum vragen geen publicatie.
Controleer na afloop alle zeven publieke pagina’s. Geef aan wanneer lokale
synchronisatie door ontbrekende computerverbinding niet kon worden uitgevoerd.

De homepage en drie toolpagina’s worden gebouwd en gecontroleerd door dezelfde
workflow. Geen wijzigingen aan hostingdoel, secrets of planning zijn nodig.

## Historische basis en wekelijkse aanvullingen

De eerste opzet behandelt 24 december 2023 tot en met 24 december 2026.
tools.json bevat hiervoor history, coverageStart en coverageEnd per tool.
Bewaar dit als historische basis. Vul nieuwe weken aan in updates met datum of
versie, categorie, betekenis voor de gebruiker en een officiële bron. Verplaats
oudere relevante updates later naar history; gooi de driejaarsbasis niet weg.
Geef wekelijks kort aan welke grote veranderingen, menuwijzigingen en relevante
reparaties zijn toegevoegd. Meld ook wanneer er geen relevante nieuwe wijzigingen
zijn. Neem geen toekomstige plannen op als al beschikbare functies.


De updateoverzichten blijven rechtstreeks bereikbaar vanaf tools.html:
- tools-updates-drie-jaar.html: historische basis en recente releases.
- tools-updates-laatste-maand.html: gedateerde wijzigingen in de laatste kalendermaand; ongedateerde releases staan apart.
Behoud beide overzichten naast de functiepagina’s en minicursussen.
