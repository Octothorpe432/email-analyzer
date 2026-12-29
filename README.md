# Email Analyzer

A small Python tool that flags warning signs of phishing in a saved `.eml` file.

## Run it
`python analyzer.py sample.eml`

## What it checks
- Reply-To domain that differs from the From domain
- SPF, DKIM and DMARC results reported in the headers
- Links whose visible address differs from the real one
- Risky attachment types

## Limits
It reads the results already in the headers and does not re-verify them.
Headers can be faked, and a clean result does not mean an email is safe.
A flagged link is not proof of phishing. Tracking links and subdomains can also trigger it.

The sample emails are made up.
