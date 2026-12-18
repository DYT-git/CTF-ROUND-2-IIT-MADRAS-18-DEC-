# Every Clue Counts — Investigation Notes (Unverified)

- **Category:** `osint`
- **Status:** Unsolved / Rejected (`Shaastra{NICOLLET_MALL}`, `Shaastra{NORA_PLAZA}`, `Shaastra{TARGET_PLAZA_SOUTH}`, `Shaastra{TARGET_PLAZA}` all rejected)

## Verified Facts So Far
1. `"Expect More. Pay Less"` is Target's corporate slogan.
2. Querying Target's `redsky.target.com` `store_location_v1` API against segments of `Rec#: 0-1375-0044-9281`:
   - `1375` -> **Mpls Nicollet Mall** (`900 Nicollet Mall, Minneapolis, MN 55403-2530`, building `Target Plaza III` / `Target Plaza South`).
   - `44` (`0044`), `375`, `9281`, `4492`, `4928` -> HTTP 404 (Nora Plaza's actual Target store ID is `1848`; `(317) 810-0044` is only its phone number).
   - `137` -> **Bloomington Normal** (`301 Veterans Pkwy, Normal, IL 61761`, standalone).
   - `281` -> **Westland** (`35401 Warren Rd, Westland, MI`).
   - `928` -> **Niles** (`6150 W Touhy Ave, Niles, IL`).
3. Gap: `900 Nicollet Mall` is an urban street-level store rather than an enclosed mall, and `NICOLLET_MALL` / `TARGET_PLAZA_SOUTH` / `TARGET_PLAZA` were rejected, so either an alternate building/complex name (e.g., `TARGET_PLAZA_III`) is expected or `0-1375-0044-9281` encodes the store differently.
