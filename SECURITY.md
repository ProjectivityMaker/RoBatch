# Security Policy

## Reporting a Vulnerability

If you discover a security vulnerability in RoBatch, please report it responsibly:

1. **Do not** create a public issue
2. Email: create a private security advisory on GitHub (Security tab → Report a vulnerability)
3. Or DM the maintainer

We'll acknowledge receipt within 72 hours and work on a fix.

## Security Measures

| Measure | Status |
|---------|--------|
| **Automated VirusTotal scan on release** | ✅ Enabled |
| **SHA256/BLAKE3 checksums published** | ✅ Enabled |
| **Reproducible builds** | ✅ `build_exe.py` |
| **CodeQL static analysis** | ✅ Weekly + on PR |
| **Dependency scanning** | ✅ GitHub Dependabot |
| **Code signing** | ❌ Not available (open source, no EV cert) |

## Verifying Releases

Every release includes:
- `RoBatch.exe` — the application
- `checksums.txt` — SHA256 and BLAKE3 hashes

```powershell
# Verify download matches release
Get-FileHash RoBatch.exe -Algorithm SHA256
# Compare with checksums.txt
```

## Building from Source

For maximum trust, build yourself:
```bash
git clone https://github.com/SUSYBAKAMotherFaka/RoBatch.git
cd RoBatch
python build_exe.py
# Compare SHA256 with release
```

The build script is fully transparent — no hidden steps, no obfuscation.

## Known Limitations

- **No code signing certificate** — Windows SmartScreen will warn on first run
- **PyInstaller bundling** — Some AV heuristics flag single-file Python executables
- **No sandboxing** — App runs with user privileges (standard for desktop apps)

These are inherent to unsigned open-source Windows executables, not vulnerabilities.