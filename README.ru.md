<p align="center">
  <img src="assets/logo.png" alt="DCS World" width="160"/>
</p>

<h1 align="center">DCS World 1.2.3 на Linux</h1>

<p align="center">
  Воспроизводимое окружение Wine 9.21 + DXVK для<br>
  <strong>DCS World 1.2.3</strong> (Eagle Dynamics, 2013).
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-GPLv3-blue.svg" alt="Лицензия: GPL v3"/></a>
  <a href="https://www.winehq.org/"><img src="https://img.shields.io/badge/Wine-9.21-8B1A1A?logo=wine" alt="Wine 9.21"/></a>
  <a href="https://github.com/doitsujin/dxvk"><img src="https://img.shields.io/badge/DXVK-2.7.1-1f425f" alt="DXVK 2.7.1"/></a>
  <a href="https://www.linux.org/"><img src="https://img.shields.io/badge/Platform-Linux-FCC624?logo=linux&amp;logoColor=black" alt="Linux"/></a>
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.ru.md">Русский</a>
</p>

## Обзор

Это слой совместимости для Linux, а не установщик игры. Он берёт уже
подготовленный каталог DCS World 1.2.3 и создаёт вокруг него отдельное
окружение Wine: закреплённую сборку Wine, DXVK, нативные библиотеки
Windows, которые игра действительно импортирует, русскую локаль и ярлык.

Сама игра в репозиторий не входит. Нужен каталог с уже установленными
файлами DCS World 1.2.3, включая слой защиты, подходящий вашей копии.
Подготовка каталога — разовый ручной шаг.

Проект относится только к **DCS World 1.2.3**. У отдельной игры
DCS: Чёрная акула 1.0.2 и Lock On: Горячие скалы 1.1 есть свои
репозитории.

## Файлы игры

Подготовленный каталог выглядит так:

```text
DCS World/
├── bin/
│   ├── DCS.exe               # симулятор (x86-64)
│   ├── Launcher.exe          # главное меню и запуск миссий
│   ├── dcs_protect.dll       # слой защиты
│   ├── dcs_protect.exe
│   └── ...
├── Bazar/
├── Config/
│   └── graphics.cfg          # шаблон графических настроек
├── Mods/
│   └── aircrafts/Su-25T/
├── autoupdate.cfg
└── ...
```

Проверенная конфигурация — русское издание 1.2.3.10201 со свободным
модулем Су-25Т. Проверяется только такая структура.

## Требования

- Linux x86_64 с видеодрайвером с поддержкой Vulkan (RADV, NVIDIA или Intel).
- `curl`, `tar`, `python3` и `cabextract`.
- Около 11 ГБ свободного места (игра, Wine, префикс).
- Локаль `ru_RU.UTF-8` для русского текста. Если её нет, лаунчер
  предупредит и использует запасную локаль.

```bash
# Fedora / AlmaLinux
sudo dnf install -y curl tar python3 cabextract glibc-langpack-ru

# Debian / Ubuntu
sudo apt install -y curl tar python3 cabextract locales

# Arch
sudo pacman -S --needed curl tar python cabextract
```

Опорная система: AlmaLinux 10, KDE Plasma на Wayland, видеокарта AMD
(RADV).

## Установка

```bash
git clone https://github.com/ikhlasulov/dcs-world-linux.git
cd dcs-world-linux
./install.sh --game /path/to/prepared/DCS-World
```

Если `--game` не указан, установщик спросит путь. Каталог установки по
умолчанию — `~/Games/DCSWorld`.

```bash
# Проверить каталог игры и показать план, ничего не меняя
./install.sh --game /path/to/DCS-World --dry-run

# Выбрать другой каталог установки
./install.sh --game /path/to/DCS-World --dest ~/Games/DCSWorld

# Заменить уже скопированный каталог игры
./install.sh --game /path/to/DCS-World --force

# Не создавать ярлык
./install.sh --game /path/to/DCS-World --no-shortcut
```

Установщик проверяет, что в каталоге есть `bin/DCS.exe`,
`bin/Launcher.exe`, `Bazar/`, `Config/graphics.cfg` и
`Mods/aircrafts/Su-25T`, и сообщает, найден ли `bin/dcs_protect.dll`.

### Что делает установщик

1. Скачивает закреплённую сборку Wine 9.21 staging (Kron4ek, wow64) и
   DXVK 2.7.1, проверяя SHA-256.
2. Создаёт префикс Wine с версией Windows 7 и устанавливает в него DXVK.
3. Копирует подготовленный каталог игры в префикс.
4. Устанавливает runtime Visual C++ 2010, `d3dx9_43` и
   `d3dcompiler_43` закреплённой версией winetricks.
5. Регистрирует нативный runtime и библиотеки DirectX 9, а также DXVK
   для Direct3D 9.
6. Задаёт русскую локаль и кодовую страницу 1251.
7. Создаёт ярлык и команду `~/.local/bin/dcs-world`.

Он не редактирует `Config/graphics.cfg` и настройки игры в
`Saved Games\DCS`.

```text
~/Games/DCSWorld/
├── lib/wine/          Wine 9.21 staging (Kron4ek, wow64)
├── lib/dxvk/          DXVK 2.7.1
├── prefix/            префикс Wine (Windows 7)
│   └── drive_c/Games/DCS World/   игра
├── run.sh             лаунчер
└── icon.png
```

