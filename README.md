# EPuber 📚

**Hardcore AI PDF to EPUB converter pipeline.**

EPuber — это мощный инструмент для конвертации PDF-книг (как цифровых, так и сканов) в формат EPUB с максимальным сохранением верстки, сносок и структуры. 

В основе лежит нейросетевой движок **[Marker](https://github.com/VikParuchuri/marker)** (OCR + Layout Analysis) и **Pandoc** для сборки валидных книг.

> **Особенности:**
> - 🧠 Использует SOTA AI модели для OCR и анализа структуры (Surya/Marker).
> - 🧹 Автоматически лечит "битый" HTML (незакрытые теги), который часто выдают нейросети.
> - 🍎 Оптимизирован для Apple Silicon (M-series chips) — использует GPU ускорение (MPS).
> - 🚀 Пакетная обработка целых папок.

## Требования

- **macOS** (рекомендуется Apple Silicon M1/M2/M3/M4) или Linux с GPU.
- **Python 3.10+**
- **[uv](https://github.com/astral-sh/uv)** (современный менеджер пакетов Python).
- **Pandoc** (для сборки книг).

### Установка зависимостей (macOS)
```bash
# 1. Установить uv (если нет)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Установить Pandoc
brew install pandoc