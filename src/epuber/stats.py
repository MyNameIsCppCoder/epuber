class StatsSaver:
    def __init__(self) -> None:
        self.stats = {
            "total_pdfs": 0,
            "total_pages": 0,
            "total_images": 0,
            "total_processing_time": 0.0,
            "total_words": 0
        }

    def update(self, full_text, out_meta, time_taken):
        self.stats["total_pdfs"] += 1
        self.stats["total_pages"] += out_meta.get("num_pages", 0)
        self.stats["total_images"] += out_meta.get("num_images", 0)
        self.stats["total_words"] += len(full_text.split())
        self.stats["total_processing_time"] += time_taken

    def save(self, output_path):
        with open(output_path, "w", encoding="utf-8") as f:
            f.write("PDF Conversion Statistics\n")
            f.write("=========================\n")
            f.write(f"Total PDFs processed: {self.stats['total_pdfs']}\n")
            f.write(f"Total pages processed: {self.stats['total_pages']}\n")
            f.write(f"Total images extracted: {self.stats['total_images']}\n")
            f.write(f"Total words extracted: {self.stats['total_words']}\n")
            f.write(f"Total processing time (seconds): {self.stats['total_processing_time']:.2f}\n")

    