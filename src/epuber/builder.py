import subprocess
import tempfile
from pathlib import Path
from bs4 import BeautifulSoup

class EpubBuilder:
    def __init__(self):
        try:
            subprocess.run(["pandoc", "--version"], check=True, stdout=subprocess.PIPE)
        except (FileNotFoundError, subprocess.CalledProcessError):
            raise RuntimeError("Pandoc not found. Please install pandoc.")

    def sanitize_markdown(self, text):
        """
        Чистит Markdown/HTML от незакрытых тегов, которые ломают EPUB.
        Marker иногда выдает конструкции типа <p>text<sup>note</p></sup>
        """
        if not text:
            return ""

        # 1. Сначала грубая чистка регулярками (если есть явные мусорные теги)
        # (Опционально, пока пропустим)

        # 2. Прогоняем через BeautifulSoup (lxml парсер)
        # Он автоматически закроет все незакрытые теги и исправит вложенность.
        try:
            soup = BeautifulSoup(text, "lxml")
            
            # BeautifulSoup добавляет <html><body>, если их нет. 
            # Для фрагмента Markdown нам нужно только содержимое body.
            if soup.body:
                clean_text = soup.body.decode_contents()
            else:
                clean_text = str(soup)
                
            return clean_text
        except Exception as e:
            print(f"Warning: HTML sanitization failed: {e}. Using original text.")
            return text

    def build_epub(self, markdown_content, images, output_path, title):
        # --- ВАЖНО: Санитизация перед записью ---
        # Это спасет от "Opening and ending tag mismatch"
        safe_content = self.sanitize_markdown(markdown_content)
        
        with tempfile.TemporaryDirectory() as temp_dir:
            work_dir = Path(temp_dir)
            images_dir = work_dir / "images"
            images_dir.mkdir()
            
            # Сохраняем картинки
            for img_name, img_data in images.items():
                save_path = images_dir / img_name
                try:
                    # Если это PIL Image
                    if hasattr(img_data, "save"):
                        img_data.save(save_path)
                    else:
                        # Если это bytes
                        with open(save_path, "wb") as f:
                            f.write(img_data)
                except Exception as e:
                    print(f"Warning: Could not save image {img_name}: {e}")

            # Сохраняем ИСПРАВЛЕННЫЙ markdown
            md_path = work_dir / "input.md"
            with open(md_path, "w", encoding="utf-8") as f:
                f.write(safe_content)

            cmd = [
                "pandoc",
                str(md_path),
                "-o", str(output_path),
                "--from", "markdown+raw_html", # Разрешаем HTML внутри Markdown
                "--to", "epub3",               # EPUB v3 лучше держит форматирование
                f"--metadata=title:{title}",
                "--resource-path", str(work_dir),
                "--split-level=2", 
                "--standalone"
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode != 0:
                print(f"Pandoc warning for {title}: {result.stderr}")
                # Часто pandoc ругается, но файл создает. 
                # Если файла нет - выбрасываем ошибку
                if not output_path.exists():
                    raise RuntimeError(f"Pandoc failed: {result.stderr}")