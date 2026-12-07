# Security Policy

## Supported Versions

| Version | Supported |
| --- | --- |
| 0.1.x | ✅ |

## Reporting a Vulnerability

If you find a security vulnerability in Open-Anchors, please report it
privately instead of opening a public issue:

- Email: **kauecampos1505@gmail.com**
- Subject: `[SECURITY] open-anchors — <short description>`

Please include: a description of the issue, steps to reproduce, the
affected version/commit, and, if you have one, a suggested fix. You
should receive an acknowledgement within 7 days.

## What to expect

- Vulnerabilities are triaged privately; a fix is prepared and released
  before public disclosure.
- If you report in good faith, you will be credited in the release notes
  (unless you prefer to stay anonymous).
- Please do not run automated scanners against public demo instances of
  this project, and do not exfiltrate data from any deployment you do
  not own.

## Scope notes

Open-Anchors is self-hosted software. Operators are responsible for
their own deployments: terminate TLS at a reverse proxy, restrict
`OPENANCHORS_CORS_ORIGINS` to your own domains in production, keep the
database file/volume private, and do not expose the server directly to
the internet without authentication in front of it (authentication is on
the roadmap — see README).
