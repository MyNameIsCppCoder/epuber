from pathlib import Path
from marker.converters.pdf import PdfConverter
from marker.models import create_model_dict
from marker.config.parser import ConfigParser

class MarkerEngine:
    def __init__(self):
        # 1. Задаем наши настройки
        # Сюда пишем всё: языки, батчи, девайс
            user_config = {
                "output_format": "markdown",
                "save_images": True,
                "batch_multiplier": 4,         # Ускорение для M4 (пробуй 2, 4, 8)
                "languages": "ru,en",          # Подсказка для OCR (если сработает)
                "batch_multiplier": 4,
                # "ocr_engine": "surya",       # Или "ocrmypdf" если нужно
                # "disable_image_extraction": False
            }

            # 2. Парсим конфиг. Marker сольет его с дефолтным.
            parser = ConfigParser(user_config)
            
            # Получаем полный словарь настроек
            full_config = parser.generate_config_dict()

            # 3. Создаем конвертер, передавая правильный config
            self.converter = PdfConverter(
            config=full_config,
            artifact_dict=create_model_dict(),
            processor_list=parser.get_processors(),
            renderer=parser.get_renderer(),
        )

    def process(self, pdf_path: Path):
        """
        Конвертирует PDF в Markdown.
        Возвращает: (markdown_text, images_dict, metadata_dict)
        """
        result = self.converter(str(pdf_path))
        
        # В версии 1.x result — это объект MarkdownOutput (или похожий).
        # У него есть атрибуты, а не методы .get()
        
        # Пробуем разные варианты доступа к данным
        try:
            # Вариант 1: Прямые атрибуты
            markdown = result.markdown if hasattr(result, 'markdown') else ""
            images = result.images if hasattr(result, 'images') else {}
            meta = result.metadata if hasattr(result, 'metadata') else {}
        except AttributeError:
            # Вариант 2: Если это всё-таки словарь (на всякий случай)
            markdown = result.get("markdown", "")
            images = result.get("images", {})
            meta = result.get("metadata", {})
        
        # Приводим images к правильному типу (если None)
        if images is None:
            images = {}
            
        return markdown, images, meta
