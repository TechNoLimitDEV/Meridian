# Meridian · Windows x64

[Русский](#русский) · [English](#english)

![Meridian launcher](launcher.png)
[Windows x64 · Releases](https://github.com/TechNoLimitDEV/Meridian/releases/latest)

## Русский

Прототип прогулки от третьего лица. Распакуйте весь архив Meridian-Windows-x64.zip в папку с правом записи и откройте **Meridian.exe**. Для демо оставьте оба поля пустыми. Лаунчер на русском.

- Укажите широту и долготу через запятую, например `55.7539, 37.6208`, или ссылку с `@lat,lon`, `?q=lat,lon` или `#map=zoom/lat/lon`. Координаты передаются публичному серверу Overpass. Если сервер занят, попробуйте позже.
- Игра строит плоский район по контурам зданий и линиям дорог OpenStreetMap в радиусе около 200 м. Высоты без тегов, фасады и ширина улиц условны. Дворы сложных полигонов, интерьеры и рельеф пока не поддерживаются.
- Перетащите панораму 2:1 JPEG/PNG шириной до 8192 пикселей или вставьте прямой HTTPS-адрес файла до 32 МиБ. Панорама заменяет фон. Без координат остаётся демо-геометрия. Страницы панорам и короткие ссылки не разворачиваются.
- WASD — ходьба, Shift — бег, зажать ЛКМ и двигать мышь или использовать стрелки влево/вправо — обзор, P — телефон, C — курение, Esc — меню.
- Qt Quick 3D запрашивает Direct3D 11, Direct3D 12 или Vulkan при перезапуске. Нужен совместимый драйвер. Если окно перестало открываться, удалите файл `%LOCALAPPDATA%\Meridian\api`. Включаются тени, MSAA, полный экран, настраивается поле зрения. Интерполяция поз при симуляции 30 Гц не выполняет генерацию кадров на GPU.
- Автообновление скриптов доступно в сборках из публичных GitHub Releases. Для изменения движка или зависимостей нужно заново скачать полный архив. Локальная сборка без repo.txt не связывается с GitHub.

## English

Third-person walking prototype with a Russian Qt launcher. Extract the entire Windows x64 archive to a writable directory and launch **Meridian.exe**. Leave both fields empty for the offline district.

Enter latitude, longitude or a URL containing @lat,lon, ?q=lat,lon or #map=zoom/lat/lon. Coordinates go to the public Overpass service. Roads and building outlines cover roughly 200 m around the origin. Missing heights, widths and facades are estimated. Flat terrain, simple polygons, no interiors. Drop a 2:1 JPEG/PNG up to 8192 px wide or enter a direct HTTPS image URL (32 MiB max). It supplies the sky background only. Viewer pages and short links are unsupported.

Walk with WASD, hold Shift to run, drag with the left mouse button or use left/right arrows to turn, P for phone, C for smoking, Esc for menu. Select D3D11, D3D12 or Vulkan on restart, subject to driver support. Delete `%LOCALAPPDATA%\Meridian\api` to reset. Shadows, 4x MSAA, fullscreen, FOV and pose interpolation at a fixed 30 Hz simulation rate are configurable. GPU frame generation is pending.

### Build / Сборка

Python 3.12 x64. Run `python -m pip install -r requirements.txt`, then `python main.py`. See .github/workflows/release.yml for native launcher compilation and packaging. Manual Actions runs produce test artifacts. Change version.txt on main to publish the Windows ZIP and game.zip. Public release builds check the latest release, compare the SHA-256 digest from GitHub and install game scripts at startup for the next launch. Only enable this for a repository you trust. Engine/runtime changes require a full download. Standalone previews without repo.txt skip updates.

### Credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. Map queries via [Overpass](https://overpass-api.de/). Uses dynamically loaded [Qt and PySide6](https://www.qt.io/qt-for-python) 6.9.2, [Qt sources](https://download.qt.io/archive/qt/6.9/6.9.2/), CPython 3.12.10, NumPy and mapbox-earcut. Runtime license files are included in the distribution.
