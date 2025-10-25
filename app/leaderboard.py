"""
Leaderboard Management System
Handles reading from users.json and updating leaderboard.json with comprehensive filtering and sorting
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import logging

logger = logging.getLogger(__name__)

class LeaderboardManager:
    def __init__(self, users_file='users.json'):
        self.users_file = users_file
        
    def load_users_data(self) -> Dict[str, Any]:
        """Load users data from users.json"""
        try:
            if os.path.exists(self.users_file):
                with open(self.users_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            return {}
        except Exception as e:
            logger.error(f"Error loading users data: {e}")
            return {}
    
    
    def process_user_attempts(self, user_id: str, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process a user's attempts and return aggregated data"""
        attempts = user_data.get('attempts', [])
        if not attempts:
            return None
        
        # Calculate user statistics
        total_tests = len(attempts)
        total_score = sum(attempt.get('score', 0) for attempt in attempts)
        total_questions = sum(attempt.get('total_questions', 0) for attempt in attempts)
        avg_percentage = (total_score / total_questions * 100) if total_questions > 0 else 0
        
        # Find best performance by score
        best_score_attempt = max(attempts, key=lambda x: (x.get('percentage', 0), -x.get('time_taken', 999999)))
        
        # Find fastest completion with >= 70% accuracy
        qualifying_attempts = [a for a in attempts if a.get('percentage', 0) >= 70]
        if qualifying_attempts:
            fastest_attempt = min(qualifying_attempts, key=lambda x: x.get('time_taken', 999999))
        else:
            fastest_attempt = min(attempts, key=lambda x: x.get('time_taken', 999999))
        
        # Calculate category-specific stats
        category_stats = {}
        for attempt in attempts:
            test_type = attempt.get('test_type', 'unknown').lower()
            if test_type not in category_stats:
                category_stats[test_type] = {
                    'attempts': 0,
                    'total_score': 0,
                    'total_questions': 0,
                    'best_percentage': 0,
                    'best_time': 999999,
                    'last_attempt': None
                }
            
            cat_stats = category_stats[test_type]
            cat_stats['attempts'] += 1
            cat_stats['total_score'] += attempt.get('score', 0)
            cat_stats['total_questions'] += attempt.get('total_questions', 0)
            cat_stats['best_percentage'] = max(cat_stats['best_percentage'], attempt.get('percentage', 0))
            cat_stats['best_time'] = min(cat_stats['best_time'], attempt.get('time_taken', 999999))
            
            # Update last attempt
            attempt_time = attempt.get('timestamp', '')
            if not cat_stats['last_attempt'] or attempt_time > cat_stats['last_attempt']:
                cat_stats['last_attempt'] = attempt_time
        
        # Calculate average percentages for each category
        for cat in category_stats:
            if category_stats[cat]['total_questions'] > 0:
                category_stats[cat]['avg_percentage'] = (
                    category_stats[cat]['total_score'] / category_stats[cat]['total_questions'] * 100
                )
            else:
                category_stats[cat]['avg_percentage'] = 0
        
        return {
            'user_id': user_id,
            'name': user_data.get('fullname', user_data.get('username', 'Anonymous')),
            'username': user_data.get('username', ''),
            'email': user_data.get('email', ''),
            'total_tests': total_tests,
            'total_score': total_score,
            'total_questions': total_questions,
            'avg_percentage': round(avg_percentage, 2),
            'best_score_percentage': best_score_attempt.get('percentage', 0),
            'best_score_time': best_score_attempt.get('time_taken', 0),
            'fastest_time': fastest_attempt.get('time_taken', 0),
            'fastest_percentage': fastest_attempt.get('percentage', 0),
            'last_attempt_date': attempts[0].get('timestamp', '') if attempts else '',
            'category_stats': category_stats,
            'badges': user_data.get('badges', []),
            'test_progress': user_data.get('test_progress', {})
        }
    
    def filter_by_time_range(self, user_data: Dict[str, Any], time_range: str) -> bool:
        """Check if user has attempts in the specified time range"""
        if time_range == 'all':
            return True
        
        attempts = user_data.get('attempts', [])
        if not attempts:
            return False
        
        now = datetime.now()
        
        for attempt in attempts:
            try:
                attempt_time = datetime.fromisoformat(attempt.get('timestamp', '').replace('Z', '+00:00'))
                attempt_time = attempt_time.replace(tzinfo=None)  # Remove timezone for comparison
                
                if time_range == 'today':
                    if attempt_time.date() == now.date():
                        return True
                elif time_range == 'week':
                    if (now - attempt_time).days <= 7:
                        return True
            except Exception:
                continue
        
        return False
    
    def filter_by_category(self, user_data: Dict[str, Any], category: str) -> bool:
        """Check if user has attempts in the specified category"""
        if category == 'all':
            return True
        
        attempts = user_data.get('attempts', [])
        if not attempts:
            return False
        
        for attempt in attempts:
            if attempt.get('test_type', '').lower() == category.lower():
                return True
        
        return False
    
    def generate_leaderboard(self, time_range: str = 'all', category: str = 'all', 
                           sort_by: str = 'score', limit: int = 50) -> List[Dict[str, Any]]:
        """Generate leaderboard with specified filters and sorting"""
        users_data = self.load_users_data()
        leaderboard_entries = []
        
        for user_id, user_data in users_data.items():
            # Apply filters
            if not self.filter_by_time_range(user_data, time_range):
                continue
            
            if not self.filter_by_category(user_data, category):
                continue
            
            # Process user data
            user_stats = self.process_user_attempts(user_id, user_data)
            if not user_stats:
                continue
            
            # Apply category-specific filtering for detailed stats
            if category != 'all':
                cat_stats = user_stats['category_stats'].get(category, {})
                if not cat_stats or cat_stats.get('attempts', 0) == 0:
                    continue
                
                # Update user stats with category-specific data
                user_stats['best_score_percentage'] = cat_stats.get('best_percentage', 0)
                user_stats['best_score_time'] = cat_stats.get('best_time', 999999)
                user_stats['total_tests'] = cat_stats.get('attempts', 0)
                user_stats['last_attempt_date'] = cat_stats.get('last_attempt', '')
            
            leaderboard_entries.append(user_stats)
        
        # Sort entries
        if sort_by == 'score':
            leaderboard_entries.sort(key=lambda x: (-x['best_score_percentage'], x['best_score_time']))
        elif sort_by == 'fastest':
            leaderboard_entries.sort(key=lambda x: (x['fastest_time'], -x['fastest_percentage']))
        elif sort_by == 'avg_score':
            leaderboard_entries.sort(key=lambda x: (-x['avg_percentage'], x['fastest_time']))
        
        # Add ranks
        for i, entry in enumerate(leaderboard_entries):
            entry['rank'] = i + 1
        
        return leaderboard_entries[:limit]
    
    
    def get_category_leaders(self) -> Dict[str, Dict[str, Any]]:
        """Get category leaders for each programming language"""
        category_leaders = {}
        
        for category in ['java', 'python', 'cpp']:
            leaderboard = self.generate_leaderboard('all', category, 'score', 1)
            if leaderboard:
                category_leaders[category] = leaderboard[0]
            else:
                category_leaders[category] = None
        
        return category_leaders
    
    def get_fastest_completions(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Get fastest completions across all categories"""
        return self.generate_leaderboard('all', 'all', 'fastest', limit)
    
    def get_user_rank(self, user_id: str, time_range: str = 'all', 
                      category: str = 'all', sort_by: str = 'score') -> Optional[int]:
        """Get user's rank in the leaderboard"""
        leaderboard = self.generate_leaderboard(time_range, category, sort_by, 1000)
        
        for entry in leaderboard:
            if entry['user_id'] == user_id:
                return entry['rank']
        
        return None

# Global instance
leaderboard_manager = LeaderboardManager()