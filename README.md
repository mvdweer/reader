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

De website bestaat uit zeven zelfstandige pagina’s: `index.html`, `tools.html`, `obsidian.html`,
`readwise.html` en `drafts.html`. De build maakt deze uit de templates en JSON.
De publicatie uploadt uitsluitend deze zeven HTML-bestanden.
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
   op poort 21, controleert TLS-certificaten en uploadt alleen de zeven gebouwde HTML-pagina’s.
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

## Tools en minicursussen

`tools.json` bevat de bronverwijzingen, geselecteerde updates, functies en lessen.
`tools-template.html` en `scripts/build_tools.py` maken de toolpagina’s.
Het lezen van lessen werkt ook zonder JavaScript. Filters, donkere weergave en
cursusvoortgang werken in de browser. Voortgang blijft op het gebruikte apparaat.
Zie [TOOLS_UPDATE.md](TOOLS_UPDATE.md) voor de redactionele onderhoudsafspraken.

Na een wijziging publiceert de bestaande workflow zeven pagina’s. Alle uploads
worden eerst via FTPS teruggelezen voordat publieke bestandsnamen veranderen;
de homepage komt als laatste. Daarna worden de zeven HTTPS-pagina’s vergeleken.
De gegenereerde toolpagina’s hoeven niet afzonderlijk in Git bewaard te worden.

De eerste toolopzet bevat een terugblik van 24 december 2023 tot en met
24 december 2026, met 42 geselecteerde veranderingen en 18 korte lessen.
De toolbronnen worden wekelijks op zaterdag gecontroleerd; de artikelselectie
behoudt woensdag en zaterdag. Historische veranderingen blijven bewaard.

Tools & minicursussen heeft een eigen overzicht op tools.html, naast de
leesselectie. tools-overview-template.html gebruikt de gedeelde vormgeving van
tools-template.html; de build vult de toolkaarten en lesaantallen uit tools.json.

De updateoverzichten blijven rechtstreeks bereikbaar vanaf tools.html:
- tools-updates-drie-jaar.html: historische basis en recente releases.
- tools-updates-laatste-maand.html: gedateerde wijzigingen in de laatste kalendermaand; ongedateerde releases staan apart.
Behoud beide overzichten naast de functiepagina’s en minicursussen.
