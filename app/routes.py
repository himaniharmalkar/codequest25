"""
Main Routes for CodeQuest
Clean routes with new authentication system
"""

from flask import render_template, request, jsonify, current_app, redirect, url_for
import google.generativeai as genai
import json
import os
import logging
from typing import Dict, List, Any
from app.auth import auth_manager, token_required, optional_auth
from app.question_engine import question_engine
from app.analytics import analytics_engine
from app.leaderboard import leaderboard_manager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# File paths
QUESTION_BANK_PATH = 'question_bank.json'

def init_app(app):
    """Initialize routes with the Flask app"""
    
    # Configure Gemini API
    try:
        genai.configure(api_key=app.config['GENAI_API_KEY'])
        logger.info("Gemini API configured successfully")
    except Exception as e:
        logger.error(f"Failed to configure Gemini API: {e}")
    
    # ============ PAGE ROUTES ============
    
    @app.route('/')
    @optional_auth
    def index(user):
        """Home page"""
        return render_template('index.html', user=user)
    
    @app.route('/test-series')
    @optional_auth
    def test_series(user):
        """Show test series selection page with all test series cards"""
        # Redirect to login if not authenticated
        if not user:
            return redirect(url_for('auth.login_page'))
        return render_template('test_series_dashboard.html', user=user)
    
    @app.route('/test/<test_type>')
    def level_selection(test_type):
        """Level selection page for test type"""
        if test_type not in ['java', 'python', 'cpp']:
            return redirect(url_for('test_series'))
        
        # Test information based on type
        test_info = get_test_info(test_type)
        return render_template('level_selection.html', test_info=test_info)
    
    @app.route('/test/<test_type>/<level>')
    def dynamic_test(test_type, level):
        """Dynamic test page for specific test type and level"""
        if test_type not in ['java', 'python', 'cpp']:
            return redirect(url_for('test_series'))
        
        if level not in ['basic', 'intermediate', 'advanced']:
            return redirect(url_for('level_selection', test_type=test_type))
        
        # Test information based on type and level
        test_info = get_test_info(test_type)
        test_info['selected_level'] = level
        return render_template('dynamic_test.html', test_info=test_info)
    
    @app.route('/jd-quiz')
    def jd_quiz_page():
        """JD Quiz page"""
        return render_template('jd-quiz.html')

    @app.route('/dashboard')
    def dashboard():
        """Dashboard shell; data loaded via /auth/profile on client"""
        return render_template('dashboard.html')

    @app.route('/test_result')
    def test_result():
        """Individual test result page"""
        return render_template('test_result.html')
        
    # ============ LEADERBOARD ROUTES ============
    @app.route('/leaderboard')
    @optional_auth
    def leaderboard_view(user):
        """Global leaderboard page"""
        return render_template('leaderboard.html', user=user)

    @app.route('/api/leaderboard')
    def get_leaderboard():
        """Get leaderboard data with comprehensive filtering and sorting"""
        try:
            time_range = request.args.get('timeRange', 'all')  # all, week, today
            category = request.args.get('category', 'all')  # all, java, python, cpp
            sort = request.args.get('sort', 'score')  # score, fastest, avg_score
            limit = int(request.args.get('limit', 50))
            offset = int(request.args.get('offset', 0))
            
            # Use the new leaderboard manager
            leaderboard_entries = leaderboard_manager.generate_leaderboard(
                time_range=time_range,
                category=category,
                sort_by=sort,
                limit=limit + offset  # Get more entries to handle pagination
            )
            
            # Apply pagination
            paginated_entries = leaderboard_entries[offset:offset + limit]
            
            # Convert to the expected format for frontend compatibility
            formatted_entries = []
            for entry in paginated_entries:
                formatted_entry = {
                    'userId': entry['user_id'],
                    'name': entry['name'],
                    'bestScorePercent': entry['best_score_percentage'],
                    'bestTimeSeconds': entry['best_score_time'],
                    'testsCount': entry['total_tests'],
                    'lastAttemptDate': entry['last_attempt_date'],
                    'badges': entry.get('badges', []),
                    'rank': entry['rank'],
                    'avgPercentage': entry['avg_percentage'],
                    'fastestTime': entry['fastest_time'],
                    'fastestPercentage': entry['fastest_percentage']
                }
                formatted_entries.append(formatted_entry)
            
            return jsonify({
                'success': True,
                'leaderboard': formatted_entries,
                'total': len(leaderboard_entries)
            }), 200
            
        except Exception as e:
            logger.error(f"Error getting leaderboard: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/leaderboard/category-leaders')
    def get_category_leaders():
        """Get category leaders for each programming language"""
        try:
            category_leaders = leaderboard_manager.get_category_leaders()
            
            # Format the response
            formatted_leaders = {}
            for category, leader in category_leaders.items():
                if leader:
                    formatted_leaders[category] = {
                        'userId': leader['user_id'],
                        'name': leader['name'],
                        'bestScorePercent': leader['best_score_percentage'],
                        'bestTimeSeconds': leader['best_score_time'],
                        'testsCount': leader['total_tests'],
                        'lastAttemptDate': leader['last_attempt_date'],
                        'badges': leader.get('badges', [])
                    }
                else:
                    formatted_leaders[category] = None
            
            return jsonify({
                'success': True,
                'categoryLeaders': formatted_leaders
            }), 200
            
        except Exception as e:
            logger.error(f"Error getting category leaders: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/leaderboard/fastest-completions')
    def get_fastest_completions():
        """Get fastest completions across all categories"""
        try:
            limit = int(request.args.get('limit', 5))
            fastest_completions = leaderboard_manager.get_fastest_completions(limit)
            
            # Format the response
            formatted_completions = []
            for entry in fastest_completions:
                formatted_entry = {
                    'userId': entry['user_id'],
                    'name': entry['name'],
                    'fastestTime': entry['fastest_time'],
                    'fastestPercentage': entry['fastest_percentage'],
                    'testsCount': entry['total_tests'],
                    'lastAttemptDate': entry['last_attempt_date'],
                    'badges': entry.get('badges', [])
                }
                formatted_completions.append(formatted_entry)
            
            return jsonify({
                'success': True,
                'fastestCompletions': formatted_completions
            }), 200
            
        except Exception as e:
            logger.error(f"Error getting fastest completions: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500
    
    
    @app.route('/ai-suggestions')
    def ai_suggestions_page():
        """AI suggestions and performance analysis page"""
        return render_template('ai_suggestions.html')

    @app.route('/test-analysis')
    def test_analysis():
        """Test analysis with AI review"""
        return render_template('test_analysis.html')
    
    # ============ API ROUTES ============
    
    @app.route('/health')
    def health():
        """Health check endpoint"""
        return jsonify({'status': 'healthy'}), 200
    
    @app.route('/question_bank.json')
    def serve_question_bank():
        """Serve the question bank JSON file"""
        try:
            with open(QUESTION_BANK_PATH, 'r') as f:
                content = f.read()
            return content, 200, {'Content-Type': 'application/json'}
        except Exception as e:
            logger.error(f"Error serving question bank: {e}")
            return jsonify({'error': 'Question bank not available'}), 404

    @app.route('/users.json')
    def serve_users_json():
        """Serve users.json from disk for client-side leaderboard fetching"""
        try:
            users_path = os.path.join(current_app.root_path, '..', 'users.json')
            # Normalize path
            users_path = os.path.normpath(users_path)
            with open(users_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return content, 200, {'Content-Type': 'application/json'}
        except Exception as e:
            logger.error(f"Error serving users.json: {e}")
            return jsonify({'error': 'Users data not available'}), 404

    @app.route('/api/leaderboard-server')
    def get_leaderboard_server():
        """Server-side computed leaderboard (mirror of client logic)
        Query params: timeRange, category, sort, limit, offset
        """
        try:
            time_range = request.args.get('timeRange', 'all')
            category = request.args.get('category', 'all')
            sort = request.args.get('sort', 'score')
            limit = int(request.args.get('limit', 50))
            offset = int(request.args.get('offset', 0))

            users = auth_manager.load_users()
            now = __import__('datetime').datetime.now(__import__('datetime').timezone.utc)

            leaderboard_entries = []
            for user_id, user_data in users.items():
                attempts = user_data.get('attempts', [])
                if not attempts:
                    continue

                filtered_attempts = []
                for attempt in attempts:
                    try:
                        timestamp = __import__('datetime').datetime.fromisoformat(attempt['timestamp'].replace('Z', '+00:00'))
                    except Exception:
                        continue

                    # Time filter
                    if time_range == 'today':
                        if timestamp.date() != now.date():
                            continue
                    elif time_range == 'week':
                        if (now - timestamp).days > 7:
                            continue

                    # Category filter
                    if category != 'all' and attempt.get('test_type', '').lower() != category.lower():
                        continue

                    filtered_attempts.append(attempt)

                if not filtered_attempts:
                    continue

                if sort == 'score':
                    best_attempt = max(filtered_attempts, key=lambda x: (x.get('percentage', 0), -x.get('time_taken', 0)))
                else:
                    qualifying = [a for a in filtered_attempts if a.get('percentage', 0) >= 70]
                    if qualifying:
                        best_attempt = min(qualifying, key=lambda x: (x.get('time_taken', 999999), -x.get('percentage', 0)))
                    else:
                        best_attempt = min(filtered_attempts, key=lambda x: (x.get('time_taken', 999999), -x.get('percentage', 0)))

                entry = {
                    'userId': user_id,
                    'name': user_data.get('fullname', user_data.get('username', 'Anonymous')),
                    'bestScorePercent': best_attempt.get('percentage', 0),
                    'bestTimeSeconds': best_attempt.get('time_taken', 0),
                    'testsCount': len(filtered_attempts),
                    'lastAttemptDate': filtered_attempts[0].get('timestamp'),
                    'badges': user_data.get('badges', []) if isinstance(user_data.get('badges', []), list) else []
                }
                leaderboard_entries.append(entry)

            # Sort
            if sort == 'score':
                leaderboard_entries.sort(key=lambda x: (-x['bestScorePercent'], x['bestTimeSeconds']))
            else:
                leaderboard_entries.sort(key=lambda x: (x['bestTimeSeconds'], -x['bestScorePercent']))

            total = len(leaderboard_entries)
            paginated = leaderboard_entries[offset:offset + limit]
            for i, e in enumerate(paginated, start=offset + 1):
                e['rank'] = i

            return jsonify({'success': True, 'leaderboard': paginated, 'total': total}), 200
        except Exception as e:
            logger.error(f"Error computing server leaderboard: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/test-info/<test_type>')
    def get_test_info_api(test_type):
        """Get test information for a specific test type"""
        if test_type not in ['java', 'python', 'cpp']:
            return jsonify({'error': 'Invalid test type'}), 400
        
        test_info = get_test_info(test_type)
        return jsonify(test_info), 200
    
    @app.route('/api/generate-questions', methods=['POST'])
    @token_required
    def generate_questions(user):
        """Generate dynamic questions based on user responses"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({'error': 'No data provided'}), 400
            
            test_type = data.get('test_type')
            level = data.get('level')
            user_responses = data.get('responses', [])
            question_count = data.get('count', 10)
            
            if not test_type or not level:
                return jsonify({'error': 'Test type and level are required'}), 400
            
            # Generate questions based on user responses using the question engine
            questions = question_engine.generate_adaptive_questions(test_type, level, user_responses, question_count)
            
            return jsonify({
                'success': True,
                'questions': questions,
                'count': len(questions)
            }), 200
            
        except Exception as e:
            logger.error(f"Error generating questions: {e}")
            return jsonify({'error': 'Failed to generate questions'}), 500
    
    @app.route('/api/submit-test', methods=['POST'])
    @token_required
    def submit_test(user):
        """Submit test results and update user progress"""
        try:
            data = request.get_json()
            
            if not data:
                return jsonify({'error': 'No data provided'}), 400
            
            # Validate required fields
            required_fields = ['test_type', 'level', 'score', 'total_questions', 'time_taken']
            for field in required_fields:
                if field not in data:
                    return jsonify({'error': f'Missing required field: {field}'}), 400
            
            # Update user progress and persist attempt
            result = update_user_progress(user['id'], data)
            
            return jsonify({
                'success': True,
                'message': 'Test results saved successfully',
                'result': result
            }), 200
            
        except Exception as e:
            logger.error(f"Error submitting test: {e}")
            return jsonify({'error': 'Failed to submit test results'}), 500
    
    @app.route('/api/analytics', methods=['GET'])
    @token_required
    def get_analytics(user):
        """Get detailed analytics for user's performance"""
        try:
            # Load user data
            users = auth_manager.load_users()
            user_data = users.get(user['id'])
            
            if not user_data:
                return jsonify({'success': False, 'message': 'User not found'}), 404
            
            attempts = user_data.get('attempts', [])
            
            # Analyze performance
            performance = analytics_engine.analyze_performance(attempts)
            
            # Get performance statistics
            stats = analytics_engine.get_performance_stats(attempts)
            
            # Get learning resources for weak topics
            test_type = attempts[0].get('test_type', 'java').lower() if attempts else 'java'
            resources = analytics_engine.get_resources_for_topics(test_type, performance['weak_topics'])
            
            return jsonify({
                'success': True,
                'performance': performance,
                'statistics': stats,
                'resources': resources,
                'attempts_count': len(attempts)
            }), 200
            
        except Exception as e:
            logger.error(f"Error getting analytics: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/analyze-jd', methods=['POST'])
    def analyze_jd():
        """Analyze job description using Gemini AI"""
        try:
            data = request.get_json()
            job_description = data.get('jobDescription', '')
            
            if not job_description:
                return jsonify({'error': 'Job description is required'}), 400
            
            # Use Gemini to analyze the job description
            try:
                try:
                    model = genai.GenerativeModel('gemini-2.5-flash')
                    logger.info("Using gemini-2.5-flash model for JD analysis")
                except Exception as e:
                    logger.warning(f"gemini-2.5-flash not available for JD analysis: {e}")
                    try:
                        model = genai.GenerativeModel('gemini-2.0-flash')
                        logger.info("Using gemini-2.0-flash model for JD analysis")
                    except Exception as e2:
                        logger.warning(f"gemini-2.0-flash not available, falling back: {e2}")
                        model = genai.GenerativeModel('gemini-pro-latest')
                        logger.info("Using gemini-pro-latest model for JD analysis (fallback)")
            except Exception as e:
                logger.warning(f"Fallback models not available for JD analysis, using gemini-pro-latest")
                model = genai.GenerativeModel('gemini-pro-latest')
            
            prompt = f"""Analyze this job description and extract:
1. Required programming languages and technologies
2. Required skills and competencies
3. Experience level (Junior/Mid/Senior)
4. Key responsibilities

Job Description:
{job_description}

Return the analysis in a structured format."""
            
            response = model.generate_content(prompt)
            
            if response and hasattr(response, 'text') and response.text:
                analysis_text = response.text
            else:
                analysis_text = "Unable to analyze job description."
            
            return jsonify({
                'analysis': analysis_text,
                'skills': extract_skills_from_text(analysis_text)
            }), 200
            
        except Exception as e:
            logger.error(f"Error analyzing JD: {e}")
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/generate-quiz', methods=['POST'])
    def generate_quiz():
        """Generate quiz based on job description"""
        try:
            data = request.get_json()
            job_description = data.get('jobDescription', '')
            skills = data.get('skills', [])
            question_count = data.get('questionCount', 15)
            difficulty = data.get('difficulty', 'mixed')
            
            if not job_description and not skills:
                return jsonify({'error': 'Job description or skills are required'}), 400
            
            # Load question bank
            with open(QUESTION_BANK_PATH, 'r') as f:
                question_bank = json.load(f)
            
            # Generate quiz questions based on skills
            quiz_questions = select_questions_by_skills(
                question_bank, 
                skills, 
                question_count, 
                difficulty
            )
            
            return jsonify({
                'questions': quiz_questions,
                'count': len(quiz_questions)
            }), 200
            
        except Exception as e:
            logger.error(f"Error generating quiz: {e}")
            return jsonify({'error': str(e)}), 500
    
    # ============ AI TUTOR ROUTE ============
    @app.route('/api/ai-tutor', methods=['POST'])
    @token_required
    def ai_tutor(user):
        """Get personalized AI tutoring based on test performance"""
        try:
            data = request.get_json()
            test_index = data.get('test_index')
            
            if test_index is None:
                return jsonify({'success': False, 'error': 'test_index required'}), 400
            
            # Get user's test attempt
            attempts = user.get('attempts', [])
            if test_index >= len(attempts):
                return jsonify({'success': False, 'error': 'Test not found'}), 404
            
            test = attempts[test_index]
            
            # Generate AI tutoring response
            tutor_response = generate_ai_tutoring(test, user)
            
            return jsonify({
                'success': True,
                'tutoring': tutor_response
            })
        except Exception as e:
            logger.error(f"AI Tutor error: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500

    
    # ============ AI SUGGESTIONS ROUTE ============
    @app.route('/api/ai-suggestions', methods=['POST'])
    @token_required
    def ai_suggestions(user):
        """Generate comprehensive AI suggestions based on complete test performance"""
        try:
            data = request.get_json()
            logger.info(f"=== AI SUGGESTIONS REQUEST ===")
            logger.info(f"Request data keys: {list(data.keys())}")
            
            # Check if prompt is provided directly (from test_analysis.html)
            if 'prompt' in data:
                # Direct prompt mode - used by test_analysis page
                prompt = data.get('prompt', '')
                logger.info(f"Direct prompt mode detected. Prompt length: {len(prompt)}")
                
                if not prompt:
                    logger.error("No prompt provided")
                    return jsonify({'success': False, 'error': 'No prompt provided'}), 400
                
                logger.info(f"Generating AI review with direct prompt for user: {user.get('id')}")
                logger.info(f"First 200 chars of prompt: {prompt[:200]}")
                
                try:
                    logger.info("Calling Gemini API...")
                    
                    # Try with the newer model first
                    try:
                        model = genai.GenerativeModel('gemini-2.5-flash')
                        logger.info(f"Using gemini-2.5-flash model")
                    except Exception as model_e:
                        logger.warning(f"gemini-2.5-flash not available, trying gemini-2.0-flash: {model_e}")
                        try:
                            model = genai.GenerativeModel('gemini-2.0-flash')
                            logger.info(f"Using gemini-2.0-flash model")
                        except Exception as model_e2:
                            logger.warning(f"gemini-2.0-flash not available, falling back to gemini-pro-latest: {model_e2}")
                            model = genai.GenerativeModel('gemini-pro-latest')
                            logger.info(f"Using gemini-pro-latest model (fallback)")
                    
                    logger.info(f"Model created: {model}")
                    
                    response = model.generate_content(prompt)
                    logger.info(f"Gemini response received: {type(response)}")
                    
                    # Handle response safely
                    if response and hasattr(response, 'text') and response.text:
                        ai_response = response.text
                    else:
                        logger.warning("Response received but no text content available")
                        ai_response = "Unable to generate response. Please try again."
                    
                    logger.info(f"AI response text length: {len(ai_response) if ai_response else 0}")
                    logger.info(f"First 200 chars of response: {ai_response[:200] if ai_response else 'EMPTY'}")
                    
                    return jsonify({
                        'success': True,
                        'response': ai_response
                    })
                except Exception as e:
                    logger.error(f"Gemini API Error: {type(e).__name__}: {e}")
                    import traceback
                    logger.error(f"Traceback: {traceback.format_exc()}")
                    return jsonify({'success': False, 'error': f'Gemini API Error: {str(e)}'}), 500
            
            # Legacy mode - test_index based
            logger.info("Using legacy test_index mode")
            test_index = data.get('test_index', 0)
            
            # Get user's test attempt
            attempts = user.get('attempts', [])
            if test_index >= len(attempts):
                logger.error(f"Test not found. test_index={test_index}, attempts count={len(attempts)}")
                return jsonify({'success': False, 'error': 'Test not found'}), 404
            
            test = attempts[test_index]
            
            # Analyze test performance
            percentage = test.get('percentage', 0)
            score = test.get('score', 0)
            total_questions = test.get('total_questions', 50)
            level = test.get('level', 'basic')
            test_type = test.get('test_type', 'java')
            answers = test.get('answers', {})
            
            # Count wrong answers and analyze weak areas
            wrong_count = 0
            weak_categories = {}
            
            for idx, answer_data in answers.items():
                if not answer_data.get('correct', False):
                    wrong_count += 1
                    category = answer_data.get('category', 'General')
                    weak_categories[category] = weak_categories.get(category, 0) + 1
            
            # Build comprehensive performance analysis
            performance_text = f"""
Performance Analysis for {test_type.upper()} {level.upper()} Test:
- Score: {score}/{total_questions} ({percentage:.1f}%)
- Correct Answers: {score}
- Incorrect Answers: {wrong_count}
- Test Level: {level}

Weak Areas Identified:
"""
            
            if weak_categories:
                sorted_weak = sorted(weak_categories.items(), key=lambda x: x[1], reverse=True)
                for category, count in sorted_weak[:3]:
                    performance_text += f"- {category}: {count} mistakes\n"
            else:
                performance_text += "- None detected!\n"
            
            # Add context about what to improve
            if percentage >= 70:
                status = "PASSED"
                performance_text += f"\n✅ EXCELLENT! You passed with {percentage:.1f}%! You're ready for the next level."
            else:
                status = "FAILED"
                performance_text += f"\n❌ Keep practicing! You need 70% to pass. Focus on your weak areas and try again."
            
            # Generate AI suggestions using Gemini
            suggestions_response = generate_ai_suggestions(performance_text, test_type, level)
            
            return jsonify({
                'success': True,
                'status': status,
                'percentage': percentage,
                'score': score,
                'total_questions': total_questions,
                'level': level,
                'test_type': test_type,
                'weak_areas': weak_categories,
                'suggestions': suggestions_response
            })
        except Exception as e:
            logger.error(f"AI Suggestions error: {e}")
            return jsonify({'success': False, 'error': str(e)}), 500

# ============ HELPER FUNCTIONS ============

def get_test_info(test_type):
    """Get test information for a specific test type"""
    test_configs = {
        'java': {
            'title': 'Java Programming Test',
            'language': 'Java',
            'description': 'Test your Java programming skills with our comprehensive assessment covering core concepts and advanced topics.',
            'duration': 30,
            'total_questions': 50,
            'question_types': 'Multiple Choice Questions',
            'levels': {
                'basic': {
                    'description': 'Start with fundamental Java concepts. Perfect for beginners!',
                    'topics': ['Variables and Data Types', 'Control Flow', 'Basic Methods', 'Arrays and Strings']
                },
                'intermediate': {
                    'description': 'Challenge yourself with more complex Java concepts.',
                    'topics': ['OOP Principles', 'Inheritance & Polymorphism', 'Exception Handling', 'Collections Framework']
                },
                'advanced': {
                    'description': 'Master Java with advanced concepts and techniques.',
                    'topics': ['Multithreading', 'Functional Programming', 'Streams API', 'Design Patterns']
                }
            }
        },
        'python': {
            'title': 'Python Programming Test',
            'language': 'Python',
            'description': 'Evaluate your Python programming expertise with our comprehensive assessment designed to test your skills.',
            'duration': 30,
            'total_questions': 50,
            'question_types': 'Multiple Choice Questions',
            'levels': {
                'basic': {
                    'description': 'Start with fundamental Python concepts. Perfect for beginners!',
                    'topics': ['Variables and Data Types', 'Control Flow', 'Basic Functions', 'Lists and Strings']
                },
                'intermediate': {
                    'description': 'Challenge yourself with more complex Python concepts.',
                    'topics': ['Object-Oriented Programming', 'File Handling', 'Exception Handling', 'Modules and Packages']
                },
                'advanced': {
                    'description': 'Master Python with advanced concepts and techniques.',
                    'topics': ['Decorators and Generators', 'Context Managers', 'Metaclasses', 'Advanced Data Structures']
                }
            }
        },
        'cpp': {
            'title': 'C++ Programming Test',
            'language': 'C++',
            'description': 'Test your C++ programming skills with our comprehensive assessment covering core concepts and advanced topics.',
            'duration': 30,
            'total_questions': 50,
            'question_types': 'Multiple Choice Questions',
            'levels': {
                'basic': {
                    'description': 'Start with fundamental C++ concepts. Perfect for beginners!',
                    'topics': ['Variables and Data Types', 'Control Flow', 'Basic Functions', 'Arrays and Strings']
                },
                'intermediate': {
                    'description': 'Challenge yourself with more complex C++ concepts.',
                    'topics': ['Object-Oriented Programming', 'Pointers and References', 'Exception Handling', 'Templates']
                },
                'advanced': {
                    'description': 'Master C++ with advanced concepts and techniques.',
                    'topics': ['Smart Pointers', 'Move Semantics', 'Lambda Expressions', 'STL Algorithms']
                }
            }
        }
    }
    
    return test_configs.get(test_type, test_configs['java'])


def update_user_progress(user_id, test_data):
    """Update user progress after test completion and save attempt to users.json"""
    import logging
    logging.info(f'DEBUG: test_data received: {list(test_data.keys())}')
    logging.info(f'DEBUG: question_meta in test_data: {"question_meta" in test_data}')
    if 'question_meta' in test_data:
        logging.info(f'DEBUG: question_meta value: {test_data["question_meta"]}')
    
    users = auth_manager.load_users()
    user_data = users.get(user_id)
    if not user_data:
        # If somehow user is missing, just compute and return
        return {
            'score': test_data['score'],
            'total_questions': test_data['total_questions'],
            'percentage': round((test_data['score'] / test_data['total_questions']) * 100, 2),
            'time_taken': test_data['time_taken']
        }

    # Build attempt record
    attempt = {
        'test_type': test_data['test_type'],
        'level': test_data['level'],
        'score': test_data['score'],
        'total_questions': test_data['total_questions'],
        'percentage': round((test_data['score'] / test_data['total_questions']) * 100, 2),
        'time_taken': test_data['time_taken'],
        'timestamp': __import__('datetime').datetime.utcnow().isoformat() + 'Z',
        'answers': test_data.get('answers', {}),
        'question_meta': test_data.get('question_meta', {})
    }

    # Append to attempts list
    attempts = user_data.get('attempts', [])
    attempts.insert(0, attempt)
    # keep last 50 attempts
    user_data['attempts'] = attempts[:50]

    # Update aggregate stats
    user_data['total_tests'] = int(user_data.get('total_tests', 0)) + 1
    user_data['total_score'] = int(user_data.get('total_score', 0)) + int(test_data['score'])

    # Update level progress: mark level completed if >=70%
    progress = user_data.get('test_progress', {})
    lang = test_data['test_type']
    level = test_data['level']
    try:
        if attempt['percentage'] >= 70:
            if lang not in progress:
                progress[lang] = {'basic': False, 'intermediate': False, 'advanced': False}
            progress[lang][level] = True
        user_data['test_progress'] = progress
    except Exception:
        pass

    # Save back to disk
    users[user_id] = user_data
    auth_manager.save_users(users)


    return {
        'score': attempt['score'],
        'total_questions': attempt['total_questions'],
        'percentage': attempt['percentage'],
        'time_taken': attempt['time_taken']
    }

def extract_skills_from_text(text):
    """Extract skills from AI analysis text"""
    # Common programming languages and technologies
    common_skills = [
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 
        'php', 'swift', 'kotlin', 'go', 'rust', 'scala', 'dart',
        'react', 'angular', 'vue', 'node.js', 'django', 'flask', 'spring',
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'mongodb', 'postgresql',
        'mysql', 'redis', 'graphql', 'rest api', 'microservices'
    ]
    
    text_lower = text.lower()
    found_skills = []
    
    for skill in common_skills:
        if skill in text_lower:
            found_skills.append(skill)
    
    return found_skills

def select_questions_by_skills(question_bank, skills, count, difficulty):
    """Select questions from question bank based on skills"""
    selected_questions = []
    
    # Normalize skills
    normalized_skills = [s.lower().strip() for s in skills]
    
    # Try to get questions from "Programming Languages" category
    if "Programming Languages" in question_bank:
        prog_langs = question_bank["Programming Languages"]
        
        for skill in normalized_skills:
            if skill in prog_langs:
                skill_questions = prog_langs[skill]
                
                # Select based on difficulty
                if difficulty == 'mixed':
                    for diff in ['easy', 'medium', 'hard']:
                        if diff in skill_questions:
                            selected_questions.extend(skill_questions[diff][:2])
                elif difficulty in skill_questions:
                    selected_questions.extend(skill_questions[difficulty])
    
    # If we don't have enough questions, get random ones
    if len(selected_questions) < count:
        # Flatten all questions
        all_questions = []
        if "Programming Languages" in question_bank:
            for lang, difficulties in question_bank["Programming Languages"].items():
                for diff, questions in difficulties.items():
                    all_questions.extend(questions)
        
        # Add random questions
        import random
        remaining = count - len(selected_questions)
        if all_questions:
            selected_questions.extend(random.sample(all_questions, min(remaining, len(all_questions))))
    
    # Limit to requested count
    return selected_questions[:count]

def generate_ai_tutoring(test, user):
    """Generate personalized AI tutoring based on test data"""
    try:
        # Analyze test performance
        answers = test.get('answers', {})
        answers_array = []
        
        for key in answers:
            idx = int(key)
            if answers[key] and isinstance(answers[key], dict):
                answers_array.insert(idx, answers[key])
        
        answers_array = [a for a in answers_array if a]
        
        if not answers_array:
            return {"error": "No test data available"}
        
        correct_count = sum(1 for a in answers_array if a.get('correct'))
        wrong_count = len(answers_array) - correct_count
        accuracy = (correct_count / len(answers_array) * 100) if answers_array else 0
        
        # Group by category
        category_stats = {}
        for ans in answers_array:
            cat = ans.get('category', 'General')
            if cat not in category_stats:
                category_stats[cat] = {'correct': 0, 'total': 0, 'wrong_questions': []}
            category_stats[cat]['total'] += 1
            if ans.get('correct'):
                category_stats[cat]['correct'] += 1
            else:
                category_stats[cat]['wrong_questions'].append({
                    'selected': ans.get('selected'),
                    'correct': ans.get('correct_index'),
                    'difficulty': ans.get('difficulty', 'Basic')
                })
        
        # Identify weak areas
        weak_areas = {cat: stats for cat, stats in category_stats.items() 
                     if stats['total'] > 0 and (stats['correct'] / stats['total'] < 0.6)}
        
        # Build prompt for Gemini
        prompt = build_tutor_prompt(
            test.get('test_type', 'java').upper(),
            test.get('level', 'basic'),
            accuracy,
            correct_count,
            wrong_count,
            len(answers_array),
            category_stats,
            weak_areas
        )
        
        # Get AI response
        try:
            try:
                model = genai.GenerativeModel('gemini-2.5-flash')
                logger.info("Using gemini-2.5-flash model for tutoring")
            except Exception as e:
                logger.warning(f"gemini-2.5-flash not available for tutoring: {e}")
                try:
                    model = genai.GenerativeModel('gemini-2.0-flash')
                    logger.info("Using gemini-2.0-flash model for tutoring")
                except Exception as e2:
                    logger.warning(f"gemini-2.0-flash not available, falling back: {e2}")
                    model = genai.GenerativeModel('gemini-pro-latest')
                    logger.info("Using gemini-pro-latest model for tutoring (fallback)")
        except Exception as e:
            logger.warning(f"All primary models failed, using gemini-pro-latest")
            model = genai.GenerativeModel('gemini-pro-latest')
        
        response = model.generate_content(prompt)
        
        # Handle response safely
        if response and hasattr(response, 'text') and response.text:
            tutoring_text = response.text
        else:
            tutoring_text = "Unable to generate tutoring content"
        
        return {
            'accuracy': round(accuracy, 2),
            'correct': correct_count,
            'total': len(answers_array),
            'category_performance': category_stats,
            'weak_areas': list(weak_areas.keys()),
            'tutoring_content': tutoring_text
        }
    
    except Exception as e:
        logger.error(f"Error generating AI tutoring: {e}")
        return {"error": f"Error generating tutoring: {str(e)}"}


def generate_ai_suggestions(performance_text, test_type, level):
    """Generate comprehensive AI suggestions for test performance improvement"""
    try:
        logger.info(f"=== GENERATE AI SUGGESTIONS ===")
        logger.info(f"Test Type: {test_type}, Level: {level}")
        logger.info(f"Performance text length: {len(performance_text)}")
        
        # Build prompt for comprehensive suggestions
        prompt = f"""You are an expert AI tutor specializing in {test_type.upper()} programming. A student just completed a test and needs constructive feedback.

PERFORMANCE DATA:
{performance_text}

Please provide personalized, actionable suggestions in this format:

**Key Strengths:**
- [What the student is doing well]
- [Strong understanding areas]

**Areas to Focus On:**
- [Specific weak areas to improve]
- [Why these are important]
- [How to improve]

**Study Plan (Next 3 Days):**
1. [Day 1 - Topic and approach]
2. [Day 2 - Topic and approach]  
3. [Day 3 - Topic and approach]

**Quick Wins:**
- [Easy improvements to make immediately]
- [Simple concepts to solidify]

**Next Steps:**
- If you passed: You can move to the {get_next_level(level)} level. Study the advanced topics listed above first.
- If you didn't pass: Focus on the areas above and retake when ready.

Be encouraging, specific to their performance, and provide concrete learning recommendations."""

        # Get AI response from Gemini
        logger.info(f"Calling Gemini API with prompt...")
        try:
            # Try with the newer models first
            try:
                model = genai.GenerativeModel('gemini-2.5-flash')
                logger.info(f"Using gemini-2.5-flash model")
            except Exception as e:
                logger.warning(f"gemini-2.5-flash not available, trying gemini-2.0-flash: {e}")
                try:
                    model = genai.GenerativeModel('gemini-2.0-flash')
                    logger.info(f"Using gemini-2.0-flash model")
                except Exception as e2:
                    logger.warning(f"gemini-2.0-flash not available, falling back to gemini-pro-latest: {e2}")
                    model = genai.GenerativeModel('gemini-pro-latest')
                    logger.info(f"Using gemini-pro-latest model (fallback)")
        
            logger.info(f"Model created: {model}")
            response = model.generate_content(prompt)
            logger.info(f"Gemini response received: {type(response)}")
            
            # Handle response safely
            if response and hasattr(response, 'text') and response.text:
                result = response.text
                logger.info(f"AI suggestions generated. Length: {len(result)}")
            else:
                logger.warning("Response received but no text content available")
                result = "Unable to generate suggestions. Please try again."
            
            return result
        except Exception as nested_e:
            logger.error(f"Error in model fallback: {nested_e}")
            raise
    
    except Exception as e:
        logger.error(f"Error generating AI suggestions: {type(e).__name__}: {e}")
        import traceback
        logger.error(f"Traceback: {traceback.format_exc()}")
        return f"Error generating suggestions: {str(e)}"


def get_next_level(current_level):
    """Get the next difficulty level"""
    levels = {'basic': 'Intermediate', 'intermediate': 'Advanced', 'advanced': 'Expert'}
    return levels.get(current_level, 'Intermediate')


def build_tutor_prompt(test_type, level, accuracy, correct, total, num_questions, category_stats, weak_areas):
    """Build a comprehensive prompt for AI tutoring"""
    
    weak_list = ", ".join(weak_areas.keys()) if weak_areas else "No weak areas"
    strong_list = ", ".join([cat for cat, stats in category_stats.items() 
                            if stats['total'] > 0 and (stats['correct'] / stats['total'] >= 0.75)])
    
    category_breakdown = "\n".join([
        f"  • {cat}: {stats['correct']}/{stats['total']} correct ({stats['correct']/stats['total']*100:.0f}%)"
        for cat, stats in category_stats.items()
    ])
    
    performance_level = "Excellent" if accuracy >= 80 else "Good" if accuracy >= 60 else "Needs Improvement"
    
    prompt = f"""
You are an expert AI tutor specializing in {test_type} programming. A student has just completed a {level.upper()} level {test_type} test.

STUDENT PERFORMANCE SUMMARY:
- Overall Accuracy: {accuracy:.1f}%
- Correct Answers: {correct}/{total}
- Test Type: {test_type.upper()}
- Difficulty Level: {level.upper()}
- Performance Level: {performance_level}

CATEGORY-WISE BREAKDOWN:
{category_breakdown}

WEAK AREAS: {weak_list}
STRONG AREAS: {strong_list}

YOUR TASK:
Provide comprehensive, encouraging tutoring guidance as if you're an experienced coding mentor. Structure your response as follows:

1. **Performance Summary** (2-3 sentences)
   - Acknowledge their effort
   - Highlight their accuracy and performance level
   - Be encouraging but honest

2. **Strength Highlights** (2-3 bullet points)
   - What they did well
   - Why these topics are important
   - Confidence-building remarks

3. **Areas to Improve** (3-5 bullet points)
   - Identify weak categories
   - Explain why these are crucial
   - Give practical tips for improvement

4. **Learning Roadmap** (Structured action plan)
   - Step 1: Foundation Review
     - What concepts to revisit
     - Why they matter
   - Step 2: Practice Problems
     - Type of problems to focus on
     - Expected difficulty progression
   - Step 3: Advanced Topics
     - Next topics to learn after current weaknesses are addressed
     - How they build on current knowledge

5. **Quick Tips & Tricks** (3-5 practical coding tips)
   - Specific to their weak areas
   - Easy to remember
   - Immediately applicable

6. **Motivation & Closing** (2-3 sentences)
   - Personalized encouragement
   - Next steps
   - Belief in their ability to improve

IMPORTANT GUIDELINES:
- Be encouraging but not patronizing
- Use specific examples from the test results
- Give actionable advice, not generic tips
- Explain the "why" behind concepts
- Suggest practical exercises
- Maintain a mentoring tone
- Be detailed but concise
- Focus on long-term learning, not just test scores
- Customize for their specific weak areas

Remember: You're a supportive mentor helping them grow as a programmer, not just grading their test.
"""
    
    return prompt