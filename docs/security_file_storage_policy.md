# Security File Storage Policy

Syfte:
- definiera policy för lagringsnamn per filtyp
- tydliggöra var randomiserade lagringsnamn krävs respektive är `out-of-scope`
- avgränsa var virus scanning-hook ska kopplas in

Datum: 2026-03-23

## 1) Filtyper och nuvarande lagring

| Filtyp | Nuvarande lagring | Namnmodell idag |
|---|---|---|
| Incoming invoice PDF | disk (`invoices/storage/incoming/...`) + versionskatalog | deterministisk: `<incoming_id>/current.pdf` och `v<version>.pdf` |
| Outgoing invoice PDF | disk (`invoices/storage/outgoing/...`) + versionskatalog | deterministisk: `<invoice_id>/current.pdf` och `v<version>.pdf` |
| Project diary images | DB BLOB (`project_diary_image.image_data`) | metadata `file_path` = originalfilnamn (ingen diskfil) |
| HR documents | metadata i DB (`hr_document.file_name`, `file_path`) | referenssträng, ingen central binär uploadpipeline idag |

## 2) Policy för lagringsnamn per filtyp

| Filtyp | Policy för lagringsnamn | Status |
|---|---|---|
| Incoming/outgoing invoice PDFs | Behåll deterministisk ID-/versionsstruktur i filsystemet för spårbarhet och versionskedja. Originalfilnamn får inte styra faktisk lagringspath. | `klart` (randomisering `out-of-scope` för denna klass) |
| Project diary images (nuvarande BLOB) | Randomiserat filnamn är inte tillämpligt så länge binärdata lagras i DB och inte som exekverbara filer på disk. | `out-of-scope` |
| Nya framtida filesystem-/objektlagrade user uploads | Obligatorisk randomiserad objektnyckel (`uuid4`/motsv.) + allowlistad extension; originalnamn endast metadata. | `policy-krav` |
| HR-dokument om de flyttas till riktig filstorage | Samma krav som ovan: randomiserad lagringsnyckel, ingen direkt användning av användarens filnamn i lagringspath. | `policy-krav` |

## 3) Virus scanning-hook: avgränsning

Virus scanning-hook ska kopplas in på flöden där användargenererat eller externt mottaget filinnehåll skrivs till persistent disk/object storage.

Minimikrav:
1. Mottagen fil skrivs först till karantänyta.
2. Scanning körs innan promotion till slutlig path.
3. Endast `clean` filer flyttas till normal lagring.
4. `infected`/`scan-failed` avvisas, loggas och exponeras som kontrollerat fel.

## 4) Vad som gäller just nu

- Incoming invoice upload/IMAP:
  - signatur/MIME/size-validering finns
  - virus scanning-hook finns nu med karantän + scan före promotion till ordinarie lagring
  - blockerade/felande scans loggas som `security.upload_blocked`/`security.upload_scan_failed`
  - klassning: `klart`
- Outgoing invoice PDFs:
  - genereras internt av appen (inte direkt användaruppladdad binär)
  - scanning är normalt inte prioritet 1 här
  - klassning: `out-of-scope` för initial scanning-hook
- Project diary images:
  - allowlist + magic-byte-validering finns
  - ingen karantän/scanner i nuläget
  - klassning: `delvis` (kan höjas vid framtida objektlagring)

## 5) Första implementation (genomförd)

1. Enkel scanner-adapter för incoming invoice upload/IMAP är införd (feature-flaggad via `INVOICE_UPLOAD_SCAN_ENABLED`).
2. Karantänkatalog under invoice storage-root används före promotion och loggar `security.upload_scan_failed`/`security.upload_blocked`.
3. Nuvarande deterministiska invoice-paths för versionsspårbarhet behålls; randomisering tillämpas endast för nya filtyper som lagras som separata user objects.
