# Constant Time

- **Category:** crypto
- **Points:** 192
- **Target:** Offline crypto archive
- **Flag Format:** Shaastra{...} (case-sensitive)
- **Attachments:** c2_constant_time.zip
- **Hints:** None

## Description

After a cache-timing audit, an engineer rewrote AES so the S-box is computed with bit operations instead of a lookup table. They also removed "the slow part". The team encrypted a public memo and the prize-vault code with the new library and the same key. The key is gone, but the files are not.
