# PP Mobile Companion Integration

## Syfte
Göra `pp_mobile_companion/` till en styrd del av den slutproduktsnära demon i stället för ett separat sidospår.

## Nuläge 2026-03-20
- Companionen har redan en separat Flask-backend under `pp_mobile_companion/backend`.
- Companionen har redan ett separat Flutter-skelett under `pp_mobile_companion/mobile_app`.
- Repoets baseline verifierar nu companionens struktur, backend-appstart, health och centrala mobilrutter via `scripts/mobile_companion_check.py`.
- Companionen är ännu inte integrerad mot huvudappens auth, projektmodell, demo-seed eller huvuddatabas.
- Companion-backenden har nu också ett explicit auth-adapterlager och env-styrt auth-läge, så nästa integrationssteg kan byggas ovanpå en definierad brygga i stället för hårdkodad demo-login direkt i routen.

## Målbild
- Webbappen och mobilkompanjonen ska upplevas som två ytor av samma produkt.
- Companion-backenden ska använda samma identitetsmodell, samma centrala projekt-/användar-/arbetsorderkontrakt och samma demoberättelse som huvudappen.
- Companionen ska kunna visas i slutdemon utan att kräva separat muntlig förklaring om varför den lever sitt eget liv.

## Integrationsprinciper

### 1. Auth först
- Mobilens mock-login ska ersättas eller adapteras mot huvudappens authmodell.
- Companionen ska inte införa en parallell användarvärld.
- Kort sikt:
  - behåll separat JWT i companion-backenden
  - definiera adapterlager mot huvudappens användare och roller
- Medellång sikt:
  - låt companionen autentisera mot samma användare som webbappen
  - mappa roller/permissions mot samma server-side policyyta

### 2. Shared domain contracts
- Följande domäner ska få tydliga delade kontrakt:
  - användare
  - projekt
  - arbetsordrar
  - tidrapportering
  - dagbok
  - körjournal/trips
- Companionen ska inte driva egna irreversibla domänmodeller om samma data redan har en naturlig hemvist i huvudappen.

Första leverans 2026-03-20:
- arbetsorder har nu ett explicit delat kontrakt i companion-backenden via `app/integrations/main_app/contracts.py`
- mobilens arbetsorder-API går nu genom en mock-gateway som representerar huvudappens framtida dataadapter i stället för att exponera interna modeller direkt
- arbetsorder-svaret bär nu både `source` och `contract_version`, så framtida integration kan ske utan att mobil-API:t måste formas om igen
- tidrapportering har nu också ett explicit delat kontrakt och går via samma adaptermönster, så mobilens tidsflöde kan kopplas mot webbens projekt- och ekonomispår utan att formen på mobil-API:t behöver göras om senare

### 3. Demo- och seedkoppling
- Demo-seed ska på sikt kunna skapa companion-relevant data för:
  - tilldelade arbetsordrar
  - pågående dagsarbete
  - tidrader
  - dagboksutkast
  - okategoriserade resor
- Companionen ska kunna visas i samma demo-story som webbappen:
  - webb: planering, projekt, ekonomi, admin
  - mobil: utförande, tid, dagbok, resor, arbetsorder i fält

### 4. Kvalitetsloop
- Companionen ska ha en egen readiness check i repot.
- När integrationen går vidare ska baseline utökas till att verifiera:
  - companion-backendens auth-kontrakt
  - minst ett delat dataflöde mot huvudappen
  - minst ett mobilrelevant seedat scenario

## Rekommenderad implementationstrappa

### Steg 1: Repo-stöd
- klart
- struktur, backend-appstart och mobilrouter verifieras i baseline

### Steg 2: Shared auth adapter
- definiera hur companion-login mappar till huvudappens användare
- ta bort eller kapsla nuvarande hardcoded demoidentitet

### Steg 3: Shared demo-data
- utöka `scripts/demo_data.py` eller separat companion-seed så att mobilrelevanta arbetsordrar/tider/resor finns

### Steg 4: Första verkliga integrationsflödet
- välj ett konkret flöde:
  - arbetsorder -> tidrapport -> webböversikt
  - dagbok i mobil -> projektdagbok i webb
  - resklassning i mobil -> ekonomisk eller operativ uppföljning i webb

### Steg 5: Demo-klar companion
- companionen ingår i standardscenariot
- auth, data och demo-flöde går att försvara som samma produkt

## Klarkriterier
- Companionen har planerad eller implementerad authkoppling mot huvudappen.
- Companionen använder delade domänkontrakt för minst ett verkligt kärnflöde.
- Companionen verifieras i repoets baseline med mer än bara struktur.
- Slutdemon kan beskrivas som webb + mobil i samma produktberättelse.
