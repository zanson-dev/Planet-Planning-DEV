# Planet Planner Mobile Companion Starter

Detta är en **implementerad startgrund** för mobilappen och backend-stödet som beskrevs i Codex-prompten.

## Innehåll

- Flask-backend med mobil-API-skelett
- SQLAlchemy-modeller för centrala entiteter
- Service-lager för arbetsordrar, tid, dagbok och körjournal
- GPS-adapterlager med mock-provider
- Flutter-skelett för mobilapp med feature-first struktur
- `cleanup_plan.md`

## Vad detta är

Detta är en **produktionsmässig grundstruktur** och inte en färdig slutprodukt. Den är byggd för att kunna lyftas in i ditt befintliga system och vidareutvecklas utan att börja från noll.

## Kör backend lokalt

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
flask --app run.py db upgrade
flask --app run.py run --debug
```

## Kör mobilappen lokalt

```bash
cd mobile_app
flutter pub get
flutter run
```

## Nästa steg

1. Koppla backend mot din befintliga användar- och projektmodell
2. Byt mock-auth mot din riktiga auth
3. Koppla GPS-provider mot faktisk puckleverantör
4. Ersätt lokal demo-data i Flutter med skarpa API-anrop
5. Lägg till riktiga Alembic-migrationer för din nuvarande databas
