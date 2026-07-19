# Phishing Indicator Checklist

## Authentication
- SPF: pass / fail / softfail / none
- DKIM: pass / fail / none — does the signing domain match the From domain?
- DMARC: pass / fail / none — alignment with From?
- Return-Path / Reply-To differ from From?

## Sender
- Display-name spoofing (trusted name, unrelated address)
- Look-alike domain: typosquat (`micros0ft.com`), homoglyph (Cyrillic chars), added words (`microsoft-support.com`)
- Freemail sender claiming to be a corporate/brand entity
- Newly registered sender domain (< 30 days = strong signal)

## URLs
- Displayed text ≠ actual href
- URL shorteners / open redirectors
- Credential-harvest landing (login clone) or unexpected file download
- IP-literal URLs, punycode (`xn--`), excessive subdomains

## Attachments
- Risky types: `.html`/`.htm`, `.iso`/`.img`, `.lnk`, `.js`/`.vbs`, macro-enabled Office (`.docm`/`.xlsm`), password-protected archives
- Double extensions (`invoice.pdf.exe`)
- Hash reputation if available

## Social engineering
- Urgency / threat / consequence language
- Credential, MFA, payment, or gift-card requests
- CEO/executive impersonation, invoice/payment-change fraud (BEC)
- Out-of-band context that doesn't fit (unexpected, unsolicited)
