---
name: app-bouwen-en-publiceren
description: "Bouw en onderhoud webapps met Codex en GitHub en publiceer ze automatisch op een subdomein van maschavandeweer.nl bij Antagonist. Gebruik bij het opzetten, wijzigen of oplossen van deze publicatieroute."
---

# Apps bouwen en publiceren

## Uitgangspunten

- Codex schrijft en onderhoudt het grootste deel van de code; de gebruiker kan kleine wijzigingen maken in een code-editor.
- Gebruik bij voorkeur een privérepository onder GitHub-account `mvdweer`.
- Publiceer op een gekozen subdomein van `maschavandeweer.nl`, op de eigen webruimte bij Antagonist.
- Gebruik GitHub voor bronbeheer, controles en de publicatieworkflow; plaats de websitebestanden op de Antagonist-webruimte. Activeer GitHub Pages of Sites alleen bij een expliciete keuze voor die hostingroute. Een opdracht om bestanden op GitHub te plaatsen betekent op zichzelf niet dat GitHub de website moet hosten.
- Gebruik de gekozen applicatienaam consequent in de app, documentatie en workflows.
- Begeleid de gebruiker in het Nederlands met concrete, overzichtelijke stappen.

Gebruik deze voorkeuren als vertrekpunt; respecteer afwijkende keuzes van de gebruiker. Het aanmaken van deze skill is geen opdracht om een app te publiceren of bestaande repository-instellingen te wijzigen.

## Project voorbereiden

1. Bepaal de applicatienaam, repositorynaam en het gewenste subdomein. Vraag alleen ontbrekende informatie.
2. Controleer bestaande projectbestanden, GitHub-toegang en reeds uitgevoerde stappen. Bekijk ook bestaande workflows en de namen van GitHub Actions Secrets en configuratievariabelen voordat je nieuwe instellingen bedenkt. Hergebruik passende bestaande instellingen; vraag alleen wat nog ontbreekt. Lees of toon geen opgeslagen wachtwoorden.
3. Maak voor een nieuwe applicatie een eigen project en repository. Gebruik bestaande apps alleen als voorbeeld.
4. Kies een passende technische opzet. Voor een statische app volstaan websitebestanden. Controleer bij een backend of database welke voorzieningen het hostingpakket daadwerkelijk ondersteunt; alleen bestanden uploaden is dan mogelijk onvoldoende.
5. Bouw de app, voer passende controles uit en maak een korte projecthandleiding met ontwikkel- en publicatiestappen.

Een code-editor en Git-manager in DirectAdmin zijn geen vereisten voor automatische publicatie.

## Hosting en verbinding instellen

Gebruik bij Antagonist FTP met expliciete TLS (FTPES/FTPS), poort 21. Zoek het actuele serveradres op; neem een servernummer van een eerder project niet blind over. Raadpleeg bij onzekerheid de officiële bronnen onderaan.

Hergebruik een bestaand FTP-account als het toegang heeft tot de benodigde applicatiemap. Laat de gebruiker anders een apart account voor die map maken. Laat een nieuw wachtwoord rechtstreeks invoeren bij GitHub Actions Secrets; vraag het niet in de chat. Bestaande secretnamen, zoals `FTP_USERNAME` en `FTP_PASSWORD`, zijn bruikbaar zonder ze te hernoemen of opnieuw te laten invoeren.

### Samenwerken bij aanmelding en MFA

Een aangemelde GitHub-plugin, de eigen browser van de gebruiker en een browservenster binnen Codex kunnen verschillende toegang bieden. Controleer de beschikbare toegang en leg bij een aanmeldblokkade kort uit welk venster of beheerpaneel nodig is.

Als browseraanmelding, MFA of de automatische doorgang van oneHome naar DirectAdmin vastloopt, bied dan direct een werkwijze waarbij de gebruiker in de eigen browser inlogt en gerichte gegevens opzoekt. Laat de gebruiker MFA zelf afronden; vraag geen wachtwoorden, MFA-codes of sessiegegevens in de chat. Herhaal een mislukte aanmeldroute niet zonder nieuwe aanwijzingen.

Gebruik daarbij concrete menustappen uit de actuele Antagonist-handleiding. Verzamel alleen de nog ontbrekende gegevens:

| Gegeven | Waar controleren |
| --- | --- |
| Serveradres | Hostingpakket in oneHome of de Antagonist-domeinchecker |
| Subdomein en documentmap | DirectAdmin → Accountbeheer → Subdomeinbeheer; zo nodig Bestandsbeheer |
| Beginmap van het gebruikte FTP-account | DirectAdmin → Accountbeheer → FTP-beheer → het betreffende account |

Vraag om het exacte pad of een screenshot van alleen de relevante instelling. Bepaal op basis daarvan de workflowinstellingen en stel die zelf in als de toegang dat toelaat. Geef anders precies aan welke instelling de gebruiker waar moet invullen. Laat de gebruiker geen bestanden handmatig uploaden als de afgesproken publicatieroute dat kan uitvoeren.

### Uploadmap bepalen

Controleer vóór publicatie twee afzonderlijke paden:

- De beginmap van het FTP-account.
- De documentmap die door het subdomein wordt getoond.

Stem de doelmap in de workflow daarop af. Deze voorbeelden gelden alleen wanneer de werkelijke documentmap overeenkomt met de genoemde `public_html`-map:

| Beginmap van het FTP-account | Doelmap in de workflow |
| --- | --- |
| `…/domains/app.maschavandeweer.nl/` | `./public_html/` |
| `…/domains/app.maschavandeweer.nl/public_html/` | `./` |

Verifieer de werkelijke instellingen. De FTP-beginmap en documentmap hoeven niet gelijk te zijn. Leid het pad niet uitsluitend af uit de naam van het subdomein.

