# CTF Battle Plan & Cheatsheet

## 1. Accuracy & Verification Workflow
- **Verify every flag:** Run your solver/script end-to-end and confirm the exact `prefix{...}` string and case before submitting.
- **Reproducible scripts:** Save solve scripts in the challenge's category folder and run with `.\.venv\Scripts\python.exe`.

---

## 2. Category Playbooks

### Web
- **Inspect first:** View Source (`Ctrl+U`), DevTools Network tab, Cookies, `localStorage`, `robots.txt`, `sitemap.xml`, JS bundle comments.
- **JWT:** Decode header/payload (`alg: none`, weak secret, kid injection, `RS256` -> `HS256`).
- **SQLi:** Test `'`, `"`, `1 OR 1=1--`, `UNION SELECT`.
- **SSTI:** `{{7*7}}`, `${7*7}`, `<%= 7*7 %>`.
- **LFI / Path Traversal:** `../../../../etc/passwd`, `php://filter/convert.base64-encode/resource=index.php`.
- **SSRF / Command Injection:** `; id`, `| whoami`, `$(...)`.

### Crypto
- **Identify encoding:** Base64 (`=`), Base32 (`A-Z2-7`), Hex (`0-9a-f`), Base58, Morse, Caesar/ROT13, Vigenère.
- **XOR:** Single-byte XOR (`scripts/ctf_helpers.py`), repeating-key XOR (known plaintext `flag{` / `shaastra{`).
- **RSA:**
  - Small `e` (e.g. `e=3`) with no padding -> take integer cube root.
  - Small `n` -> factor on FactorDB (`factordb.com`) or `sympy.factorint(n)`.
  - Common modulus (`same n, different e1/e2`), Wiener's attack (large `e`), Hastad's broadcast attack.
- **AES:** ECB mode (detectable 16-byte repeating blocks), CBC bit-flipping, padding oracle.

### Forensics & Steganography
- **File inspection:** Check magic bytes (`PNG`, `PK` zip, `PDF`, `%!PS`, `ELF`), `strings`, trailing data after `IEND` (PNG) or `FFD9` (JPEG).
- **Images:** Metadata/EXIF, LSB steganography (R/G/B bit planes), color channels, dimensions modified in PNG `IHDR` chunk.
- **PCAP:** Open in Wireshark, filter `http`, `tcp.stream`, `dns`, `ftp`, Follow TCP Stream, Export Objects -> HTTP.
- **Archives:** ZipCrypto known-plaintext / password hints in comments (`zipinfo`).

### Reverse Engineering (Rev)
- **Quick win:** Run `extract_strings()` from `scripts/ctf_helpers.py` first.
- **Python `.pyc`:** Decompile with `pycdc` / `uncompyle6` or inspect `dis.dis`.
- **ELF / PE binaries:** Inspect in Ghidra / IDA Free / Binary Ninja, or `objdump -d` in WSL.
- **Constraints:** Model checks with `z3-solver` (`z3.Solver()`).

### Pwn (Binary Exploitation)
- **Check protections:** NX, PIE, Canary, RELRO.
- **Classic bugs:** Buffer overflow (`gets`, `strcpy`, `scanf("%s")`), format string (`printf(buf)` -> `%x`, `%p`, `%s`, `%n`), integer overflow, use-after-free.
- **Remote interaction:** Use `pwntools` (`from pwn import remote, p64, u64`).

### OSINT & Misc
- **OSINT:** Reverse image search, EXIF GPS coordinates, Wayback Machine, GitHub commit history, DNS (`TXT` records).
- **Misc:** QR code repair, esoteric languages (Brainfuck, JSFuck, Whitespace), Python jail escapes (`__subclasses__()`, `breakpoint()`).
