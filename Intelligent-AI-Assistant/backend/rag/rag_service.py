
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from rag.vector_store import VectorStore


class RAGService:

    def __init__(self):
        self.vector_store = VectorStore()

        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=500,
            chunk_overlap=50
        )

    def process_pdf(self, file_path):

        reader = PdfReader(file_path)

        text = ""

        for page in reader.pages:
            page_text = page.extract_text()

            if page_text:
                text += page_text + "\n"

        if not text.strip():
            raise ValueError("No readable text found in PDF")

        chunks = self.text_splitter.split_text(text)

        total_chunks = self.vector_store.add_documents(
            chunks
        )

        return {
            "message": "PDF processed successfully",
            "total_pages": len(reader.pages),
            "total_chunks": total_chunks
        }

    def ask_question(self, question):

        relevant_chunks = self.vector_store.search_documents(
            question
        )

        if not relevant_chunks:
            return "No relevant documents found."

        context = "\n\n".join(relevant_chunks)

        return context