Controleer vóór het overschrijven van websitebestanden dat de bevestigde FTP-doelmap werkelijk bij het gewenste webadres hoort. Bij een statische app kan daarvoor een uniek tijdelijk controlebestand via FTPS worden geüpload en via het bedoelde HTTPS-adres worden opgehaald. Verwijder daarna alleen dit eigen controlebestand. Een mislukte controle is reden om de map, DNS of HTTPS-instelling te onderzoeken voordat de homepage wordt vervangen. Gebruik een andere passende controle als de hosting zo'n bestand niet kan tonen.

## Automatische publicatie maken

- Laat GitHub Actions de relevante tests en eventuele build uitvoeren voordat publicatie begint.
- Publiceer uitsluitend de bedoelde website- of buildbestanden; sluit onder meer Git-gegevens, ontwikkelbestanden en geheimen uit.
- Publiceer wijzigingen op de afgesproken publicatiebranch, doorgaans `main`.
- Laat pull requests controleren zonder live te publiceren en zonder FTP-geheimen beschikbaar te stellen aan hun code.
- Gebruik versleutelde overdracht met certificaatcontrole.
- Bewaar wachtwoorden in GitHub Secrets en overige instellingen in passende configuratievariabelen.
- Laat de upload uitgeschakeld of overslaan zolang vereiste instellingen ontbreken. Meld bij geslaagde controles met een overgeslagen upload expliciet dat er niets is gepubliceerd.
- Stem de eerste inschakeling af op de opdracht en de gereedheid van de verbinding. Gebruik een bestaande inschakelvariabele als die past, en controleer ook of alle benodigde instellingen aanwezig zijn. Een push naar de publicatiebranch kan de live website wijzigen.
- Behoud bestaande projectinstellingen en toegangsbeperkingen waar mogelijk.

## Publicatie controleren

Een groene workflow of geslaagde FTP-overdracht bewijst nog niet dat de juiste website zichtbaar is.

Controleer na het uploaden het openbare HTTPS-adres. Vergelijk bij een statische app de opgehaalde homepage met de gepubliceerde versie, of gebruik een passende controle voor de betreffende applicatie.

Onderzoek bij problemen eerst het uitvoeringslogboek en de laatst bekende toestand van de live site, en daarna de samenhang tussen FTP-beginmap, doelmap en documentmap. Pas de aangetoonde oorzaak aan en controleer opnieuw. Herhaal een publicatie niet zonder gewijzigde instellingen of nieuwe aanwijzingen; stop bij onduidelijkheid over de doelmap voordat bestanden worden overschreven of verwijderd.

Bij een netwerkfout die volgens het logboek vermoedelijk tijdelijk is, mag één nieuwe poging worden gedaan als herhaling van dezelfde publicatie veilig is. Controleer eerst of de vorige poging al bestanden of applicatietoestand heeft gewijzigd. Onderzoek bij opnieuw falen de oorzaak in plaats van door te blijven proberen. Herhaal authenticatie-, certificaat- of doelmapfouten niet zonder correctie en verzwak geen beveiligingsinstellingen om verder te komen.

Rapporteer duidelijk wat lokaal klaarstaat, wat in GitHub staat en wat daadwerkelijk live is geverifieerd. Als toegang of informatie ontbreekt, benoem dan de concrete resterende stap.

## Configuratie en onderhoud vastleggen

Leg bevestigde server-, account- en mapgegevens vast in passende lokale projectdocumentatie of afgeschermde configuratie. Houd wachtwoorden uitsluitend in de daarvoor bedoelde secrets. Zet in een openbare handleiding de publicatieroute, benodigde variabelenamen en de geverifieerde status; laat concrete hosting-, account- en FTP-paden daar weg. Controleer vóór synchronisatie welke documentatie openbaar zou worden.

Gebruik voor deze skill de onderhouden projectversie als bronversie en houd de geïnstalleerde kopie daarmee gelijk. Vergelijk bij een update eerst de verschillen en behoud relevante eigen wijzigingen; overschrijf een afwijkende kopie niet ongemerkt. Synchroniseer de bronversie via Git en controleer na installatie dat beide versies overeenkomen. Neem app-specifieke servernummers en mappen niet op als vaste skillinstellingen.

## Dagelijks gebruik uitleggen

Leg kort uit hoe de gebruiker:

1. De nieuwste code ophaalt voordat die zelf iets wijzigt.
2. Wijzigingen bekijkt en eventueel bewerkt.
3. Een versie vastlegt met een commit en naar GitHub stuurt met een push.
4. De automatische controles en publicatie volgt.
5. Een eerdere werkende versie herstelt, bij voorkeur met een revert en een nieuwe gecontroleerde publicatie.

## Bronnen

Controleer actuele instructies wanneer instellingen of mogelijkheden onzeker zijn. Geef in feitelijke antwoorden een geldige bron-URL en vermeld aannames als zodanig.

- [Antagonist FTP-instellingen](https://help.antagonist.nl/hc/nl/articles/8524008537489-Welke-instellingen-heb-ik-nodig-voor-FTP)
- [Antagonist FTP-accounts](https://help.antagonist.nl/hc/nl/articles/8524068350865-Hoe-kan-ik-FTP-accounts-aanmaken)
- [Antagonist server opzoeken](https://help.antagonist.nl/hc/nl/articles/8523795417105-Op-welke-server-zit-ik)
- [Antagonist status en domeinchecker](https://status.antagonist.nl/)
- [GitHub Actions Secrets](https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/use-secrets)
- [Publiceren met GitHub Actions](https://docs.github.com/en/actions/how-tos/deploy/configure-and-manage-deployments/control-deployments)
