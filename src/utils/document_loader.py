import os
from pathlib import Path
from PyPDF2 import PdfReader
from typing import List, Dict

class DocumentLoader:
    def __init__(self, chunk_size: int = 1000):
        self.chunk_size = chunk_size
        self.docs_path = Path(__file__).parent.parent.parent / 'Docs'

    def load_documents(self) -> List[Dict]:
        documents = []
        if not self.docs_path.exists():
            return documents

        for pdf_file in self.docs_path.glob('*.pdf'):
            try:
                reader = PdfReader(str(pdf_file))
                text = ""
                for page in reader.pages:
                    text += page.extract_text()

                # Split into chunks
                chunks = self._chunk_text(text)
                
                # Create document objects
                for i, chunk in enumerate(chunks):
                    documents.append({
                        "content": chunk,
                        "metadata": {
                            "source": pdf_file.name,
                            "chunk": i,
                            "total_chunks": len(chunks)
                        }
                    })
            except Exception as e:
                print(f"Error processing {pdf_file}: {e}")
                continue

        return documents

    def _chunk_text(self, text: str) -> List[str]:
        words = text.split()
        chunks = []
        current_chunk = []
        current_length = 0

        for word in words:
            current_length += len(word) + 1  # +1 for space
            if current_length > self.chunk_size:
                chunks.append(' '.join(current_chunk))
                current_chunk = [word]
                current_length = len(word)
            else:
                current_chunk.append(word)

        if current_chunk:
            chunks.append(' '.join(current_chunk))

        return chunks