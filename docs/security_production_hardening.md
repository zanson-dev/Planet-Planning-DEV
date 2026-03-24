# Security Production Hardening Checklist

Syfte:
- ge en praktisk checklista for production-hardening innan skarp drift
- tydliggora vad som ar krav i produktion och vad som ar demo-/lokalavgransning
- stanga dokumentationsgapet i Fas 8 (`docs/security_gaplist.md`)

Datum: 2026-03-23

## 1) Secrets

- [ ] `SECRET_KEY` ar satt till ett starkt slumpvarde (inte `change-me`)
- [ ] separata hemligheter for dev/test/prod
- [ ] roteringsplan finns for `SECRET_KEY`, API-nycklar och integrationshemligheter
- [ ] inga hemligheter i git-historik eller `.env.example`

Rekommenderat:
- anvand minst 32 bytes slumpdata
- dokumentera rotationsfrekvens och ansvarig roll

## 2) Sessioner och cookies

- [ ] `SESSION_COOKIE_HTTPONLY=1`
- [ ] `SESSION_COOKIE_SECURE=1` i produktion (kraver HTTPS)
- [ ] `SESSION_COOKIE_SAMESITE` ar satt till `Lax` eller `Strict` enligt behov
- [ ] `PERMANENT_SESSION_LIFETIME_MINUTES` ar satt enligt policy

Notering:
- lokal baseline kan fortsatt anvanda `SESSION_COOKIE_SECURE=0`, men det ar inte godkant for produktion

## 3) HTTPS och transport

- [ ] all extern trafik gar over HTTPS
- [ ] HTTP -> HTTPS redirect ar tvingad i ingress/reverse proxy
- [ ] TLS-terminering och certifikatsfornyelse ar dokumenterad
- [ ] `Strict-Transport-Security` (HSTS) ar pa i production-ingress

Notering:
- HSTS hanteras i forsta hand i proxy/ingress-lagret, inte i appens defaultkonfiguration

## 4) Security headers och CSRF

- [ ] `SECURITY_HEADERS_ENABLED=1`
- [ ] `CSP_ENABLED=1`
- [ ] `CSRF_ENABLED=1`
- [ ] CSP ar verifierad mot faktiska script/connect-behov i produktion

## 5) Abuse protection och request limits

- [ ] login-throttling ar aktiv med produktionsanpassade gransvarden
- [ ] request-throttling ar aktiv pa kansliga mutationer, exports och downloads
- [ ] `MAX_CONTENT_LENGTH` ar satt enligt policy for fil- och API-floden

## 6) Logging, retention och spårbarhet

- [ ] `LOGGING_ENABLED=1`
- [ ] `LOGGING_MODE=prod`
- [ ] `LOG_RETENTION_DAYS` ar satt enligt policy
- [ ] retention-rutin finns for rensning/export/arkivering av loggar
- [ ] access till audit-/eventloggar ar rollstyrd och begransad

Rekommenderat i prod:
- `LOG_HASH_IP=1`
- `LOG_HASH_UA=1`

## 7) Runtime mode och demo-flaggor

- [ ] `APP_DEBUG=0`
- [ ] `ALLOW_UNSAFE_WERKZEUG=0`
- [ ] invoice-relaterade dev-simuleringar ar avstangda i produktion
- [ ] featureflaggor ar granskade sa att icke-avsedda demo-lagen inte ar aktiva

## 8) Verifiering innan release

- [ ] `bash scripts/bootstrap.sh`
- [ ] `python scripts/smokecheck.py`
- [ ] relevant security-testsvit ar gron (auth/authorization/csrf/rate-limit)
- [ ] manuell header-kontroll mot produktionsmiljo ar dokumenterad

## 9) Demo scope-beslut (Fas 8)

For nuvarande demo (2026-03-23) galler:
- `password reset` ar markerad som framtida spar (inte implementerad produktfunktion)
- `email verification` ar markerad som framtida spar (inte implementerad produktfunktion)

Detta ar en explicit demoavgransning, inte en security-implementation.
Om demo- scope andras ska dessa flyttas till aktiv implementation och testas i egen security-svit.
