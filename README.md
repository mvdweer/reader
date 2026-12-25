# Reader

Nederlandse leesselectie over Nederlands hbo, AI en hoger onderwijs, en Zettelkasten.
Doeladres: https://reader.maschavandeweer.nl/ op de eigen webruimte bij Antagonist.
GitHub bewaart de broncode: https://github.com/mvdweer/reader.

## Bouwen en controleren

```sh
python3 scripts/build.py
node scripts/verify.cjs index.html
python3 -m unittest discover -s scripts -p 'test_*.py' -v
node scripts/verify_tools.cjs
```

De website bestaat uit elf zelfstandige HTML-pagina’s. De leesselectie staat
op index.html en het overzicht Minicursussen op tools.html. Elke tool heeft een
cursuspagina en een aparte updatepagina. Twee oudere gezamenlijke update-URL’s
blijven bereikbaar als verwijzing naar de eigen updatepagina’s.
De build maakt alle pagina’s uit templates en tools.json/articles.json.
De publicatie uploadt uitsluitend de elf expliciet toegestane HTML-bestanden.
Bouwen of publiceren wijzigt de controledatum niet. Werk `checkedAt` alleen bij
na inhoudelijke broncontrole. Houd de lokale `reader-site/index.html` ook actueel.

## Antagonist eenmalig koppelen

Status: de website is op 22 december 2026 gepubliceerd op de eigen
Antagonist-webruimte. De workflow heeft de live HTTPS-homepage byte voor byte
vergeleken met de gebouwde index.html. De pagina is daarna ook in de browser
gecontroleerd. De eerdere GitHub Pages-site is niet het doeladres.

De hostinginstellingen zijn gecontroleerd en in GitHub ingesteld. Automatische
publicatie vanaf `main` is actief. Concrete server- en FTP-mapgegevens staan niet
in deze openbare handleiding.

[Eerste geslaagde publicatie](https://github.com/mvdweer/reader/actions/runs/51018050162).

1. Controleer in DirectAdmin de documentmap van `reader.maschavandeweer.nl` en
   of DNS en HTTPS dit subdomein naar de Antagonist-webruimte leiden.
2. Gebruik een apart FTP-account voor de Reader-map. Bevestig de beginmap van
   dit account afzonderlijk van de documentmap. Kopieer het wachtwoord nooit
   naar code of chat; voer het rechtstreeks in GitHub Actions Secrets in.
3. De secrets `FTP_USERNAME` en `FTP_PASSWORD` en de variable `DEPLOY_ENABLED=true`
   staan al in GitHub. Hergebruik het bestaande account als de mapbeperking klopt.
   Voeg de ontbrekende server- en mapinstellingen toe bij **Settings → Secrets and variables → Actions** deze instellingen toe:

| Soort | Naam | Waarde |
| --- | --- | --- |
| Variable | `ANTAGONIST_FTP_HOST` | Het bevestigde serveradres (ingesteld in GitHub) |
| Variable | `ANTAGONIST_FTP_DIR` | De gecontroleerde doelmap binnen het FTP-account (ingesteld in GitHub) |
| Secret | `FTP_USERNAME` | De gebruikersnaam van het aparte FTP-account |
| Secret | `FTP_PASSWORD` | Het wachtwoord van dat account |
| Variable | `DEPLOY_ENABLED` | Staat al op `true`; publicatie vereist ook beide bevestigde server-/mapvariabelen |

4. Start **Actions → Reader controleren en publiceren → Run workflow** op `main`.
   Controleer het logboek en daarna het doeladres. Het script gebruikt FTPES
   op poort 21, controleert TLS-certificaten en uploadt alleen de elf gebouwde HTML-pagina’s.
   Eerst bewijst een tijdelijk controlebestand dat de FTP-map overeenkomt met
   de HTTPS-documentmap. Er worden geen andere websitebestanden verwijderd.
   Na upload moeten de bytes van de publieke homepage overeenkomen.

## Bijwerken en herstellen

Haal vóór eigen wijzigingen de nieuwste `main` op (`git pull --ff-only` in een
reguliere clone), bekijk de wijzigingen en bouw en controleer de pagina.
Commit en push naar `main`; volg daarna de workflow bij **Actions**.
Pull requests voeren controles uit zonder FTP-geheimen of live publicatie.
Een groene controle met uitgeschakelde hostingkoppeling betekent niet dat de site
is gepubliceerd. Herstel een eerdere versie bij voorkeur met `git revert` van de
inhoudelijke wijziging en een nieuwe gecontroleerde publicatie.

## Bronnen

- [Antagonist FTPES-instellingen](https://help.antagonist.nl/hc/nl/articles/8524008537489-Welke-instellingen-heb-ik-nodig-voor-FTP)
- [Apart FTP-account en beginmap](https://help.antagonist.nl/hc/nl/articles/8524068350865-Hoe-kan-ik-FTP-accounts-aanmaken)
- [Het actuele servernummer opzoeken](https://help.antagonist.nl/hc/nl/articles/8523795417105-Op-welke-server-zit-ik)
- [GitHub Actions Secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)

## Minicursussen en updates

De minicursussen staan op obsidian.html, readwise.html en drafts.html.
De aparte updatepagina’s heten obsidian-updates.html, readwise-updates.html en
drafts-updates.html. Bovenaan komen alleen bij nieuwe relevante wijzigingen
weekoverzichten met de titel Updates jjjj-mm week weeknummer.
Daaronder blijven Updates 2026-12 en de bestaande driejaarsbasis ongewijzigd.
Nieuwe edities staan in weeklyUpdates; de bestaande updates en history zijn vast.
Zie [TOOLS_UPDATE.md](TOOLS_UPDATE.md) voor de volledige onderhoudsinstructies.

De oefeningen zijn zonder JavaScript leesbaar. Filters, donkere weergave en
cursusvoortgang werken in de browser. Voortgang blijft op het gebruikte apparaat.
De build gebruikt tools-template.html voor cursussen, tool-updates-template.html
voor updatepagina’s en tools-overview-template.html voor Minicursussen.

Publicatie leest alle uploads terug vóór publieke bestandsnamen wijzigen en
vergelijkt na afloop alle elf HTTPS-pagina’s. De homepage wordt als laatste
gepubliceerd. Gegenereerde toolpagina’s hoeven niet afzonderlijk in Git bewaard
te worden. De bestaande workflow en hostinginstellingen blijven van toepassing.

## Fun

De pagina `fun.html` wordt gebouwd uit `fun-template.html` en `fun.json`.
Voeg op maandag, woensdag, vrijdag en zondag een nieuwe selectie aan
`editions` toe (datum in de vorm jjjj-mm-dd); de nieuwste selectie staat
bovenaan, oudere edities blijven opklapbaar. Selecteer bij voorkeur 3–4
echte filmpjes over panda’s, golfhumor en opmerkelijke of mooie golfshots.
Geen animaties, AI-video’s, zoekresultaatlinks of herhaalde video’s.
Gebruik per video een gecontroleerde openbare YouTube-video-ID (11 tekens),
de categorie `panda`, `golf-fun` of `golf-shot`, een Nederlandse titel,
korte omschrijving en de herkomst. Controleer de bron en beschikbaarheid
vóór publicatie. Bewaar oudere edities en gebruik geen lege edities.
Video’s worden pas in een externe speler geladen nadat de gebruiker klikt;
de bronlink blijft als alternatief beschikbaar. De bestaande inhoud en
updateplanningen van Leesselectie, Minicursussen en toolupdates blijven gelijk.
