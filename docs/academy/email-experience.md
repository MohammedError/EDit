# Email experience

Owner report of 23 December 2026: in Outlook on an iPhone, the confirmation email showed a broken box where the logo should be, and read as plain text.

## Root cause of the missing logo

The logo was carried inside the message as an inline picture (`cid:academy-logo`), and Outlook on phones did not show it.

Every picture is now linked over HTTPS from the site itself, at addresses that do not change with deployments: `/static/studio/brand/email/`, built by `scripts/build_email_assets.py`. That covers:
- the official logo, meaning the symbol with «فنون حواء» and EVE'S ARTS, at 280 px for 140 px of display;
- the complete course picture for the certificate email, in both reading directions.

Each picture carries its words in the alt text, for mail apps that hold pictures back.

Brevo replaces picture addresses with its own HTTPS image server (`sendibt3.com/im`). The copy it serves was fetched and found identical to the logo, 280 by 280 PNG.

## Design (`templates/emails/academy/message.html`, shared by every email)

- **Header:** a thin bar in the two brand colours, then the logo centred on a white tile that stays white in dark mode, then the Academy's name and its phrase, «فن الإتقان» / "The art of getting better".
- **Body:** a small label for the kind of message, the greeting by name, one heading, a short lead and the body.
- **Welcome only:** a panel "What you will find in your account" and a line of encouragement.
- **Button:** one, drawn for Outlook as VML. It is full width on phones: the table, row, cell and link all become blocks below 620 px.
- **After the button:** the link's expiry, the security note in a quiet panel, the fallback link, the signature, and a footer line.
- **Construction:** tables only, with inline styles. It has a dark mode for the apps that honour it, is right to left for Arabic and left to right for English, and always has a plain text part.
- **No embedded pictures.** The message carries none. Only the certificate PDF travels as an attachment.

## Copy rewritten

- **Confirmation** (`account_verify`): «خطوة واحدة تفصلك عن الأكاديمية» / "One step to your Academy account". It says why the email came, has one button, says the link works once for 30 minutes, adds a short security note and the fallback link.
- **Welcome** (`account_ready`), sent only after the address is confirmed and once per account:
  - what the Academy is and why the company created it;
  - the idea behind the phrase;
  - four things the account really offers: required and open courses with due dates, progress saved on any device, activities and assessments that explain every answer, and certificates with a copy by email;
  - the line «ابدأ بدرس واحد / فالإتقان خطوة صغيرة تتكرر» ("Start with one lesson / Getting better is a small step taken again and again");
  - one button.
- **Other messages:** all 13 kinds were rendered in both languages and checked for "null" and for template leftovers. None was found. Their copy is unchanged apart from the new design. The certificate email keeps its PDF and its behaviour.

## Live test on production (23 December 2026)

Two temporary accounts on the owner's Gmail were used, as plus addresses, one in Arabic and one in English. Both were deleted afterwards.

| Check | Arabic | English |
|---|---|---|
| Confirmation email reaches the inbox | yes, SPF, DKIM and DMARC pass | yes, all pass |
| HTML and plain text parts | both | both |
| No inline picture, no "null" | yes | yes |
| Welcome not sent before confirming | only the confirmation was in the inbox | same |
| Two scanner opens, then confirm | link survived, account activated | same |
| Welcome after confirming | once, in the inbox, all checks pass | same |
| Link opened again after use | refused as already used | same |
| Seen in Gmail on the web | logo, layout and right to left correct | logo and layout correct |

An expired link is covered by the automated tests. Waiting 30 minutes live was not done.

## Not verified

- Outlook on a phone, Apple Mail, and Outlook for Windows were not opened here.
- The images are now linked over HTTPS, which is the documented way those apps show pictures. The owner's own Outlook on the iPhone is the place to confirm it.
