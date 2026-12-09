# Forge2Forge — Feedback Preview

A test copy of forge2forge.com with the new **Forge** app, for a small group of testers.

- Site preview: https://preview.forge2forge.com/
- Forge app preview: https://preview.forge2forge.com/forge/

**Sample data only.** Everything a tester types stays on their own phone. Testers don't see each other.
Feedback buttons open the tester's email app addressed to coupleofmessedupguys@forge2forge.com.

## How it's built
- `index.html` — a copy of the live site made by `tools/make_preview.py` from the Website repo's `index.html`.
  It adds the Preview bar, the Start a Forge link and section, and the Feedback button, and switches off
  app install, auto-update, the service worker and notifications. Video and icons load from the live site.
- `forge/` — the Forge app prototype (sample data, stored only in the tester's browser). Installs to the home screen as "The Forge".
- `manifest.webmanifest` + `icons/` — lets the site preview install to the home screen as "F2F Preview".

To refresh the site copy after the live site changes:
`python3 tools/make_preview.py ../Website/index.html`

The live site (Forge2Forge/Website) is never changed by this repo.

## Publishing an update
After any change, run `python3 tools/stamp.py` before pushing. It gives the pages a new build number, and open copies (including home-screen apps) reload themselves to the newest version.
