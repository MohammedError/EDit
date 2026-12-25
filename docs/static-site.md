# Static edition (GitHub Pages)

> **Earlier product.** This static edition belongs to Pause and is kept for reference. The live academy: [docs/academy/19-workers-dev-address.md](academy/19-workers-dev-address.md).

`site/` is a complete, server-free version of the academy for staff. It runs on GitHub Pages at no cost:

- **Content:** 15 bilingual lessons in 5 topics (Arabic RTL / English LTR):
  - cybersecurity
  - information protection
  - digital skills
  - safe behaviour at work
  - device care
- **Exam:** a final multiple-choice exam of 20 questions drawn at random from a bank of 50. The options are shuffled, the pass mark is 80% and attempts are unlimited. It unlocks once every lesson is complete.
- **Certificate:** issued in the browser after a pass. It is bilingual, with a QR code and a certificate ID, and can be downloaded as a PNG or printed / saved as a PDF.
- **Verification:** a page that verifies a certificate from its QR code or link.

There are no accounts, cookies, analytics or external requests. Progress is kept in the employee's browser (`localStorage`).

The full Django platform remains the right choice when you need central records, admin reports, email campaigns or roster imports.

## How it fits together

| Path | What it is |
|---|---|
| `content/general-awareness/lessons/*.json` | Lessons 1–12, shared with the Django app |
| `content/device-care/lessons/*.json` | Lessons 13–15 (device care). Static site only. |
| `content/static-site/site.json` | Topic order and titles for the static site |
| `content/static-site/questions.json` | Exam questions, combined with the multiple-choice questions in `general-awareness/quiz.json` |
| `scripts/build_site.py` | Validates the content and writes `site/assets/js/content.js` |
| `site/assets/js/config.js` | Settings: report contact, pass mark, registrar email |
| `site/registry.json` | Certificates registered by the academy (hashed IDs only) |
| `scripts/register_certificate.py` | Registers or revokes a certificate |

After editing any content file, run `python scripts/build_site.py` and commit the result. The tests fail if `content.js` is stale.

Preview locally (the verify page needs `localhost` or HTTPS for Web Crypto):

```sh
python -m http.server 8090 --bind 127.0.0.1 --directory site
```

## Publishing on GitHub Pages

**Live site:** <https://mohammederror.github.io/EDit/>, served from the `gh-pages` branch with HTTPS enforced. It was first published on 2026-12-05, when the repository was made public.

GitHub Pages serves private repositories only on paid plans (Pro, Team, Enterprise). On a free account the repository must be public. Check there is nothing sensitive in the history first; the repository contains no secrets by design.

To publish a change, rebuild the `gh-pages` branch from `site/` (GitHub redeploys automatically within about a minute):

```sh
git subtree split --prefix site -b gh-pages-build
git push origin gh-pages-build:gh-pages --force
git branch -D gh-pages-build
```

For a new repository, also set **Settings → Pages → Source: Deploy from a branch → `gh-pages` / `(root)`**. GitHub may do this automatically when the branch is first pushed. The site appears at `https://<owner>.github.io/<repo>/`.

## Certificates and verification: what they prove

A static site has no server to sign certificates, so verification is honest about its limits:

1. **On issue:** the browser builds the certificate data (name, department, score, date, a random value and the content version).
   - The certificate ID is the first 50 bits of its SHA-256 hash, shown as `EA-XXXXX-XXXXX`.
   - The QR code holds a link carrying that data.
2. **On verification:** the page recomputes the ID from the link and looks it up in `site/registry.json`. It shows one of three states:
   - **Officially registered:** the academy has registered this exact certificate.
   - **Revoked:** the academy has revoked it, with the reason shown.
   - **Not yet registered:** it is not in the register.
     - This may mean it simply hasn't been registered yet.
     - It may also mean the details in the link were changed. Any change produces a different ID from the one printed on the certificate.
3. **Registration (the academy's step):** employees send their verification link to the academy (set `registrarEmail` in `config.js` to show a "send by email" button). An academy admin checks it, then:

   ```sh
   python scripts/register_certificate.py "<verification link>"
   python scripts/register_certificate.py "<verification link>" --revoke --reason "Issued in error"
   git add site/registry.json && git commit -m "Register certificate" && git push   # then republish
   ```

   The register stores only `SHA-256(certificate ID)`, the status and dates, never names, so the public file reveals nothing about employees. Don't put names in a revocation reason.

Progress lives in the browser, so a determined user could fake a pass locally. Treat **registration** as the point where a certificate becomes official, and register only employees the academy knows have completed the program. When central, tamper-proof records are required, use the Django platform.

## Settings to review before sharing the link

In `site/assets/js/config.js`:

- `reportContact`: the real channel for reporting incidents (shown in many lessons).
- `registrarEmail`: the internal address that collects certificate links. Leave it empty if links are collected another way.
- `passMark`, `examPerModule`: exam rules. `examPerModule` must match `EXAM_PER_MODULE` in `scripts/build_site.py`.
