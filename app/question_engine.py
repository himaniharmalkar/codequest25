"""
Advanced Question Generation Engine for CodeQuest
Implements adaptive question generation based on user responses
"""

import json
import random
import logging
from typing import Dict, List, Any, Tuple
from datetime import datetime

logger = logging.getLogger(__name__)

class AdaptiveQuestionEngine:
    """Advanced question generation engine with adaptive capabilities"""
    
    def __init__(self, question_bank_path='question_bank.json'):
        self.question_bank_path = question_bank_path
        self.question_bank = self.load_question_bank()
        self.user_responses = []
        self.performance_metrics = {}
        
    def load_question_bank(self):
        """Load question bank from JSON file"""
        try:
            with open(self.question_bank_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load question bank: {e}")
            return {}
    
    def analyze_user_performance(self, responses: List[Dict]) -> Dict[str, Any]:
        """Analyze user responses to identify strengths and weaknesses"""
        if not responses:
            return {'weak_areas': [], 'strong_areas': [], 'difficulty_level': 'medium'}
        
        # Track performance by category and difficulty
        category_performance = {}
        difficulty_performance = {}
        total_questions = len(responses)
        correct_answers = sum(1 for r in responses if r.get('correct', False))
        
        for response in responses:
            category = response.get('category', 'General')
            difficulty = response.get('difficulty', 'medium')
            is_correct = response.get('correct', False)
            
            # Track category performance
            if category not in category_performance:
                category_performance[category] = {'correct': 0, 'total': 0}
            category_performance[category]['total'] += 1
            if is_correct:
                category_performance[category]['correct'] += 1
            
            # Track difficulty performance
            if difficulty not in difficulty_performance:
                difficulty_performance[difficulty] = {'correct': 0, 'total': 0}
            difficulty_performance[difficulty]['total'] += 1
            if is_correct:
                difficulty_performance[difficulty]['correct'] += 1
        
        # Calculate performance percentages
        weak_areas = []
        strong_areas = []
        
        for category, perf in category_performance.items():
            percentage = (perf['correct'] / perf['total']) * 100
            if percentage < 60:  # Below 60% is considered weak
                weak_areas.append(category)
            elif percentage > 80:  # Above 80% is considered strong
                strong_areas.append(category)
        
        # Determine overall difficulty level
        overall_percentage = (correct_answers / total_questions) * 100
        if overall_percentage < 40:
            difficulty_level = 'easy'
        elif overall_percentage > 80:
            difficulty_level = 'hard'
        else:
            difficulty_level = 'medium'
        
        return {
            'weak_areas': weak_areas,
            'strong_areas': strong_areas,
            'difficulty_level': difficulty_level,
            'overall_percentage': overall_percentage,
            'category_performance': category_performance,
            'difficulty_performance': difficulty_performance
        }
    
    def generate_adaptive_questions(self, test_type: str, level: str, user_responses: List[Dict], 
                                  count: int = 10) -> List[Dict]:
        """Generate adaptive questions based on user performance"""
        
        # Analyze user performance
        performance = self.analyze_user_performance(user_responses)
        
        # Determine question selection strategy
        questions = []
        
        if not user_responses:
            # First set of questions - use standard selection
            questions = self.get_initial_questions(test_type, level, count)
        else:
            # Adaptive selection based on performance
            questions = self.get_adaptive_questions(test_type, level, performance, count)
        
        # Enhance questions with metadata
        for i, question in enumerate(questions):
            question['id'] = i + 1
            question['generated_at'] = datetime.now().isoformat()
            question['adaptive'] = len(user_responses) > 0
        
        return questions
    
    def get_initial_questions(self, test_type: str, level: str, count: int) -> List[Dict]:
        """Get initial set of questions for a test"""
        questions = []
        
        # Get questions from question bank
        if test_type in self.question_bank.get('Programming Languages', {}):
            lang_questions = self.question_bank['Programming Languages'][test_type]
            
            # Select questions based on level
            if level in lang_questions:
                available_questions = lang_questions[level]
                questions = random.sample(available_questions, min(count, len(available_questions)))
            else:
                # Fallback to mixed difficulty
                all_questions = []
                for diff in ['easy', 'medium', 'hard']:
                    if diff in lang_questions:
                        all_questions.extend(lang_questions[diff])
                questions = random.sample(all_questions, min(count, len(all_questions)))
        
        # If not enough questions, generate generic ones
        while len(questions) < count:
            questions.append(self.generate_generic_question(test_type, level))
        
        return questions[:count]
    
    def get_adaptive_questions(self, test_type: str, level: str, performance: Dict, count: int) -> List[Dict]:
        """Get adaptive questions based on user performance"""
        questions = []
        weak_areas = performance.get('weak_areas', [])
        strong_areas = performance.get('strong_areas', [])
        difficulty_level = performance.get('difficulty_level', 'medium')
        
        # 70% focus on weak areas, 30% on general topics
        weak_area_count = int(count * 0.7)
        general_count = count - weak_area_count
        
        # Get questions focusing on weak areas
        if weak_areas:
            questions.extend(self.get_questions_for_areas(test_type, weak_areas, weak_area_count, difficulty_level))
        
        # Get general questions
        questions.extend(self.get_initial_questions(test_type, level, general_count))
        
        # If not enough questions, fill with generic ones
        while len(questions) < count:
            questions.append(self.generate_generic_question(test_type, level))
        
        return questions[:count]
    
    def get_questions_for_areas(self, test_type: str, areas: List[str], count: int, difficulty: str) -> List[Dict]:
        """Get questions focusing on specific weak areas"""
        questions = []
        
        # Map areas to question categories
        area_mapping = {
            'OOP Concepts': ['oop', 'object-oriented', 'inheritance', 'polymorphism'],
            'Data Structures': ['array', 'list', 'stack', 'queue', 'tree'],
            'Algorithms': ['sorting', 'searching', 'recursion', 'algorithm'],
            'Basic Syntax': ['syntax', 'variable', 'function', 'method'],
            'Exception Handling': ['exception', 'error', 'try-catch'],
            'Memory Management': ['memory', 'pointer', 'reference', 'garbage'],
            'Concurrency': ['thread', 'multithreading', 'async', 'parallel']
        }
        
        for area in areas:
            if area in area_mapping:
                keywords = area_mapping[area]
                area_questions = self.find_questions_by_keywords(test_type, keywords, difficulty)
                questions.extend(area_questions)
        
        # Remove duplicates and return requested count
        unique_questions = []
        seen_questions = set()
        
        for q in questions:
            question_text = q.get('template', '') or q.get('question', '')
            if question_text not in seen_questions:
                unique_questions.append(q)
                seen_questions.add(question_text)
        
        return unique_questions[:count]
    
    def find_questions_by_keywords(self, test_type: str, keywords: List[str], difficulty: str) -> List[Dict]:
        """Find questions containing specific keywords"""
        questions = []
        
        if test_type in self.question_bank.get('Programming Languages', {}):
            lang_questions = self.question_bank['Programming Languages'][test_type]
            
            # Search in specified difficulty level
            if difficulty in lang_questions:
                for question in lang_questions[difficulty]:
                    question_text = question.get('template', '').lower()
                    if any(keyword.lower() in question_text for keyword in keywords):
                        questions.append(question)
            
            # If not enough questions, search in other difficulties
            if len(questions) < 5:
                for diff in ['easy', 'medium', 'hard']:
                    if diff != difficulty and diff in lang_questions:
                        for question in lang_questions[diff]:
                            question_text = question.get('template', '').lower()
                            if any(keyword.lower() in question_text for keyword in keywords):
                                questions.append(question)
        
        return questions
    
    def generate_generic_question(self, test_type: str, level: str) -> Dict:
        """Generate a generic question when specific ones aren't available"""
        generic_questions = {
            'java': [
                {
                    'template': 'What is the main principle of Object-Oriented Programming in Java?',
                    'options': ['Encapsulation', 'Compilation', 'Interpretation', 'Documentation'],
                    'correct': 0,
                    'difficulty': level,
                    'category': 'OOP Concepts'
                },
                {
                    'template': 'Which keyword is used to create a class in Java?',
                    'options': ['class', 'Class', 'create', 'new'],
                    'correct': 0,
                    'difficulty': level,
                    'category': 'Basic Syntax'
                },
                {
                    'template': 'What is the size of int data type in Java?',
                    'options': ['16 bits', '32 bits', '64 bits', '8 bits'],
                    'correct': 1,
                    'difficulty': level,
                    'category': 'Data Types'
                }
            ],
            'python': [
                {
                    'template': 'What is the correct way to create a list in Python?',
                    'options': ['list()', '[]', 'new list()', 'Both A and B'],
                    'correct': 3,
                    'difficulty': level,
                    'category': 'Data Structures'
                },
                {
                    'template': 'Which keyword is used to define a function in Python?',
                    'options': ['function', 'def', 'func', 'define'],
                    'correct': 1,
                    'difficulty': level,
                    'category': 'Basic Syntax'
                },
                {
                    'template': 'What is the result of 3 ** 2 in Python?',
                    'options': ['6', '9', '5', '8'],
                    'correct': 1,
                    'difficulty': level,
                    'category': 'Basic Syntax'
                }
            ],
            'cpp': [
                {
                    'template': 'What is the correct way to declare a pointer in C++?',
                    'options': ['int* ptr', 'int *ptr', 'int ptr*', 'Both A and B'],
                    'correct': 3,
                    'difficulty': level,
                    'category': 'Memory Management'
                },
                {
                    'template': 'Which operator is used for dynamic memory allocation in C++?',
                    'options': ['new', 'malloc', 'alloc', 'create'],
                    'correct': 0,
                    'difficulty': level,
                    'category': 'Memory Management'
                },
                {
                    'template': 'What is the size of char data type in C++?',
                    'options': ['1 byte', '2 bytes', '4 bytes', '8 bytes'],
                    'correct': 0,
                    'difficulty': level,
                    'category': 'Data Types'
                }
            ]
        }
        
        questions = generic_questions.get(test_type, generic_questions['java'])
        return random.choice(questions)
    
    def calculate_difficulty_adjustment(self, performance: Dict) -> str:
        """Calculate appropriate difficulty level based on performance"""
        overall_percentage = performance.get('overall_percentage', 50)
        
        if overall_percentage < 30:
            return 'easy'
        elif overall_percentage > 80:
            return 'hard'
        else:
            return 'medium'
    
    def get_question_statistics(self) -> Dict[str, Any]:
        """Get statistics about available questions"""
        stats = {
            'total_questions': 0,
            'by_language': {},
            'by_difficulty': {'easy': 0, 'medium': 0, 'hard': 0},
            'by_category': {}
        }
        
        if 'Programming Languages' in self.question_bank:
            for lang, difficulties in self.question_bank['Programming Languages'].items():
                lang_count = 0
                for diff, questions in difficulties.items():
                    count = len(questions)
                    lang_count += count
                    stats['by_difficulty'][diff] += count
                stats['by_language'][lang] = lang_count
                stats['total_questions'] += lang_count
        
        return stats

# Global question engine instance
question_engine = AdaptiveQuestionEngine()
