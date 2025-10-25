"""
Analytics Engine for CodeQuest
Provides statistical analysis and learning resources based on user performance
"""

import json
from collections import defaultdict
from typing import Dict, List, Any, Tuple

class AnalyticsEngine:
    """Analyzes user performance and provides learning resources"""
    
    # YouTube playlists and resources by topic
    LEARNING_RESOURCES = {
        'java': {
            'OOP': {
                'title': 'Object-Oriented Programming',
                'resources': [
                    {'title': 'Java OOP Complete Tutorial', 'url': 'https://www.youtube.com/playlist?list=PLsyeobzWxl7oa1WO9n4cP3OY9nOtUcZIg', 'channel': 'Telusko'},
                    {'title': 'OOP Concepts in Java', 'url': 'https://www.youtube.com/watch?v=MmKyyYvVMKU', 'channel': 'ProgrammingKnowledge'},
                    {'title': 'Inheritance, Polymorphism & Encapsulation', 'url': 'https://www.youtube.com/live/og3AyqD5J_g?si=T_UrW_w1r2YYLI5m', 'channel': 'Telusko'},
                ]
            },
            'Collections': {
                'title': 'Collections Framework',
                'resources': [
                    {'title': 'Java Collections Framework', 'url': 'https://www.youtube.com/playlist?list=PL9gnSGHSqcno9kbNV8VLmQAjBgZ2RG4RG', 'channel': 'Telusko'},
                    {'title': 'ArrayList, HashMap, HashSet', 'url': 'https://www.youtube.com/watch?v=6e_G7a8pN-E', 'channel': 'Code With Harry'},
                    {'title': 'Iterator and Comparator', 'url': 'https://www.youtube.com/watch?v=XZy9i6Y4dgs', 'channel': 'ProgrammingKnowledge'},
                ]
            },
            'Exceptions': {
                'title': 'Exception Handling',
                'resources': [
                    {'title': 'Java Exception Handling', 'url': 'https://www.youtube.com/watch?v=LlCCGcG8D38', 'channel': 'Telusko'},
                    {'title': 'Try-Catch-Finally Explained', 'url': 'https://www.youtube.com/watch?v=CRyGM67W5qk', 'channel': 'Code With Harry'},
                    {'title': 'Custom Exceptions', 'url': 'https://www.youtube.com/watch?v=u2aQfmhx_O4', 'channel': 'ProgrammingKnowledge'},
                ]
            },
            'Multithreading': {
                'title': 'Multithreading & Concurrency',
                'resources': [
                    {'title': 'Java Multithreading', 'url': 'https://www.youtube.com/playlist?list=PL9gnSGHSqcnoqBnwKVNqLOKHfUvWXFh7l', 'channel': 'Telusko'},
                    {'title': 'Threads, Synchronization & Locks', 'url': 'https://www.youtube.com/watch?v=Z-yx0aO2-6U', 'channel': 'Code With Harry'},
                ]
            },
            'General': {
                'title': 'Java Fundamentals',
                'resources': [
                    {'title': 'Complete Java Tutorial', 'url': 'https://www.youtube.com/playlist?list=PL9gnSGHSqcnMztKLvXmKfRvh6gkWBz8TP', 'channel': 'Telusko'},
                    {'title': 'Java Basics for Beginners', 'url': 'https://www.youtube.com/watch?v=eIrMbAQSu4A', 'channel': 'Code With Harry'},
                ]
            }
        },
        'python': {
            'Data_Structures': {
                'title': 'Data Structures',
                'resources': [
                    {'title': 'Python Data Structures', 'url': 'https://www.youtube.com/playlist?list=PL9nxfqo_r8jvXmhkqh4W6u7w-Hzv3hDeg', 'channel': 'Telusko'},
                    {'title': 'Lists, Dictionaries, Sets, Tuples', 'url': 'https://www.youtube.com/watch?v=19EfbO5D_8s', 'channel': 'Code With Harry'},
                ]
            },
            'OOP': {
                'title': 'Object-Oriented Programming',
                'resources': [
                    {'title': 'Python OOP Tutorial', 'url': 'https://www.youtube.com/watch?v=xLd5ZtxIXjM', 'channel': 'Telusko'},
                    {'title': 'Classes and Objects in Python', 'url': 'https://www.youtube.com/watch?v=rg9JpLc5hzs', 'channel': 'Code With Harry'},
                ]
            },
            'Functions': {
                'title': 'Functions & Decorators',
                'resources': [
                    {'title': 'Python Functions', 'url': 'https://www.youtube.com/watch?v=p2tcS6nHVJU', 'channel': 'Code With Harry'},
                    {'title': 'Decorators & Closures', 'url': 'https://www.youtube.com/watch?v=o_D1gFOxmVg', 'channel': 'Telusko'},
                ]
            },
            'File_IO': {
                'title': 'File I/O & Exception Handling',
                'resources': [
                    {'title': 'File Handling in Python', 'url': 'https://www.youtube.com/watch?v=Uh2ebFW8OYM', 'channel': 'Code With Harry'},
                    {'title': 'Exception Handling', 'url': 'https://www.youtube.com/watch?v=LlCCGcG8D38', 'channel': 'Telusko'},
                ]
            },
            'General': {
                'title': 'Python Fundamentals',
                'resources': [
                    {'title': 'Complete Python Tutorial', 'url': 'https://www.youtube.com/playlist?list=PL9ooVrP1hQOHY-BeYrKHDrHKphsfalWDF', 'channel': 'Telusko'},
                    {'title': 'Python for Beginners', 'url': 'https://www.youtube.com/watch?v=eXBD2bB3-w0', 'channel': 'Code With Harry'},
                ]
            }
        },
        'cpp': {
            'Basics': {
                'title': 'C++ Fundamentals',
                'resources': [
                    {'title': 'C++ for Beginners', 'url': 'https://www.youtube.com/watch?v=vLnPgu7deV8', 'channel': 'Telusko'},
                    {'title': 'C++ Crash Course', 'url': 'https://www.youtube.com/watch?v=_a-D8m72G-M', 'channel': 'Caleb Curry'},
                ]
            },
            'OOP': {
                'title': 'Object-Oriented Programming',
                'resources': [
                    {'title': 'C++ OOP Tutorials', 'url': 'https://www.youtube.com/playlist?list=PL9nxfqo_r8jsPkxCj5n0-zZFjPWmJFQML', 'channel': 'Telusko'},
                    {'title': 'Classes, Inheritance, Polymorphism', 'url': 'https://www.youtube.com/watch?v=4hfHQqUXpPw', 'channel': 'Caleb Curry'},
                ]
            },
            'STL': {
                'title': 'Standard Template Library',
                'resources': [
                    {'title': 'C++ STL Containers', 'url': 'https://www.youtube.com/watch?v=RRKJsL912ZQ', 'channel': 'Telusko'},
                    {'title': 'Vectors, Maps, Sets in C++', 'url': 'https://www.youtube.com/watch?v=3h_7sRCj_qw', 'channel': 'Caleb Curry'},
                ]
            },
            'Pointers': {
                'title': 'Pointers & Memory Management',
                'resources': [
                    {'title': 'C++ Pointers Tutorial', 'url': 'https://www.youtube.com/watch?v=w-RWJAwT6Ow', 'channel': 'Telusko'},
                    {'title': 'Dynamic Memory Allocation', 'url': 'https://www.youtube.com/watch?v=rJl-X7kp2Hg', 'channel': 'Caleb Curry'},
                ]
            },
            'General': {
                'title': 'C++ Fundamentals',
                'resources': [
                    {'title': 'Complete C++ Playlist', 'url': 'https://www.youtube.com/playlist?list=PL9nxfqo_r8ju4wXwajZmVSDkr8A0gP5Je', 'channel': 'Telusko'},
                    {'title': 'C++ Full Course', 'url': 'https://www.youtube.com/watch?v=_a-D8m72G-M', 'channel': 'Caleb Curry'},
                ]
            }
        }
    }
    
    def analyze_performance(self, attempts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze user performance from attempts
        Returns: weak topics, strong topics, performance metrics
        """
        if not attempts:
            return {
                'weak_topics': [],
                'strong_topics': [],
                'category_stats': {},
                'difficulty_stats': {},
                'overall_accuracy': 0
            }
        
        # Collect all answers
        category_stats = defaultdict(lambda: {'correct': 0, 'total': 0})
        difficulty_stats = defaultdict(lambda: {'correct': 0, 'total': 0})
        all_answers = []
        
        for attempt in attempts:
            # Support two formats: 'answers_detail' (list of dicts) and 'answers' (dict keyed by index)
            answers_detail = attempt.get('answers_detail', None)
            answers_map = attempt.get('answers', None)

            # Normalize to a list of answer dicts
            normalized_answers = []
            if isinstance(answers_detail, list):
                normalized_answers = answers_detail
            elif isinstance(answers_map, dict):
                # answers_map stores entries keyed by question index; some values may be -1 for unanswered
                for k in sorted(answers_map.keys(), key=lambda x: int(x)):
                    v = answers_map[k]
                    if isinstance(v, dict):
                        normalized_answers.append(v)
                    # ignore non-dict entries (e.g., -1 for unanswered)

            for answer in normalized_answers:
                if isinstance(answer, dict):
                    category = answer.get('category', 'General')
                    difficulty = answer.get('difficulty', 'basic')
                    is_correct = answer.get('correct', False)

                    category_stats[category]['total'] += 1
                    difficulty_stats[difficulty]['total'] += 1

                    if is_correct:
                        category_stats[category]['correct'] += 1
                        difficulty_stats[difficulty]['correct'] += 1

                    all_answers.append({
                        'correct': is_correct,
                        'category': category,
                        'difficulty': difficulty
                    })
        
        # Calculate accuracy by category
        category_accuracy = {}
        for category, stats in category_stats.items():
            if stats['total'] > 0:
                accuracy = (stats['correct'] / stats['total']) * 100
                category_accuracy[category] = {
                    'accuracy': accuracy,
                    'correct': stats['correct'],
                    'total': stats['total']
                }
        
        # Calculate accuracy by difficulty
        difficulty_accuracy = {}
        for difficulty, stats in difficulty_stats.items():
            if stats['total'] > 0:
                accuracy = (stats['correct'] / stats['total']) * 100
                difficulty_accuracy[difficulty] = {
                    'accuracy': accuracy,
                    'correct': stats['correct'],
                    'total': stats['total']
                }
        
        # Identify weak and strong topics (threshold: 60% accuracy)
        weak_topics = []
        strong_topics = []
        
        for category, stats in category_accuracy.items():
            # Require at least 1 question to show in topics (was 3, now 1 for better feedback)
            if stats['accuracy'] < 60 and stats['total'] >= 1:
                weak_topics.append({
                    'name': category,
                    'accuracy': round(stats['accuracy'], 1),
                    'correct': stats['correct'],
                    'total': stats['total']
                })
            elif stats['accuracy'] >= 75 and stats['total'] >= 1:
                strong_topics.append({
                    'name': category,
                    'accuracy': round(stats['accuracy'], 1),
                    'correct': stats['correct'],
                    'total': stats['total']
                })
        
        # Sort by accuracy (ascending for weak, descending for strong)
        weak_topics.sort(key=lambda x: x['accuracy'])
        strong_topics.sort(key=lambda x: x['accuracy'], reverse=True)
        
        # Overall accuracy
        overall_correct = sum(1 for a in all_answers if a['correct'])
        overall_accuracy = (overall_correct / len(all_answers) * 100) if all_answers else 0
        
        return {
            'weak_topics': weak_topics,
            'strong_topics': strong_topics,
            'category_stats': category_accuracy,
            'difficulty_stats': difficulty_accuracy,
            'overall_accuracy': round(overall_accuracy, 1)
        }
    
    def get_resources_for_topics(self, test_type: str, weak_topics: List[Dict]) -> Dict[str, Any]:
        """
        Get learning resources for weak topics
        """
        resources = self.LEARNING_RESOURCES.get(test_type, {})
        
        recommendations = []
        for topic in weak_topics:
            topic_name = topic['name']
            
            # Try exact match first
            if topic_name in resources:
                rec = resources[topic_name].copy()
                rec['topic'] = topic_name
                rec['accuracy'] = topic['accuracy']
                recommendations.append(rec)
            # Try finding similar topics
            else:
                for key, resource_data in resources.items():
                    if key.lower() in topic_name.lower() or topic_name.lower() in key.lower():
                        rec = resource_data.copy()
                        rec['topic'] = topic_name
                        rec['accuracy'] = topic['accuracy']
                        recommendations.append(rec)
                        break
        
        # If no specific topics found, add general resources
        if not recommendations and 'General' in resources:
            recommendations.append({
                'topic': 'General',
                'title': resources['General']['title'],
                'resources': resources['General']['resources'],
                'accuracy': 0
            })
        
        return {
            'recommendations': recommendations,
            'total_weak_topics': len(weak_topics)
        }
    
    def get_performance_stats(self, attempts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get comprehensive performance statistics"""
        if not attempts:
            return {
                'total_attempts': 0,
                'average_score': 0,
                'best_score': 0,
                'worst_score': 0,
                'average_time': 0,
                'most_attempted_type': 'N/A'
            }
        
        total_attempts = len(attempts)
        scores = [a.get('percentage', 0) for a in attempts]
        times = [a.get('time_taken', 0) for a in attempts]
        test_types = [a.get('test_type', '') for a in attempts]
        
        average_score = sum(scores) / len(scores) if scores else 0
        best_score = max(scores) if scores else 0
        worst_score = min(scores) if scores else 0
        average_time = sum(times) / len(times) if times else 0
        
        # Find most attempted type
        from collections import Counter
        type_counts = Counter(test_types)
        most_attempted_type = type_counts.most_common(1)[0][0] if type_counts else 'N/A'
        
        return {
            'total_attempts': total_attempts,
            'average_score': round(average_score, 1),
            'best_score': round(best_score, 1),
            'worst_score': round(worst_score, 1),
            'average_time': round(average_time, 0),
            'most_attempted_type': most_attempted_type.upper() if most_attempted_type else 'N/A'
        }

# Create global instance
analytics_engine = AnalyticsEngine()
