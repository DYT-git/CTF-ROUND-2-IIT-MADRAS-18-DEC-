# Php Login — Writeup

- **Category:** `web` (153 pts)
- **Target:** `http://34.14.161.157:8084`
- **Flag:** `Shaastra{w0w_u_g03_y03r_a45w3r}`
- **Chatbot Proof Link:** _(add shareable link if needed)_

## Root Cause
The legacy PHP authentication node compares the MD5 digest of the supplied password using loose comparison (`==` instead of `===`), alongside a status banner hinting at MD5. Under PHP loose comparison, any string whose MD5 hash begins with `0e` followed exclusively by digits (`0e[0-9]+`) is coerced to float `0`, matching any other `0e[0-9]+` magic hash.

## Step-by-Step Solution
1. Inspected the login form and system status banner (`encryption is MD5`) on `http://34.14.161.157:8084`.
2. Tested standard PHP MD5 magic-hash inputs (`QNKCDZO`, `240610708`, etc.) whose MD5 digests evaluate to `0e...` scientific-notation zero under `==`.
3. Bypassed the MD5 loose-comparison check and retrieved the flag:
   `Shaastra{w0w_u_g03_y03r_a45w3r}`

## Tools Used
- PowerShell `curl.exe` / Browser DevTools