## Запуск

Запустите **DCS World** из меню приложений, командой
`~/.local/bin/dcs-world` или напрямую:

```bash
~/Games/DCSWorld/run.sh
```

`Launcher.exe` открывает главное меню; при загрузке миссии он запускает
`DCS.exe`. Команда запуска возвращает управление сразу — это нормально.

### Настройки

| Переменная | По умолчанию | Значение |
|---|---|---|
| `DCSW_D3D9` | `dxvk` | `wined3d` включает реализацию Direct3D 9 из Wine |
| `DCSW_FPS` | `2 × частота обновления` | лимит кадров DXVK; `0` отключает |
| `DCSW_VSYNC` | автоматически | `1` или `0` задаёт present interval DXVK |
| `DCSW_EXE` | `bin/Launcher.exe` | исполняемый файл относительно каталога игры |
| `DCSW_LOCALE` | `ru_RU.UTF-8` | локаль лаунчера |

Пример:

```bash
DCSW_FPS=60 ~/Games/DCSWorld/run.sh
```

Разрешение, полноэкранный режим и качество графики задаются в меню
**Options** самой игры. DCS World 1.2.3 хранит их в
`Saved Games\DCS\Config\options.lua` внутри префикса:

```text
~/Games/DCSWorld/prefix/drive_c/users/<user>/Saved Games/DCS/
```

## Что исправляет проект

| Проблема | Решение |
|---|---|
| Нет `d3d9.dll` или низкая производительность | DXVK 2.7.1 для Direct3D 9 |
| Нет `d3dx9_43.dll` / `d3dcompiler_43.dll` | нативные DLL Microsoft через winetricks |
| Нет `msvcr100.dll` / `msvcp100.dll` | runtime Visual C++ 2010 через winetricks |
| Нет звука, `Can't init XAudio2` | встроенные XAudio2 и FAudio из Wine |
| `??` вместо русского текста | русская локаль и кодовая страница 1251 |
| Сотни кадров в секунду в меню | лимит DXVK на уровне удвоенной частоты обновления |

Подробный отчёт «симптом → причина → решение» —
в [docs/TECHNICAL.md](docs/TECHNICAL.md).

## Если что-то не работает

- **Игра не запускается или просит активацию.** В проверенной копии есть
  `bin/dcs_protect.dll`. Установщик не активирует игру и не добавляет
  файлы лицензий; используйте установку, которая уже работает в Windows.
- **Не загружаются `d3dx9_43.dll` или `d3dcompiler_43.dll`.** Повторите
  `./install.sh --game PATH` или поставьте их вручную:
  `WINEPREFIX=~/Games/DCSWorld/prefix ~/Games/DCSWorld/lib/winetricks -q d3dx9_43 d3dcompiler_43`.
- **Нет `msvcr100.dll` или `msvcp100.dll`.** Установите runtime:
  `WINEPREFIX=~/Games/DCSWorld/prefix ~/Games/DCSWorld/lib/winetricks -q vcrun2010`.
- **Нет звука.** Проверьте, что работают PulseAudio или PipeWire; игра
  использует цепочку XAudio2 → FAudio из Wine.
- **Русский текст отображается как `??`.** Установите локаль
  `ru_RU.UTF-8` или задайте `DCSW_LOCALE`.
- **Неверный экранный режим.** Смените его в меню Options игры; не
  редактируйте `options.lua` во время работы игры.

Если игра не запускается, запустите лаунчер из терминала и приложите
вывод к сообщению об ошибке. Лог игры лежит в
`~/Games/DCSWorld/prefix/drive_c/users/<user>/Saved Games/DCS/Logs/dcs.log`.

## Удаление

```bash
./uninstall.sh                          # удалить ярлык и команду
./uninstall.sh --purge                  # удалить и ~/Games/DCSWorld
./uninstall.sh --dest ~/Games/DCSWorld --purge --yes
```

## Структура проекта

```text
install.sh                 установщик окружения Wine
run.sh                     лаунчер игры
uninstall.sh               удаление ярлыка и установки
scripts/make_shortcut.sh   ярлык и обёртка в ~/.local/bin
docs/TECHNICAL.md          отчёт о проверке и исправлениях
assets/logo.png            логотип проекта
tests/                     тесты проверки и лаунчера
```

## Благодарности

- **Wine 9.21** — [Kron4ek/Wine-Builds](https://github.com/Kron4ek/Wine-Builds);
- **DXVK** — [doitsujin/dxvk](https://github.com/doitsujin/dxvk);
- **winetricks** — [Winetricks](https://github.com/Winetricks/winetricks);
- **DCS World** — Eagle Dynamics.

Установщик скачивает Wine, DXVK и winetricks из официальных релизов.
Компоненты Microsoft ставятся в локальный префикс Wine через winetricks.

## Лицензия

Copyright (C) 2026 Ikhlasulov.

Скрипты и документация распространяются по **GNU General Public License,
версии 3 или более поздней**. Полный текст — в [LICENSE](LICENSE).

## Автор

**Ikhlasulov** — [github.com/ikhlasulov](https://github.com/ikhlasulov)
