import argparse
import os
import sys
from pathlib import Path
import time
from tqdm import tqdm
from src.epuber.pipeline import MarkerEngine
from src.epuber.builder import EpubBuilder
from src.epuber.stats import StatsSaver

def main():
    
    os.environ["PYTORCH_ENABLE_MPS_FALLBACK"] = "1"
    os.environ["SURYA_DEVICE"] = "mps" 


    parser = argparse.ArgumentParser(description="Convert PDFs to EPUB with AI layout preservation.")
    parser.add_argument("-op", "--original-path", required=True, type=Path, help="Path to folder with source PDFs")
    parser.add_argument("-dp", "--destination-path", required=True, type=Path, help="Path to save result EPUBs")
    
    print("The programm was initiolized")

    args = parser.parse_args()

    # Проверки путей
    if not args.original_path.exists():
        print(f"Error: Source directory '{args.original_path}' does not exist.")
        sys.exit(1)
    
    args.destination_path.mkdir(parents=True, exist_ok=True)

    # Ищем PDF
    pdf_files = list(args.original_path.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDF files found in {args.original_path}")
        sys.exit(0)

    print(f"Found {len(pdf_files)} PDFs. Initializing AI models (this may take time)...")

    # Инициализация движков (загрузка моделей в память)
    try:
        engine = MarkerEngine()
        builder = EpubBuilder()
        stats = StatsSaver()
    except Exception as e:
        print(f"Critical Error initializing engines: {e}")
        sys.exit(1)

    print("Pipeline ready. Starting conversion...")

    # Основной цикл
    for pdf_file in tqdm(pdf_files, unit="book"):
        try:
            time_start = time.time()
            # 1. AI конвертация в Markdown + картинки
            md_content, images, meta = engine.process(pdf_file)
            time_taken = time.time() - time_start
            try:
                stats.update(md_content, meta, time_taken)
            except Exception as e:
                print(f"Warning: Failed to update stats for {pdf_file.name}: {e}")

            # 2. Сборка EPUB через Pandoc
            output_filename = pdf_file.stem + ".epub"
            output_path = args.destination_path / output_filename
            
            builder.build_epub(
                markdown_content=md_content,
                images=images,
                output_path=output_path,
                title=meta.get("title", pdf_file.stem)
            )
            
        except Exception as e:
            print(f"\nFailed to convert {pdf_file.name}: {e}")
            continue

    print(f"\nDone! Files saved to {args.destination_path}")
    stats_output_path = args.destination_path / "conversion_stats.txt"
    try:
        stats.save(stats_output_path)
        print(f"Conversion statistics saved to {stats_output_path}")
    except Exception as e:
        print(f'Error while saving stats: {e}')

if __name__ == "__main__":
    main()
