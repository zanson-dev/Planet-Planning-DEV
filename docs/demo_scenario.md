# Kalkyl Demo Scenario

## Syfte
Det här är det rekommenderade demo-flödet för den seedade prototypen. Flödet bygger på `scripts/demo_data.py` och de routes som redan verifieras i testsviten.

## Förberedelse
1. Kör `bash scripts/bootstrap.sh`
2. Kör `./.venv/bin/python scripts/demo_data.py seed`
3. Starta appen med `bash App.sh --start`
4. Logga in med:
   - användare: `demo_admin`
   - lösenord: `password123`

## Rekommenderad demo-ordning
Den här ordningen ska nu också förstås som en intern demo-motsvarighet till det önskade målflödet:

`Anbud/Kalkyl -> Projekt -> Ekonomistruktur -> Produktionsworkspace -> Dokument/ritningar -> Huvudtidplan -> Återflödesdata -> Ledningsvy`

### 1. Anbud/Kalkyl
- Gå till `/kalkyl`
- Visa att kalkylspåret är startpunkten för affären och projektets ekonomiska logik
- Förklara att den nuvarande demon ännu främst använder intern kalkyl/budget/cost estimate som motsvarighet till anbuds- och kalkylfasen

Vad som ska synas:
- kalkylytan
- kopplingen vidare till budget/cost estimate i projektets ekonomi

### 2. Projektöversikt
- Gå till `/project`
- Visa att seedade demo-projekt finns direkt i listan
- Prata om att projektflödet är den centrala navpunkten i prototypen och motsvarar skapad projektarbetsyta
- Om möjligt, öppna ett projekt direkt efter kalkylspåret för att visa kedjan kalkyl -> projekt

Vad som ska synas:
- minst tre projekt med namn som börjar med `DEMO -`

### 3. Ekonomi- och ERP-struktur
- Gå till projektets ekonomi och economy settings
- Visa budget, cost estimate, kontologik och project mapping
- Förklara detta som nuvarande intern motsvarighet till SAP-liknande ekonomisk projektstruktur och kostnadsställen

Vad som ska synas:
- budget- och cost estimate-data
- project economy overview
- economy settings för mapping/pricing/workflow där relevant

### 4. Produktionsworkspace
- Gå till projektdetalj, issues, avvikelser, dagbok och tid
- Förklara detta som intern motsvarighet till ett Procore-liknande produktionsworkspace

Vad som ska synas:
- projektdetalj
- issue, avvikelse, dagbok och tidregistrering på seedad data

### 5. Dokument, ritningar och modeller
- Gå till projektdetaljen via `/project/<id>/details`
- Öppna sedan `/project/<id>/documents`
- Förklara detta som nuvarande interna ACC-/Docs-/BIM-motsvarighet i demon: ritning, modell och arbetsdokument kopplade till projektets produktion

Vad som ska synas:
- `A-101 Plan 01 Samordning`
- `MEP Coordination Modell`
- `APD-plan och arbetsberedning`
- revisions- och approval-status i dokumentvyn
- revisionslogg från samgranskning till produktionsgodkännande
- tydlig koppling mellan dokument, tidsplan och produktion

### 6. Huvudtidplan
- Gå till projektets schema via `/project/<id>/schedule`
- Visa gantt-vyn som nuvarande intern motsvarighet till en Primavera-liknande huvudtidplan

Vad som ska synas:
- seedade aktiviteter
- summary för klart/pågående/ej startat

### 7. Operativt återflöde
- Visa att tid, avvikelser, inkommande/utgående fakturaflöden och projektekonomi redan återför data till projektet
- Förklara tydligt att inköp, UE, ÄTA och bredare produktionsdata ännu inte är fullt sammanhållna i demon

Vad som ska synas:
- tidposter
- avvikelser
- inkommande och utgående fakturaflöden
- economy overview

### 8. Ledningsvy / analys
- Gå till `/dashboards`
- Öppna `DEMO Oversikt`
- Förklara detta som nuvarande intern motsvarighet till datalager/Power BI-lager i demon

Vad som ska synas:
- dashboarden `DEMO Oversikt`
- widgeten `Projektoversikt`

### 9. Klienter och bolag
- Gå till `/clients`
- Gå sedan till `/companies`

Vad som ska synas:
- klienterna `DEMO Klient Anna Andersson` och `DEMO Klient Erik Berg`
- bolagen `DEMO Bygg Nord AB` och `DEMO Fastighet Syd AB`

### 10. Fakturaflöde
- Gå till `/invoices/outgoing`
- Öppna `DEMO-INV-0001`

Vad som ska synas:
- kund: `DEMO Bygg Nord AB`
- seedade rader:
  - `Projektering och planering`
  - `Material och inkop`
  - `Projektledning`

## Demo-pitch per område
- Anbud/Kalkyl: visar startpunkten för affären och projektets första ekonomiska struktur
- Projekt: visar kärnobjektet och projektarbetsytan
- Ekonomi/SAP-motsvarighet: visar intern ERP-logik för budget, kalkyl, mapping och kostnadsstyrning
- Produktion/Procore-motsvarighet: visar dagligt arbetsflöde i projektet
- Dokument/ACC-motsvarighet: visar en första intern dokument-/ritningsresa i projektdetaljen och markerar nästa steg mot riktiga versioner, approvals och modellkoppling
- Tidplan/Primavera-motsvarighet: visar huvudtidplanen via gantt-flödet
- Återflödesdata: visar hur operativ data redan börjar mata tillbaka till projekt och ekonomi
- Dashboards/Power BI-motsvarighet: visar att data kan presenteras som ledningsvy
- Klienter/Företag: visar affärsregister och relationer
- Fakturor: visar ekonomiflödet från projektdata till fakturaunderlag

## Efter demo
Om miljön ska återställas:

1. Kör `./.venv/bin/python scripts/demo_data.py reset`
2. Verifiera med `./.venv/bin/python scripts/demo_data.py status`
