# RoBatch

![GitHub Release](https://img.shields.io/github/v/release/ProjectivityMaker/RoBatch?logo=github)
![CodeQL](https://github.com/ProjectivityMaker/RoBatch/workflows/CodeQL/badge.svg)
![Build](https://github.com/ProjectivityMaker/RoBatch/workflows/Build%20RoBatch.exe/badge.svg)
![License](https://img.shields.io/github/license/ProjectivityMaker/RoBatch)
![Security](https://img.shields.io/badge/Security-Manual%20Verification-yellow?logo=shield)

[Русский](#русский) · [English](#english)

---

## 🛡️ Безопасность и верификация

| Проверка | Статус |
|----------|--------|
| **VirusTotal** (ручная загрузка) | [Загрузить на VT](https://www.virustotal.com/gui/file-upload) |
| **SHA256** (последний релиз) | В `checksums.txt` в релизе |
| **Сборка** | GitHub Actions (воспроизводимая) |
| **Исходный код** | Открыт, MIT лицензия |
| **CodeQL** | Еженедельный статический анализ |

### Как проверить файл самостоятельно

```powershell
# 1. Скачайте RoBatch.exe и checksums.txt со страницы Releases

# 2. Проверьте SHA256
Get-FileHash RoBatch.exe -Algorithm SHA256
# Должно совпасть с checksums.txt

# 3. (Опционально) Загрузите на VirusTotal для повторной проверки
# https://www.virustotal.com/gui/file-upload
```

> **Почему может срабатывать SmartScreen / антивирус?**
> - Файл не подписан EV-сертификатом ($200-600/год) — это нормально для open-source
> - PyInstaller собирает Python в один .exe — некоторые эвристики это не любят
> - **Решение:** соберите сами из исходников (`python build_exe.py`) — получите идентичный бинарник

### Воспроизводимая сборка

Любой может собрать точный такой же `.exe`:
```bash
git clone https://github.com/ProjectivityMaker/RoBatch.git
cd RoBatch
python build_exe.py
# Результат в dist/RoBatch.exe — сравните SHA256 с релизом
```

Скрипт сборки: [`build_exe.py`](build_exe.py) — полностью открыт, без скрытых шагов.

---

## Русский

**RoBatch** — минималистичный десктоп-лаунчер для Roblox. Находит игры по названию (через официальный поиск Roblox), показывает миниатюры и одним кликом создаёт на рабочем столе ярлык `.bat` / `.lnk` с иконкой игры, который запускает её через протокол `roblox://`.

Интерфейс в стиле современных утилит (Linear / Raycast): строгий монохром, чёткие 1px-границы, высокая плотность, без визуального шума.

> ⚠️ **Важно:** этот проект полностью сделан ИИ, а разработчик — очень неопытный. Код может содержать ошибки, странные решения и неоптимальные места. Используй на свой страх и риск.

### Возможности

- 🔥 Стартовая лента популярных игр (случайная подборка при каждом запуске)
- 🔍 Поиск игр Roblox по названию или ID (официальный API `search-api/omni-search`)
- 🖼️ Миниатюры игр с закруглёнными углами
- ⚡ Создание ярлыка на рабочем столе: `.bat` + `.lnk` с иконкой игры
- 🚀 Мгновенный запуск выбранной игры (`roblox://placeId=...`)
- 🌐 Переключение языка интерфейса **RU / EN** (сохраняется между запусками)
- 📁 Выбор папки сохранения ярлыков
- 🎨 Тёмная тема `#0F0F11`, акцентная белая кнопка, скрытая консоль
- 📦 Один `.exe` — Python и зависимости не нужны

### Установка

1. Скачай **RoBatch.exe** со страницы [Releases](../../releases).
2. Запусти — установка не требуется.

> Windows SmartScreen может предупредить о неизвестном издателе: «Подробнее» → «Выполнить в любом случае».
> См. раздел [🛡️ Безопасность и верификация](#-безопасность-и-верификация) — как проверить файл.

### Сборка из исходников (рекомендуемый способ)

```bash
# 1. Клонировать репозиторий
git clone https://github.com/ProjectivityMaker/RoBatch.git
cd RoBatch

# 2. Установить зависимости
pip install -r requirements.txt

# 3. Собрать .exe (улучшенный скрипт с версией, исключениями, оптимизацией)
python build_exe.py
```

Готовый файл появится в `dist/RoBatch.exe`.

Запуск без сборки: `python GameLauncher.py`.

> **Старый способ** (через pyinstaller напрямую) тоже работает, но `build_exe.py` даёт меньше ложных срабатываний антивирусов.

### Использование

1. Введи название игры (например, `Jujutsu`) или её ID.
2. Нажми **Найти ⏎** или Enter.
3. Кликни по карточке игры.
4. **Создать .bat** — ярлык появится в выбранной папке (по умолчанию рабочий стол).
5. **Запустить** — игра откроется сразу.

Настройки (язык) хранятся в `%APPDATA%\RoBatch\config.json`.

### Структура проекта

```
RoBatch/
├── GameLauncher.py          # всё приложение в одном файле
├── robatch_icon.png         # иконка приложения
├── requirements.txt         # зависимости для запуска
├── requirements-dev.txt     # + PyInstaller для сборки
├── build_exe.py             # улучшенный скрипт сборки (версия, исключения, оптимизация)
├── version_info.txt         # метаданные Windows для .exe
├── LICENSE                  # MIT
├── SECURITY.md              # политика безопасности
├── .gitignore
└── .github/
    └── workflows/
        ├── security-scan.yml   # VirusTotal + checksums + релиз
        └── codeql.yml          # статический анализ безопасности
```

### Лицензия

[MIT](LICENSE)

---

## 🛡️ Security & Verification

| Check | Status |
|-------|--------|
| **VirusTotal** (manual upload) | [Upload to VT](https://www.virustotal.com/gui/file-upload) |
| **SHA256** (latest release) | In `checksums.txt` attached to release |
| **Build** | GitHub Actions (reproducible) |
| **Source code** | Open source, MIT license |
| **CodeQL** | Weekly static analysis |

### How to verify the file yourself

```powershell
# 1. Download RoBatch.exe and checksums.txt from Releases

# 2. Verify SHA256
Get-FileHash RoBatch.exe -Algorithm SHA256
# Must match checksums.txt

# 3. (Optional) Re-scan on VirusTotal
# https://www.virustotal.com/gui/file-upload
```

> **Why SmartScreen / antivirus may warn?**
> - No EV code signing certificate ($200-600/yr) — normal for open-source
> - PyInstaller bundles Python into single .exe — some heuristics flag this
> - **Solution:** Build from source yourself (`python build_exe.py`) — get identical binary

### Reproducible build

Anyone can build the exact same `.exe`:
```bash
git clone https://github.com/ProjectivityMaker/RoBatch.git
cd RoBatch
python build_exe.py
# Output in dist/RoBatch.exe — compare SHA256 with release
```

Build script: [`build_exe.py`](build_exe.py) — fully open, no hidden steps.

---

## English

**RoBatch** is a minimalist desktop launcher for Roblox. It finds games by name (via the official Roblox search), shows thumbnails, and creates a desktop `.bat` / `.lnk` shortcut with the game icon that launches it through the `roblox://` protocol.

The UI follows modern utility design (Linear / Raycast): strict monochrome, crisp 1px borders, high density, no visual noise.

> ⚠️ **Important:** this project was made entirely by AI, and the developer is very inexperienced. The code may contain bugs, weird decisions, and non-optimal solutions. Use at your own risk.

### Features

- 🔥 Trending games feed on launch (random pick every time)
- 🔍 Search Roblox games by name or ID (official `search-api/omni-search` API)
- 🖼️ Game thumbnails with rounded corners
- ⚡ Desktop shortcut creation: `.bat` + `.lnk` with the game icon
- 🚀 Instant launch of the selected game (`roblox://placeId=...`)
- 🌐 Interface language switch **RU / EN** (persisted between runs)
- 📁 Custom folder for shortcuts
- 🎨 Dark theme `#0F0F11`, white accent button, hidden console
- 📦 Single `.exe` — no Python or dependencies required

### Installation

1. Download **RoBatch.exe** from [Releases](../../releases).
2. Run it — no installation needed.

> Windows SmartScreen may warn about an unknown publisher: "More info" → "Run anyway".
> See [🛡️ Security & Verification](#-security--verification) — how to verify the file.

### Build from source (recommended)

```bash
git clone https://github.com/ProjectivityMaker/RoBatch.git
cd RoBatch
pip install -r requirements.txt
python build_exe.py
```

Output: `dist/RoBatch.exe`.

Run without building: `python GameLauncher.py`.

> **Legacy way** (direct pyinstaller) also works, but `build_exe.py` produces fewer AV false positives.

### Usage

1. Type a game name (e.g. `Jujutsu`) or its ID.
2. Press **Search ⏎** or Enter.
3. Click a game card.
4. **Create .bat** — a shortcut appears in the selected folder (Desktop by default).
5. **Launch** — the game opens immediately.

Settings (language) are stored in `%APPDATA%\RoBatch\config.json`.

### Project Structure

```
RoBatch/
├── GameLauncher.py          # entire app in one file
├── robatch_icon.png         # app icon
├── requirements.txt         # runtime dependencies
├── requirements-dev.txt     # + PyInstaller for building
├── build_exe.py             # hardened build script (version, excludes, optimization)
├── version_info.txt         # Windows version metadata for .exe
├── LICENSE                  # MIT
├── SECURITY.md              # security policy
├── .gitignore
└── .github/
    └── workflows/
        ├── security-scan.yml   # VirusTotal + checksums + release
        └── codeql.yml          # static security analysis
```

### License

[MIT](LICENSE)
