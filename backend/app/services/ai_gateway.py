import openai
import os
from typing import List, Dict, Generator
import json

class AIGateway:
    """AI Gateway for LLM integration - handles all AI operations"""
    
    def __init__(self):
        self.api_key = os.getenv('OPENAI_API_KEY')
        self.model = os.getenv('AI_MODEL', 'gpt-4')
        self.temperature = float(os.getenv('AI_TEMPERATURE', '0.7'))
        openai.api_key = self.api_key
    
    def stream_tutor_response(
        self, 
        user_message: str, 
        conversation_history: List[Dict],
        depth: str = 'detailed'
    ) -> Generator[str, None, None]:
        """
        Stream AI tutor response with context awareness
        FR2.2, FR2.3, FR2.6
        """
        system_prompt = self._get_tutor_system_prompt(depth)
        
        messages = [{'role': 'system', 'content': system_prompt}]
        messages.extend(conversation_history[-10:])  # Last 10 messages for context
        messages.append({'role': 'user', 'content': user_message})
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                stream=True
            )
            
            for chunk in response:
                if chunk.choices[0].delta.get('content'):
                    yield chunk.choices[0].delta.content
        
        except Exception as e:
            yield f"Error: Unable to get response from AI. {str(e)}"
    
    def generate_tutor_response(
        self, 
        user_message: str, 
        conversation_history: List[Dict],
        depth: str = 'detailed'
    ) -> str:
        """Non-streaming version for testing"""
        system_prompt = self._get_tutor_system_prompt(depth)
        
        messages = [{'role': 'system', 'content': system_prompt}]
        messages.extend(conversation_history[-10:])
        messages.append({'role': 'user', 'content': user_message})
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error: {str(e)}"
    
    def generate_quiz(
        self, 
        topic: str, 
        content: str = None,
        difficulty: str = 'medium',
        num_questions: int = 10,
        question_types: List[str] = None
    ) -> List[Dict]:
        """
        Generate adaptive quiz questions
        FR3.1, FR3.2
        """
        if question_types is None:
            question_types = ['multiple_choice', 'true_false', 'short_answer']
        
        prompt = f"""Generate {num_questions} quiz questions about: {topic}

Difficulty level: {difficulty}
Question types to include: {', '.join(question_types)}

{f'Based on this content: {content[:2000]}' if content else ''}

Return ONLY a JSON array with this exact structure:
[
  {{
    "question": "question text",
    "type": "multiple_choice",
    "options": ["A", "B", "C", "D"],
    "correct_answer": "A",
    "explanation": "why this is correct",
    "difficulty": "medium"
  }}
]

Ensure variety: include {len(question_types)} different types.
For true/false: use options ["True", "False"]
For short_answer: omit options field
"""
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are a quiz generator. Return only valid JSON arrays.'},
                    {'role': 'user', 'content': prompt}
                ],
                temperature=0.7
            )
            
            content = response.choices[0].message.content.strip()
            
            # Extract JSON from markdown code blocks if present
            if content.startswith('```'):
                content = content.split('```')[1]
                if content.startswith('json'):
                    content = content[4:]
            
            questions = json.loads(content)
            return questions
        
        except Exception as e:
            print(f"Quiz generation error: {e}")
            return self._get_fallback_quiz(topic, num_questions)
    
    def adjust_quiz_difficulty(
        self,
        current_score: float,
        current_difficulty: str
    ) -> str:
        """
        Adaptive difficulty logic
        FR3.3
        """
        if current_score >= 80 and current_difficulty != 'hard':
            return 'hard' if current_difficulty == 'medium' else 'medium'
        elif current_score <= 40 and current_difficulty != 'easy':
            return 'easy' if current_difficulty == 'medium' else 'medium'
        return current_difficulty
    
    def summarize_content(
        self,
        content: str,
        length: str = 'medium'
    ) -> str:
        """
        Summarize uploaded content
        FR4.2
        """
        length_tokens = {
            'short': 150,
            'medium': 300,
            'detailed': 500
        }
        
        max_tokens = length_tokens.get(length, 300)
        
        prompt = f"""Summarize the following educational content in a {length} format.
Focus on key concepts, main ideas, and important details.

Content:
{content[:4000]}

Provide a clear, well-structured summary."""
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are an educational content summarizer.'},
                    {'role': 'user', 'content': prompt}
                ],
                max_tokens=max_tokens,
                temperature=0.5
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error summarizing content: {str(e)}"
    
    def generate_flashcards(
        self,
        content: str,
        num_cards: int = 10
    ) -> List[Dict]:
        """
        Generate flashcards from content
        FR4.3
        """
        prompt = f"""Extract {num_cards} key terms and definitions from this content for flashcard creation.

Content:
{content[:3000]}

Return ONLY a JSON array:
[
  {{"term": "key term", "definition": "clear definition"}},
  ...
]
"""
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are a flashcard generator. Return only valid JSON.'},
                    {'role': 'user', 'content': prompt}
                ],
                temperature=0.5
            )
            
            content = response.choices[0].message.content.strip()
            if content.startswith('```'):
                content = content.split('```')[1]
                if content.startswith('json'):
                    content = content[4:]
            
            flashcards = json.loads(content)
            return flashcards[:num_cards]
        
        except Exception as e:
            print(f"Flashcard generation error: {e}")
            return []
    
    def _get_tutor_system_prompt(self, depth: str) -> str:
        """System prompt for AI tutor based on depth"""
        base = """You are an expert AI tutor on LearnSphere. Your role is to:
- Provide clear, accurate educational explanations
- Adapt to the student's level of understanding
- Use examples and analogies when helpful
- Encourage critical thinking
- Be patient and supportive
"""
        
        if depth == 'simple':
            return base + "\nExplain concepts simply, as if to a beginner. Use analogies and avoid jargon."
        elif depth == 'detailed':
            return base + "\nProvide comprehensive explanations with technical details, examples, and deeper insights."
        else:
            return base + "\nProvide clear explanations that balance detail with accessibility."
    
    def _get_fallback_quiz(self, topic: str, num: int) -> List[Dict]:
        """Fallback quiz if AI generation fails"""
        return [
            {
                "question": f"Sample question about {topic}",
                "type": "multiple_choice",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "correct_answer": "Option A",
                "explanation": "This is a fallback question.",
                "difficulty": "medium"
            }
            for _ in range(num)
        ]


# Singleton instance
ai_gateway = AIGateway()