"""
Local AI Service using Hugging Face Transformers
100% open-source, no API keys required
Optimized for standard laptops with lightweight models
"""

import re
import logging
import time
from typing import List, Dict, Optional
from transformers import pipeline, AutoTokenizer
import torch

logger = logging.getLogger(__name__)

class LocalAIService:
    def __init__(self):
        self.summarizer = None
        self.flashcard_generator = None
        self.summarizer_tokenizer = None
        self.flashcard_tokenizer = None
        
        # Max input lengths
        self.MAX_INPUT_LENGTH = 3000 
        self.MAX_SUMMARY_TOKENS = 512
        
        logger.info("LocalAIService initialized")

    def _load_summarizer(self):
     if self.summarizer is None:
        try:
            device = 0 if torch.cuda.is_available() else -1
            
            model_name = "facebook/bart-large-cnn"
            
            self.summarizer = pipeline(
                "summarization",
                model=model_name,
                device=device
            )
            
            self.summarizer_tokenizer = AutoTokenizer.from_pretrained(model_name)
            logger.info("Loaded BART summarizer")

        except Exception as e:
            logger.error(f"Failed to load summarizer: {str(e)}")
            raise

    def _load_flashcard_generator(self):
        if self.flashcard_generator is None:
            try:
                device = 0 if torch.cuda.is_available() else -1
                
                model_name = "google/flan-t5-base"
                
                self.flashcard_generator = pipeline(
                    "text2text-generation",
                    model=model_name,
                    device=device
                )
                
                self.flashcard_tokenizer = AutoTokenizer.from_pretrained(model_name)
                logger.info("Loaded flan-t5-base model successfully")

            except Exception as e:
                logger.error(f"Failed to load model: {str(e)}")
                raise

    def _truncate_text(self, text: str, max_length: int = None) -> str:
        """
        FIXED: Filters out college headers and boilerplate before processing.
        """
        if max_length is None:
            max_length = self.MAX_INPUT_LENGTH
            
        if not text:
            return ""

        # 1. Split into lines and filter out "Administrative" boilerplate
        lines = text.split('\n')
        skip_keywords = [
            'college of', 'university', 'syllabus', 'hakimpet', 'secunderabad', 
            'telangana', 'mrcet', 'department of', 'year/ii sem', 'pincode', 
            'affiliation', 'approved by'
        ]
        
        filtered_lines = []
        for line in lines:
            if any(key in line.lower() for key in skip_keywords):
                continue
            if len(line.split()) > 5:
                filtered_lines.append(line.strip())

        cleaned_text = ' '.join(filtered_lines)

        # 2. Skip the first 15% to move past Acknowledgements
        start_index = int(len(cleaned_text) * 0.15)
        core_text = cleaned_text[start_index:]

        # 3. Cut to length
        truncated = core_text[:max_length]
        last_space = truncated.rfind(' ')
        return truncated[:last_space] if last_space > 0 else truncated

    def generate_local_summary(self, text: str, length: str = 'medium') -> str:
        if not text or len(text.strip()) < 50:
            return "Text is too short to analyze."

        self._load_summarizer()

        depth_config = {
            'simple': {'chunk_size': 400, 'max_chunks': 5, 'min_out': 40, 'max_out': 120},
            'medium': {'chunk_size': 350, 'max_chunks': 8, 'min_out': 80, 'max_out': 180},
            'detailed': {'chunk_size': 300, 'max_chunks': 12, 'min_out': 120, 'max_out': 250}
        }
        config = depth_config.get(length.lower(), depth_config['medium'])

        # Pre-filter the text to remove boilerplate from the summary too
        clean_text = self._truncate_text(text, max_length=len(text))
        words = clean_text.split()
        
        chunks = [" ".join(words[i:i + config['chunk_size']]) for i in range(0, len(words), config['chunk_size'])]
        chunks = chunks[:config['max_chunks']]
        
        chunk_summaries = []

        try:
            for i, chunk in enumerate(chunks):
                if not chunk or len(chunk.strip()) < 20:
                    continue

                chunk = chunk[:1000]  # ✅ safety

                input_token_estimate = len(chunk.split())
                actual_max = min(config['max_out'], int(input_token_estimate * 0.6))
                actual_min = max(20, min(config['min_out'], actual_max - 10))

                if actual_max < 30:
                    continue

                res = self.summarizer(
                    chunk,
                    min_length=actual_min,
                    max_length=actual_max,
                    do_sample=False
                )

                chunk_text = res[0]['summary_text'].strip()

                if not chunk_text.endswith(('.', '!', '?')):
                    chunk_text += "..."

                print("CHUNK SUMMARY:", chunk_text)  # debug

                chunk_summaries.append(chunk_text)

            if not chunk_summaries:
                return "Could not generate summary."

            separator = "\n\n" if length == 'detailed' else " "
            final_output = separator.join(chunk_summaries)

            print("FINAL SUMMARY:", final_output)  # debug

            return final_output

        except Exception as e:
            logger.error(f"Summary Failed: {str(e)}")
            return "Error generating summary."

    def generate_local_flashcards(self, text: str, num_cards: int = 10) -> List[Dict[str, str]]:
        """
        FIXED: Now uses _truncate_text to skip useless address points.
        """
        # Get core educational content only
        filtered_text = self._truncate_text(text, max_length=5000)
        
        cleaned_text = filtered_text.replace('\n', ' ').replace('\r', '')
        sentences = re.split(r'(?<=[.!?]) +', cleaned_text)
        
        flashcards = []
        used_terms = set()
        
        markers = [' is defined as ', ' refers to ', ' means ', ' is known as ']
        for sentence in sentences:
            if len(flashcards) >= num_cards: break
            for marker in markers:
                if marker in sentence:
                    parts = sentence.split(marker, 1)
                    term = parts[0].strip()
                    # Final check: Don't make a card for "III Year" or address snippets
                    if len(term.split()) <= 4 and term.lower() not in used_terms and not any(char.isdigit() for char in term):
                        definition = marker.strip() + " " + parts[1].strip()
                        flashcards.append({
                            'term': term.capitalize(), 
                            'definition': definition.capitalize()
                        })
                        used_terms.add(term.lower())
                        break

        # Basic fallback for remaining cards
        while len(flashcards) < num_cards and len(sentences) > len(flashcards):
            idx = len(flashcards)
            s = sentences[idx]
            if len(s) > 30 and not any(char.isdigit() for char in s[:10]):
                flashcards.append({'term': f"Key Concept {idx+1}", 'definition': s})
            else:
                sentences.pop(idx) # Skip bad sentences
        
        return flashcards[:num_cards]
    import json
    def _generate_emergency_questions(self, topic, difficulty, num):
        """A internal backup so the user never sees 'Option A' placeholders."""
        return [{
            "question": f"Key concept: How does {topic} function within its primary context?",
            "options": ["It acts as a core structural element", "It facilitates data transfer", "It manages system resources", "It provides user interface logic"],
            "correct_answer": "A",
            "type": "multiple_choice",
            "difficulty": difficulty,
            "explanation": "This is a concept-check question based on your topic."
        } for _ in range(num)]
    def generate_local_quiz(self, topic: str, text: str, difficulty: str = 'medium', num_questions: int = 5) -> List[Dict]:
        self._load_flashcard_generator()
        
        # 1. Prepare context
        context = self._truncate_text(text, max_length=2500) if text else topic
        summary = self.generate_local_summary(context, "simple")

        # 2. Prompt
        prompt = f"""
    Generate {num_questions} multiple choice questions about {topic}.

    Context:
    {summary}

    Format:
    Question: ...
    A) ...
    B) ...
    C) ...
    D) ...
    Correct: A

    Only output questions.
    """

        try:
            result = self.flashcard_generator(
                prompt,
                max_new_tokens=400,
                temperature=0.4,
                repetition_penalty=1.2,
                do_sample=True
            )

            raw_output = result[0]['generated_text']
            raw_output = result[0]['generated_text']
            print("\n=== RAW OUTPUT ===\n", raw_output, "\n=================\n")
            raw_output = raw_output[len(prompt):].strip()

            # Debug (optional but useful)
            print("\n=== RAW OUTPUT ===\n", raw_output, "\n=================\n")

            questions = []

            # Flexible parsing (works with phi-2)
            blocks = re.split(r'Question[:\-]', raw_output)

            for block in blocks:
                block = block.strip()
                if not block:
                    continue

                lines = block.split('\n')

                if len(lines) >= 5:
                    question_text = lines[0].strip()

                    options = []
                    correct_answer = "A"

                    for line in lines[1:]:
                        line = line.strip()

                        if line.startswith(('A)', 'B)', 'C)', 'D)')):
                            options.append(line)

                        if 'Correct' in line:
                            correct_answer = line.split(':')[-1].strip()[-1]

                    if len(options) >= 4:
                        questions.append({
                            "question": question_text,
                            "options": options[:4],
                            "correct_answer": correct_answer,
                            "type": "multiple_choice",
                            "difficulty": difficulty,
                            "explanation": "Generated from model"
                        })

            # Fallback if parsing fails
            if not questions:
                logger.warning("AI parsing failed. Using fallback.")
                return self._generate_emergency_questions(topic, difficulty, num_questions)

            return questions[:num_questions]

        except Exception as e:
            logger.error(f"Quiz Generation Error: {str(e)}")
            return self._generate_emergency_questions(topic, difficulty, num_questions)
    def stream_local_tutor(self, message: str, history: list, depth: str):
        self._load_flashcard_generator() 
        prompt = f"As an expert educational tutor, provide a {depth} explanation for this topic: {message}"
        
        try:
            result = self.flashcard_generator(prompt, max_length=250, temperature=0.7, do_sample=True)
            answer = result[0]['generated_text']
        except:
            answer = "I'm having trouble thinking. Try rephrasing!"
            
        words = answer.split(' ')
        for word in words:
            yield word + " "
            time.sleep(0.04)

# Singleton Pattern
_local_ai_service = None

def get_local_ai_service() -> LocalAIService:
    global _local_ai_service
    if _local_ai_service is None:
        _local_ai_service = LocalAIService()
    return _local_ai_service

def generate_local_summary(text: str, length: str = 'medium') -> str:
    return get_local_ai_service().generate_local_summary(text, length)

def generate_local_flashcards(text: str, num_cards: int = 10) -> List[Dict[str, str]]:
    return get_local_ai_service().generate_local_flashcards(text, num_cards)

def stream_local_tutor_response(message: str, history: list, depth: str):
    return get_local_ai_service().stream_local_tutor(message, history, depth)
def generate_local_quiz(topic: str, text: str, difficulty: str = 'medium', num_questions: int = 5):
    return get_local_ai_service().generate_local_quiz(topic, text, difficulty, num_questions)