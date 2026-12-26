# Security and confidential data

## Reporting a leak

If you find something in this repository that looks like real confidential data (a real company or person,
an internal host or IP address, a credential, a customer document), **do not open a public issue**.
Use GitHub's private vulnerability reporting ("Security" tab → "Report a vulnerability") so it can be removed quietly.
Removing something from a public repository also means rewriting its history and rotating any credential.

## The lab kit

The lab kit is for learning on synthetic data. Its services have deliberately simple security
(for example the identity shim in `labkit/deploy/proxy/`) and are **not** meant to run on the internet
or with real data. Report a security weakness in the lab code through the same private channel if it
could mislead readers into an unsafe production setup.

## What the checks cover

Every pull request runs `meta/scripts/leak_scan.py` (API keys and tokens, private IP addresses,
e-mail addresses, passwords in configuration). It cannot recognise every confidential name;
reviewers and contributors remain responsible.
