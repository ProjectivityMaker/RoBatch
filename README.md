# RoBatch

[Русский](#русский) · [English](#english)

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

### Сборка из исходников

```bash
# 1. Клонировать репозиторий
git clone https://github.com/SUSYBAKAMotherFaka/RoBatch.git
cd RoBatch

# 2. Установить зависимости
pip install -r requirements-dev.txt

# 3. Собрать .exe
pyinstaller --onefile --windowed --name=RoBatch --icon=robatch_icon.png --add-data "robatch_icon.png;." --collect-all=PIL GameLauncher.py
```

Готовый файл появится в `dist/RoBatch.exe`.

Запуск без сборки: `python GameLauncher.py`.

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
├── LICENSE                  # MIT
├── .gitignore
└── .github/
    └── workflows/
        └── build.yml        # автосборка exe и релиз по тегу
```

### Лицензия

[MIT](LICENSE)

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

### Build from source

```bash
git clone https://github.com/SUSYBAKAMotherFaka/RoBatch.git
cd RoBatch
pip install -r requirements-dev.txt
pyinstaller --onefile --windowed --name=RoBatch --icon=robatch_icon.png --add-data "robatch_icon.png;." --collect-all=PIL GameLauncher.py
```

Output: `dist/RoBatch.exe`.

Run without building: `python GameLauncher.py`.

### Usage

1. Type a game name (e.g. `Jujutsu`) or its ID.
2. Press **Search ⏎** or Enter.
3. Click a game card.
4. **Create .bat** — a shortcut appears in the selected folder (Desktop by default).
5. **Launch** — the game opens immediately.

Settings (language) are stored in `%APPDATA%\RoBatch\config.json`.

### License

[MIT](LICENSE)
