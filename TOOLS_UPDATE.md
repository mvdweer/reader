# Minicursussen en toolupdates onderhouden

De leesselectie blijft op woensdag- en zaterdagochtend verschijnen via de bestaande
Reader-taak in Europe/Amsterdam. Controleer toolupdates eenmaal per week, alleen
op zaterdagochtend. Maak geen nieuwe planning of hostingroute.

## Indeling

- tools.html heet Minicursussen en bevat uitsluitend de drie minicursussen.
- obsidian.html, readwise.html en drafts.html houden de bestaande functies,
  lessen, oefeningen en stabiele voortgang-ID’s.
- obsidian-updates.html, readwise-updates.html en drafts-updates.html hebben
  bovenaan ruimte voor nieuwe weekoverzichten, daaronder Updates 2026-12,
  daaronder de bestaande terugblik over drie jaar.
- De oude gezamenlijke update-URL’s blijven verwijzen naar de eigen updatepagina’s.

## Vaste overzichten niet aanpassen

De bestaande tools.json-velden updates, history, coverageStart en coverageEnd
vormen de vaste overzichten. updates wordt getoond als Updates 2026-12, inclusief
alle reeds geselecteerde oudere en ongedateerde wijzigingen. Geen maandfilter,
geen herindeling naar releasedatum, geen nieuwe uitzonderingsuitleg hierover.
Verplaats, verwijder of herschrijf deze items niet. Ook de driejaarsbasis blijft
inhoudelijk ongewijzigd. Bestaande bronverwijzingen blijven behouden. De controle
scripts/archives.sha256.json bewaakt dit; wijzig deze referentie niet zonder een
nieuwe expliciete opdracht van de gebruiker.

## Nieuwe weekoverzichten

Open officiële bronnen en voeg uitsluitend relevante, nog niet opgenomen nieuwe
wijzigingen toe aan weeklyUpdates van de betreffende tool. Dit is een lijst van
edities met id, date en updates. Voorbeeld van de structuur (niet als lege editie
opslaan):

```json
{
  "id": "2026-W52",
  "date": "2026-12-26",
  "updates": ["een of meer volledige updateobjecten, zie onder"]
}
```

Gebruik voor id het ISO-weekjaar en ISO-weeknummer van de publicatiedatum.
De kop wordt automatisch Updates jjjj-mm week weeknummer, bijvoorbeeld
Updates 2026-12 week 52. De maand hoort bij date; het weeknummer volgt ISO.
Elke editie moet minstens één update bevatten. Geen relevante nieuwe wijzigingen
betekent: geen editie toevoegen. Een bestaande editie van dezelfde week kan
worden aangevuld, niet gedupliceerd. Nieuwere edities komen boven oudere.

Een updateobject bevat kind (major, navigation of fix), version, date (de
geverifieerde releasedatum, of null als die ontbreekt), title, text, action en
sources (IDs in de bronverzameling van de tool). Geef de betekenis voor het gebruik
weer, plus relevante platform-, versie- of abonnementseisen. Zet nieuwe bronnen
met een unieke ID in sources en overschrijf geen bron-ID uit de vaste overzichten.
De build zet de grote veranderingen vooraan binnen een weekoverzicht. Behoud het
onderscheid tussen nieuwe mogelijkheden, menu’s/bediening en kleine verbeteringen.

Werk checkedAt en checkNote per tool alleen bij na inhoudelijke broncontrole.
Bij volledige zoekuitval blijven de vorige inhoud en datum intact. Een gewijzigde
controledatum alleen is geen reden voor publicatie. Als niets nieuws is gevonden,
meld dat kort in de taakuitkomst; maak daarvoor geen leeg weekoverzicht op de site.
De controledatum van de artikelselectie blijft onafhankelijk van toolcontrole.

## Officiële bronnen

- Obsidian: https://obsidian.md/changelog/ en https://obsidian.md/help/.
  Onderscheid openbaar en early access, desktop en mobiel, en betaalde diensten.
- Readwise: https://docs.readwise.io/changelog en https://blog.readwise.io/.
  Onderscheid Reader, Highlights en Books.
- Drafts: https://docs.getdrafts.com/changelog/ en https://docs.getdrafts.com/.
  Gebruik versienummers als releasedatums ontbreken; verzin geen datums.

Open en lees elke geselecteerde bron. Schrijf korte eigen Nederlandse tekst met
geverifieerde HTTPS-bronlinks. Geef voorrang aan lezen, schrijven, kennisopbouw
en de koppeling met Obsidian. Gebruik docent en student. Presenteer toekomstige
plannen niet als al beschikbare functies. Houd les-ID’s stabiel als lessen later
op verzoek worden aangepast.

## Bouwen en publiceren

Voer python3 scripts/build.py uit, node scripts/verify.cjs index.html,
node scripts/verify_tools.cjs en
python3 -m unittest discover -s scripts -p 'test_*.py' -v.
Publiceer via de bestaande GitHub/Antagonist-route en alleen bij inhoudelijke
wijzigingen. scripts/deploy.py bevat de expliciete lijst van tien HTML-pagina’s.
Alle tien worden na publicatie via HTTPS vergeleken. Meld ontbrekende lokale
synchronisatie als de projectcomputer niet beschikbaar is; de bestaande GitHub-
fallback blijft bruikbaar. Geen nieuwe website, repository of planning maken.
