## 🛡️ Security Improvements
- Automated VirusTotal scanning on every release
- SHA256 + BLAKE3 checksums published with each release
- Reproducible builds: anyone can verify by building from source
- CodeQL static analysis enabled
- Security policy (SECURITY.md)

## 📦 Download
- RoBatch.exe (Windows x64)
- checksums.txt (SHA256 + BLAKE3)

## ✅ Verification
```powershell
Get-FileHash RoBatch.exe -Algorithm SHA256
# Compare with checksums.txt
```

## 🔨 Build from source
```bash
git clone https://github.com/ProjectivityMaker/RoBatch.git
cd RoBatch
python build_exe.py
```