# 404 — Writeup

- **Category:** `web` (300 pts)
- **Target:** `http://34.14.161.157:8082`
- **Flag:** `Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}`
- **Chatbot Proof Link:** _(add shareable link if needed)_

## Root Cause
1. Submitting a report to `POST /api/report` serializes the `message` field into a JSON template string where `visibility` defaults to `"public"`—without properly escaping quotes/structure, allowing **JSON duplicate-key injection** (`"visibility":"internal"`) to elevate the ticket visibility and reveal `staff.vault`.
2. Using the `X-Vault` credential with the triage endpoints (`/api/vault/me`, `/api/vault/snapshot`, `/api/vault/ruin`, `/api/vault/unhide`), the server tracks `min_ruins` (`2` ruined teams required before `can_unhide` becomes enabled) and exposes the team's flag once `/api/vault/unhide` is called.

## Step-by-Step Solution
1. Audited `/static/triage.js` and `/api/*` responses via `curl.exe` and Browser DevTools (`localStorage` keys `nf_tok`, `nf_vault`).
2. Sent a crafted `POST /api/report` body containing a duplicate `"visibility":"internal"` field in `message` to retrieve `staff.vault`.
3. Queried `/api/vault/me` and `/api/vault/snapshot` with `X-Team-Token` and `X-Vault`.
4. Ruined two non-self teams via `POST /api/vault/ruin` to satisfy `rules.min_ruins`.
5. Called `POST /api/vault/unhide` to reveal the flag:
   `Shaastra{th353_4r3_n0t_th3_p4g3s_y0u_4r3_l00k1ng_f0r}`

## Tools Used
- PowerShell `curl.exe`, WSL bash, Python 3, Browser DevTools
- *(Note: Team tokens and vault credentials are intentionally excluded from the repository.)*
