import re
import logging
import time
import torch
from sentence_transformers import SentenceTransformer, util

logger = logging.getLogger(__name__)

class SemanticTutor:
    """
    SBERT-powered Semantic Search Engine.
    Extracts the exact answer from the user's uploaded document using vector embeddings.
    """
    def __init__(self):
        self.model = None

    def _load_model(self):
        """Lazy load the SBERT model"""
        if self.model is None:
            logger.info("Loading SBERT model (all-MiniLM-L6-v2)...")
            # This is the gold-standard lightweight model. It's extremely fast and only ~80MB!
            self.model = SentenceTransformer('all-MiniLM-L6-v2')
            logger.info("SBERT loaded successfully!")

    def _chunk_text(self, text: str, chunk_size: int = 3) -> list:
        """Splits the massive document into readable, bite-sized chunks (3 sentences each)"""
        # Split by periods, question marks, or exclamation points
        sentences = re.split(r'(?<=[.!?]) +', text.replace('\n', ' '))
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        chunks = []
        for i in range(0, len(sentences), chunk_size):
            chunk = " ".join(sentences[i:i+chunk_size])
            chunks.append(chunk)
        return chunks

    def find_best_answer_in_text(self, user_query: str, document_text: str) -> str:
        """The core SBERT logic from your old support bot!"""
        if not document_text or len(document_text.strip()) < 10:
            return "It looks like the document you are asking about is empty!"

        self._load_model()

        # 1. Break the document into chunks
        chunks = self._chunk_text(document_text, chunk_size=3)
        if not chunks:
            return "I couldn't extract any readable text from this document."

        try:
            # 2. Encode the query and the document chunks into vector embeddings
            query_embedding = self.model.encode(user_query, convert_to_tensor=True)
            chunk_embeddings = self.model.encode(chunks, convert_to_tensor=True)

            # 3. Calculate Cosine Similarity
            cosine_scores = util.cos_sim(query_embedding, chunk_embeddings)[0]

            # 4. Find the highest scoring chunk
            best_idx = torch.argmax(cosine_scores).item()
            best_score = cosine_scores[best_idx].item()
            
            logger.info(f"SBERT Match Score: {best_score:.2f}")

            # 5. Confidence Threshold Logic
            if best_score > 0.35:  # Medium-to-High confidence match
                return f"Based on your document: {chunks[best_idx]}"
            else:
                return "I scanned the document, but I couldn't find a highly confident answer to that specific question. Could you try rephrasing it?"
                
        except Exception as e:
            logger.error(f"SBERT Error: {str(e)}")
            return "I encountered a math error while trying to scan the document."


# --- Singleton Instance & Streaming Wrapper ---
_semantic_tutor = None

def get_semantic_tutor() -> SemanticTutor:
    global _semantic_tutor
    if _semantic_tutor is None:
        _semantic_tutor = SemanticTutor()
    return _semantic_tutor

def stream_semantic_tutor_response(user_query: str, document_text: str):
    """
    Simulates a streaming response so your React frontend's typing effect still works perfectly!
    """
    tutor = get_semantic_tutor()
    answer = tutor.find_best_answer_in_text(user_query, document_text)
    
    # Stream it word-by-word back to the frontend
    words = answer.split(' ')
    for word in words:
        yield word + " "
        time.sleep(0.05)