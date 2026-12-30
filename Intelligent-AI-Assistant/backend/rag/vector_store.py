
import chromadb
from sentence_transformers import SentenceTransformer

class VectorStore:

    def __init__(self):
        self.embedding_model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        self.client = chromadb.PersistentClient(
            path="./chroma_db"
        )

        self.collection = self.client.get_or_create_collection(
            name="knowledge_base"
        )

    def add_documents(self, chunks):

        embeddings = self.embedding_model.encode(
            chunks
        ).tolist()

        existing_count = self.collection.count()

        ids = [
            f"document_{existing_count + i}"
            for i in range(len(chunks))
        ]

        self.collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings
        )

        return len(chunks)

    def search_documents(self, question, top_k=3):

        query_embedding = self.embedding_model.encode(
            [question]
        ).tolist()

        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=min(top_k, self.collection.count())
        )

        return results.get("documents", [[]])[0]
