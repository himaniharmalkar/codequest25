// JD Quiz JavaScript - Enhanced AI-powered quiz generation with responsive design

class JDQuizGenerator {
    constructor() {
        this.quizData = null;
        this.currentQuestion = 0;
        this.userAnswers = {};
        this.timerInterval = null;
        this.timeRemaining = 900; // 15 minutes
        this.extractedSkills = {};
        this.startTime = null;
        this.backendUrl = 'http://127.0.0.1:5000';
        
        this.companyTemplates = {
            google: `Software Developer - Google\n\nRequirements:\n- Bachelor's degree in Computer Science or related field\n- Proficiency in one or more of: java, dart, r, php, ruby, kotlin, swift\n- Strong understanding of algorithms and data structures\n- Experience with object-oriented programming\n- Familiarity with software development best practices\n- Experience with version control (Git)\n- Strong problem-solving and analytical skills\n\nResponsibilities:\n- Design and implement software solutions using supported languages\n- Collaborate with cross-functional teams\n- Write clean, maintainable code\n- Participate in code reviews and technical discussions\n- Optimize application performance and reliability`,

            microsoft: `Software Developer - Microsoft\n\nRequirements:\n- Bachelor's in Computer Science, Engineering, or related field\n- Proficiency in one or more of: java, dart, r, php, ruby, kotlin, swift\n- Understanding of software design patterns and principles\n- Familiarity with DevOps practices and CI/CD pipelines\n- Strong debugging and troubleshooting skills\n- Experience with unit testing and test-driven development\n- Excellent communication and teamwork abilities\n\nResponsibilities:\n- Develop and maintain Microsoft products using supported languages\n- Collaborate with product managers and designers\n- Implement new features and bug fixes\n- Participate in agile development processes`,

            amazon: `Software Development Engineer - Amazon\n\nRequirements:\n- Computer Science degree or equivalent practical experience\n- Proficiency in one or more of: java, dart, r, php, ruby, kotlin, swift\n- Knowledge of data structures, algorithms, and system design\n- Experience building scalable software solutions\n- Familiar with Agile development methodologies and Scrum\n- Strong analytical and problem-solving skills\n- Experience with monitoring and logging tools\n- Knowledge of security best practices\n\nResponsibilities:\n- Build highly scalable systems using supported languages\n- Design and implement customer-facing features\n- Work with leadership principles\n- Mentor junior developers`,

            meta: `Software Engineer - Meta (Facebook)\n\nRequirements:\n- Bachelor's degree in Computer Science or equivalent experience\n- Proficiency in one or more of: java, dart, r, php, ruby, kotlin, swift\n- Experience with large-scale distributed systems and databases\n- Understanding of software engineering and data structures\n- Experience with performance optimization and caching strategies\n- Understanding of privacy, security, and data protection\n- Passion for connecting people and building communities\n\nResponsibilities:\n- Build products used by millions of people using supported languages\n- Work on cutting-edge technologies\n- Collaborate with world-class engineers\n- Impact global connectivity`,

            netflix: `Software Engineer - Netflix\n\nRequirements:\n- Strong programming skills in one or more of: java, dart, r, php, ruby, kotlin, swift\n- Experience with scalable software systems\n- Knowledge of algorithms and data structures\n- Familiarity with software development best practices\n- Experience with version control (Git)\n- Strong problem-solving and analytical skills\n\nResponsibilities:\n- Build and maintain streaming or data-driven applications using supported languages\n- Develop scalable and reliable software solutions\n- Collaborate with cross-functional teams\n- Write clean, maintainable code\n- Participate in code reviews and technical discussions`,

            tesla: `Software Engineer - Tesla\n\nRequirements:\n- Degree in Computer Science, Software Engineering, or related field\n- Proficiency in one or more of: java, dart, r, php, ruby, kotlin, swift\n- Experience with scalable and reliable software systems\n- Strong understanding of algorithms and data structures\n- Familiarity with software development best practices\n- Experience with version control (Git)\n- Strong problem-solving and analytical skills\n\nResponsibilities:\n- Develop innovative software solutions using supported languages\n- Work on high-performance and scalable systems\n- Collaborate with engineering teams\n- Write clean, maintainable code\n- Participate in code reviews and technical discussions`,
        };

        this.skillCategories = {
            'Programming Languages': [
                'java', 'python', 'javascript', 'c++', 'c#', 'typescript', 'go', 'rust', 
                'scala', 'php', 'ruby', 'swift', 'kotlin', 'dart', 'r', 'matlab'
            ],
            'Frontend Technologies': [
                'react', 'angular', 'vue.js', 'html5', 'css3', 'bootstrap', 'tailwind',
                'jquery', 'sass', 'less', 'webpack', 'vite', 'redux', 'mobx'
            ],
            'Backend Technologies': [
                'node.js', 'express.js', 'spring boot', 'django', 'flask', 'asp.net',
                'laravel', 'ruby on rails', 'fastapi', 'nestjs', 'koa'
            ],
            'Databases': [
                'mysql', 'postgresql', 'mongodb', 'redis', 'cassandra', 'dynamodb',
                'sql server', 'oracle', 'elasticsearch', 'neo4j', 'bigquery'
            ],
            'Cloud & DevOps': [
                'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'terraform',
                'ansible', 'gitlab ci', 'github actions', 'circleci', 'helm'
            ],
            'Data & ML': [
                'tensorflow', 'pytorch', 'scikit-learn', 'pandas', 'numpy', 'spark',
                'hadoop', 'kafka', 'airflow', 'mlflow', 'dbt', 'snowflake'
            ],
            'Mobile Development': [
                'android', 'ios', 'react native', 'flutter', 'xamarin', 'ionic',
                'cordova', 'kotlin multiplatform'
            ],
            'Tools & Platforms': [
                'git', 'jira', 'confluence', 'slack', 'visual studio code', 'intellij',
                'eclipse', 'postman', 'figma', 'adobe creative suite'
            ]
        };

        this.init();
    }

    init() {
        // Initialize event listeners
        this.bindEvents();
        console.log('🚀 JD Quiz Generator initialized');
    }

    bindEvents() {
        // Bind events when DOM is ready
        document.addEventListener('DOMContentLoaded', () => {
            console.log('📋 DOM loaded, setting up event listeners');
        });
    }

    loadTemplate(company) {
        if (this.companyTemplates[company]) {
            const template = this.companyTemplates[company];
            document.getElementById('jobDescriptionInput').value = template;

            // Extract languages from the template (from the 'Proficiency in one or more of:' line)
            const proficiencyMatch = template.match(/Proficiency in one or more of: ([^\n]+)/i);
            if (proficiencyMatch) {
                // Split by comma, trim, and lowercase
                let langs = proficiencyMatch[1].split(',').map(l => l.trim().toLowerCase());
                // Filter to only those present in question_bank.json (hardcoded list for now)
                const validLangs = ['java', 'dart', 'r', 'php', 'ruby', 'kotlin', 'swift'];
                langs = langs.filter(l => validLangs.includes(l));
                if (langs.length === 0) {
                    this.extractedSkills = { Languages: [] };
                    this.showNotification('❌ No valid languages found in template. Please update the template or question bank.', 'error');
                } else {
                    this.extractedSkills = { Languages: langs };
                }
            } else {
                this.extractedSkills = {};
            }
            
            // Show visual feedback
            this.showNotification(`✅ Loaded ${company.charAt(0).toUpperCase() + company.slice(1)} template`, 'success');
        }
    }

    extractSkillsFromJD(jobDescription) {
        const skills = {};
        const lowerJD = jobDescription.toLowerCase();

        for (const [category, skillList] of Object.entries(this.skillCategories)) {
            skills[category] = [];
            
            for (const skill of skillList) {
                if (lowerJD.includes(skill.toLowerCase())) {
                    skills[category].push(skill);
                }
            }
            
            if (skills[category].length === 0) {
                delete skills[category];
            }
        }

        return skills;
    }

    async analyzeAndGenerateQuiz() {
        const jobDescription = document.getElementById('jobDescriptionInput').value.trim();
        
        if (!jobDescription) {
            this.showNotification('⚠️ Please enter a job description first!', 'error');
            return;
        }

        // Hide hero section and show loading
        this.hideSection('heroSection');
        this.showSection('loadingSection');

        try {
            // Extract skills
            this.extractedSkills = this.extractSkillsFromJD(jobDescription);
            
            // Generate quiz based on skills
            await this.generateQuizQuestions(jobDescription);
            
            // Show analysis and quiz
            this.showAnalysisResults();
            this.showQuiz();
            
        } catch (error) {
            console.error('❌ Error generating quiz:', error);
            this.showNotification('❌ Error generating quiz. Please try again.', 'error');
            this.showSection('heroSection');
        } finally {
            this.hideSection('loadingSection');
        }
    }

    async generateQuizQuestions(jobDescription) {
        const questionCount = parseInt(document.getElementById('questionCount').value);
        const difficulty = document.getElementById('difficultyLevel').value;

        try {
            console.log('🔄 Attempting to connect to backend...');
            // First check if backend is available
            const healthResponse = await fetch(`${this.backendUrl}/health`, {
                method: 'GET',
                headers: { 'Content-Type': 'application/json' }
            });

            if (healthResponse.ok) {
                console.log('✅ Backend is available, generating AI quiz...');
                const response = await fetch(`${this.backendUrl}/api/generate-quiz`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        jobDescription: jobDescription,
                        questionCount: questionCount,
                        difficulty: difficulty,
                        skills: this.extractedSkills
                    })
                });

                if (response.ok) {
                    const data = await response.json();
                    this.quizData = data.questions;
                    this.metadata = {
                        total_questions: data.count,
                        generated_at: new Date().toISOString()
                    };
                    console.log('🤖 AI-generated quiz received:', data.questions.length, 'questions');
                    return;
                }
            }

            throw new Error('Backend not available');
        } catch (error) {
            console.log('⚠️ Backend not available, generating demo quiz...');
            this.quizData = await this.generateDemoQuiz(questionCount, difficulty);
            this.metadata = {
                total_questions: this.quizData.length,
                ai_generated: false,
                extracted_skills: this.extractedSkills,
                difficulty_distribution: this.calculateDifficultyDistribution(),
                generated_at: new Date().toISOString()
            };
        }
    }

    async generateDemoQuiz(questionCount, difficulty) {
        console.log('🔧 Generating demo quiz...');
        console.log('🔧 Extracted skills:', this.extractedSkills);
        
        // Only allow questions for these valid languages
        const validLangs = ['java', 'dart', 'r', 'php', 'ruby', 'kotlin', 'swift'];
        let skills = [];
        
        // Check for Programming Languages category first
        if (this.extractedSkills['Programming Languages'] && this.extractedSkills['Programming Languages'].length > 0) {
            skills = this.extractedSkills['Programming Languages'].filter(l => validLangs.includes(l.toLowerCase()));
        } else if (this.extractedSkills.Languages && this.extractedSkills.Languages.length > 0) {
            skills = this.extractedSkills.Languages.filter(l => validLangs.includes(l.toLowerCase()));
        } else {
            skills = Object.values(this.extractedSkills).flat().map(s => s.toLowerCase()).filter(l => validLangs.includes(l));
        }
        
        console.log('🔧 Filtered skills:', skills);
        
        if (skills.length === 0) {
            // Fallback to java if no skills found
            console.log('🔧 No valid skills found, using java as fallback');
            skills = ['java'];
        }
        let questionBank;
        try {
            // Try to fetch the question_bank.json file
            const response = await fetch(`${this.backendUrl}/question_bank.json`);
            if (!response.ok) throw new Error('Failed to load question bank');
            questionBank = await response.json();
        } catch (err) {
            this.showNotification('Could not load question bank. Please ensure question_bank.json is available.', 'error');
            return [];
        }

        // Helper to flatten all questions for a skill and difficulty (only from Programming Languages)
        function getQuestionsForSkill(skill, difficulty) {
            let found = [];
            const category = 'Programming Languages';
            if (questionBank[category] && questionBank[category][skill]) {
                if (difficulty === 'mixed') {
                    // All difficulties for this skill
                    for (const diff in questionBank[category][skill]) {
                        found = found.concat(questionBank[category][skill][diff].map(q => ({...q, skill, category, difficulty: diff})));
                    }
                } else if (questionBank[category][skill][difficulty]) {
                    found = found.concat(questionBank[category][skill][difficulty].map(q => ({...q, skill, category, difficulty})));
                }
            }
            return found;
        }

        // Collect all questions for all valid skills (only from Programming Languages)
        let allQuestions = [];
        for (const skill of skills) {
            allQuestions = allQuestions.concat(getQuestionsForSkill(skill, difficulty));
        }

        // Shuffle and pick the requested number of questions
        function shuffle(arr) {
            for (let i = arr.length - 1; i > 0; i--) {
                const j = Math.floor(Math.random() * (i + 1));
                [arr[i], arr[j]] = [arr[j], arr[i]];
            }
            return arr;
        }
        allQuestions = shuffle(allQuestions);
        return allQuestions.slice(0, questionCount);
    }

    calculateDifficultyDistribution() {
        const distribution = { easy: 0, medium: 0, hard: 0 };
        this.quizData.forEach(q => {
            if (q.difficulty_level) {
                distribution[q.difficulty_level]++;
            }
        });
        return distribution;
    }

    showAnalysisResults() {
        const analysisSection = document.getElementById('analysisSection');
        const skillsContainer = document.getElementById('skillsContainer');
        const compositionContainer = document.getElementById('compositionContainer');

        // Display extracted skills
        let skillsHTML = '';
        if (Object.keys(this.extractedSkills).length > 0) {
        for (const [category, skills] of Object.entries(this.extractedSkills)) {
            if (skills.length > 0) {
                skillsHTML += `<div class="mb-3">
                    <h4 class="text-sm font-semibold text-gray-700 mb-2">${category}</h4>`;
                skills.forEach(skill => {
                    skillsHTML += `<span class="skill-tag">${skill}</span>`;
                });
                skillsHTML += '</div>';
            }
        }
        } else {
            skillsHTML = '<p class="text-gray-500">No specific skills detected. Using general programming questions.</p>';
        }
        skillsContainer.innerHTML = skillsHTML;

        // Display quiz composition
        const questionCount = this.quizData.length;
        const difficultyDistribution = this.calculateDifficultyDistribution();
        
        compositionContainer.innerHTML = `
            <div class="space-y-3">
                <div class="text-center">
                    <div class="text-3xl font-bold text-blue-600">${questionCount}</div>
                    <div class="text-sm text-gray-600">Total Questions</div>
                </div>
                <div class="space-y-2">
                    <div class="flex items-center justify-between">
                        <span class="text-sm difficulty-easy"><i class="fas fa-circle mr-2"></i>Easy</span>
                        <span class="text-sm font-medium">${difficultyDistribution.easy}</span>
                    </div>
                    <div class="flex items-center justify-between">
                        <span class="text-sm difficulty-medium"><i class="fas fa-circle mr-2"></i>Medium</span>
                        <span class="text-sm font-medium">${difficultyDistribution.medium}</span>
                    </div>
                    <div class="flex items-center justify-between">
                        <span class="text-sm difficulty-hard"><i class="fas fa-circle mr-2"></i>Hard</span>
                        <span class="text-sm font-medium">${difficultyDistribution.hard}</span>
                    </div>
                </div>
                ${this.metadata && this.metadata.ai_generated !== false ? 
                    '<div class="mt-3 text-xs text-green-600 text-center"><i class="fas fa-robot mr-1"></i>AI-Generated Questions</div>' :
                    '<div class="mt-3 text-xs text-blue-600 text-center"><i class="fas fa-cog mr-1"></i>Template-Based Questions</div>'
                }
            </div>
        `;

        this.showSection('analysisSection');
    }

    showQuiz() {
        this.hideSection('analysisSection');
        this.showSection('quizSection');
        
        this.currentQuestion = 0;
        this.userAnswers = {};
        this.startTime = new Date();
        
        // Show question source
        const sourceDiv = document.getElementById('questionSource');
        if (this.metadata && typeof this.metadata.ai_generated !== 'undefined') {
            sourceDiv.textContent = this.metadata.ai_generated
                ? 'Questions generated by Gemini AI'
                : 'Questions generated from template (manual JSON)';
        } else {
            sourceDiv.textContent = '';
        }
        
        this.updateProgressBar();
        this.displayCurrentQuestion();
        this.startTimer();
    }

    displayCurrentQuestion() {
        const question = this.quizData[this.currentQuestion];
        const container = document.getElementById('questionsContainer');
        
        // Use .template or .question for the question text
        const questionText = question.template || question.question || 'No question text available.';
        console.log('🔧 Displaying question:', question);
        console.log('🔧 Question text:', questionText);
        // Use .difficulty or .difficulty_level for difficulty
        const difficulty = (question.difficulty || question.difficulty_level || 'medium').toLowerCase();
        const difficultyClass = `difficulty-${difficulty}`;
        const difficultyLabel = difficulty.charAt(0).toUpperCase() + difficulty.slice(1);
        // Show language (skill) as a badge next to difficulty
        let language = (question.skill || 'General');
        language = language.charAt(0).toUpperCase() + language.slice(1);
        
        container.innerHTML = `
            <div class="question-card bg-white rounded-lg p-6 shadow-sm border">
                <div class="flex items-center justify-between mb-4">
                    <h3 class="text-lg font-semibold">Question ${this.currentQuestion + 1}</h3>
                    <div class="flex items-center space-x-2">
                    <span class="px-3 py-1 rounded-full text-xs font-medium ${difficultyClass}">
                            <i class="fas fa-circle mr-1"></i>${difficultyLabel}
                    </span>
                        <span class="px-3 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700 border border-gray-200">${language}</span>
                    </div>
                </div>
                <p class="text-gray-800 mb-6 text-lg leading-relaxed">${questionText}</p>
                <div class="space-y-3">
                    ${(question.options || []).map((option, index) => `
                        <label class="flex items-center p-4 border border-gray-200 rounded-lg cursor-pointer hover:bg-gray-50 transition-colors ${this.userAnswers[this.currentQuestion] === option ? 'bg-blue-50 border-blue-300' : ''}">
                            <input 
                                type="radio" 
                                name="question_${this.currentQuestion}" 
                                value="${option}"
                                class="mr-4 text-blue-600"
                                ${this.userAnswers[this.currentQuestion] === option ? 'checked' : ''}
                                onchange="jdQuiz.saveAnswer('${option.replace(/'/g, "\\'")}')"
                            >
                            <span class="text-gray-700 flex-1">${option}</span>
                        </label>
                    `).join('')}
                </div>
                ${question.explanation ? `
                    <div class="mt-4 p-3 bg-gray-50 rounded-lg">
                        <p class="text-sm text-gray-600">${question.explanation}</p>
                    </div>
                ` : ''}
            </div>
        `;

        this.updateNavigationButtons();
    }

    saveAnswer(answer) {
        this.userAnswers[this.currentQuestion] = answer;
        // Update the display to show selection
        this.displayCurrentQuestion();
    }

    updateProgressBar() {
        const progress = ((this.currentQuestion + 1) / this.quizData.length) * 100;
        document.getElementById('progressBar').style.width = `${progress}%`;
        document.getElementById('progressText').textContent = `${this.currentQuestion + 1} / ${this.quizData.length}`;
    }

    updateNavigationButtons() {
        const prevBtn = document.getElementById('prevBtn');
        const nextBtn = document.getElementById('nextBtn');
        const submitBtn = document.getElementById('submitBtn');
        
        // Update previous button
        prevBtn.disabled = this.currentQuestion === 0;
        
        // Update next/submit button
        if (this.currentQuestion === this.quizData.length - 1) {
            nextBtn.classList.add('hidden');
            submitBtn.classList.remove('hidden');
        } else {
            nextBtn.classList.remove('hidden');
            submitBtn.classList.add('hidden');
        }
    }

    previousQuestion() {
        if (this.currentQuestion > 0) {
            this.currentQuestion--;
            this.updateProgressBar();
            this.displayCurrentQuestion();
        }
    }

    nextQuestion() {
        if (this.currentQuestion < this.quizData.length - 1) {
            this.currentQuestion++;
            this.updateProgressBar();
            this.displayCurrentQuestion();
        }
    }

    startTimer() {
        this.timeRemaining = 900; // 15 minutes
        
        if (this.timerInterval) {
            clearInterval(this.timerInterval);
        }
        
        this.updateTimerDisplay();
        
        this.timerInterval = setInterval(() => {
            this.timeRemaining--;
            this.updateTimerDisplay();
            
            if (this.timeRemaining <= 0) {
                clearInterval(this.timerInterval);
                this.submitQuiz();
            }
        }, 1000);
    }

    updateTimerDisplay() {
        const minutes = Math.floor(this.timeRemaining / 60);
        const seconds = this.timeRemaining % 60;
        
        const timerElement = document.getElementById('timer');
        timerElement.textContent = `${minutes}:${seconds < 10 ? '0' : ''}${seconds}`;
        
        // Change color when time is running low
        if (this.timeRemaining < 60) {
            timerElement.classList.add('text-red-500');
        } else if (this.timeRemaining < 300) {
            timerElement.classList.add('text-yellow-500');
        }
    }

    submitQuiz() {
        if (this.timerInterval) {
            clearInterval(this.timerInterval);
        }
        
        this.hideSection('quizSection');
        this.showSection('resultsSection');
        
        this.calculateAndDisplayResults();
    }

    calculateAndDisplayResults() {
        let correctCount = 0;
        let totalAnswered = 0;
        let unansweredCount = 0;
        const results = [];
        const difficultyTotals = { easy: 0, medium: 0, hard: 0 };
        const difficultyCorrect = { easy: 0, medium: 0, hard: 0 };
        const difficultyAnswered = { easy: 0, medium: 0, hard: 0 };
        const difficultyUnanswered = { easy: 0, medium: 0, hard: 0 };

        this.quizData.forEach((question, index) => {
            // Get correct answer text (support both index and value)
            let correctAnswer = question.correct_answer;
            if (typeof correctAnswer === 'number' && Array.isArray(question.options)) {
                correctAnswer = question.options[correctAnswer];
            }
            // Accept both .correct_answer and .correct (for question_bank.json)
            if (typeof question.correct === 'number' && Array.isArray(question.options)) {
                correctAnswer = question.options[question.correct];
            }
            // User answer
            const userAnswer = this.userAnswers[index];
            const isAnswered = !!userAnswer;
            const isCorrect = isAnswered && userAnswer === correctAnswer;
            const difficulty = (question.difficulty || question.difficulty_level || 'medium').toLowerCase();
            // Track per-difficulty
            if (difficultyTotals[difficulty] !== undefined) difficultyTotals[difficulty]++;
            if (isAnswered && difficultyAnswered[difficulty] !== undefined) difficultyAnswered[difficulty]++;
            if (!isAnswered && difficultyUnanswered[difficulty] !== undefined) difficultyUnanswered[difficulty]++;
            if (isCorrect && difficultyCorrect[difficulty] !== undefined) difficultyCorrect[difficulty]++;
            if (isAnswered) totalAnswered++;
            if (!isAnswered) unansweredCount++;
            if (isCorrect) correctCount++;
            results.push({
                question: question.template || question.question,
                userAnswer: userAnswer || 'Not answered',
                correctAnswer: correctAnswer || 'Not available',
                isCorrect,
                explanation: question.explanation,
                category: question.category,
                difficulty,
            });
        });
        const percentage = totalAnswered > 0 ? Math.round((correctCount / totalAnswered) * 100) : 0;
        const totalPercentage = Math.round((correctCount / this.quizData.length) * 100);
        this.displayResults(correctCount, totalAnswered, unansweredCount, percentage, totalPercentage, results, difficultyTotals, difficultyCorrect, difficultyAnswered, difficultyUnanswered);
    }

    displayResults(correct, answered, unanswered, percentage, totalPercentage, results, difficultyTotals, difficultyCorrect, difficultyAnswered, difficultyUnanswered) {
        const container = document.getElementById('resultsContent');
        const suggestionsContainer = document.getElementById('suggestionsContainer');
        const endTime = new Date();
        const timeTaken = Math.floor((endTime - this.startTime) / 1000);
        const minutes = Math.floor(timeTaken / 60);
        const seconds = timeTaken % 60;
        // Determine which difficulties are present
        const presentDifficulties = Object.keys(difficultyTotals).filter(d => difficultyTotals[d] > 0);
        container.innerHTML = `
            <div class="space-y-6">
                <!-- Score Summary -->
                <div class="bg-gradient-to-r from-blue-500 to-purple-600 text-white rounded-lg p-6">
                    <div class="text-center">
                        <div class="text-4xl font-bold mb-2">${percentage}%</div>
                        <div class="text-lg">${correct} out of ${answered} answered correctly</div>
                        <div class="text-lg">${unanswered} unanswered</div>
                        <div class="text-sm opacity-90">${correct} out of ${this.quizData.length} total questions</div>
                        <div class="text-sm opacity-90 mt-2">Time taken: ${minutes}m ${seconds}s</div>
                    </div>
                </div>
                <!-- Performance Analysis -->
                <div class="grid grid-cols-1 md:grid-cols-${presentDifficulties.length} gap-4">
                    ${presentDifficulties.map(d => `
                        <div class="bg-white rounded-lg p-4 border text-center">
                            <div class="text-2xl font-bold ${d === 'easy' ? 'text-green-500' : d === 'medium' ? 'text-yellow-500' : 'text-red-500'}">${difficultyCorrect[d]}/${difficultyTotals[d]}</div>
                            <div class="text-sm text-gray-600">${d.charAt(0).toUpperCase() + d.slice(1)} Questions Correct</div>
                            <div class="text-xs text-gray-500">${difficultyAnswered[d]} answered, ${difficultyUnanswered[d]} unanswered</div>
                        </div>
                    `).join('')}
                </div>
                <!-- Detailed Results -->
                <div class="bg-white rounded-lg p-6 border">
                    <h3 class="text-xl font-bold mb-4">Detailed Results</h3>
                    <div class="space-y-4 max-h-96 overflow-y-auto">
                        ${results.map((result, index) => `
                            <div class="border rounded-lg p-4 ${result.isCorrect ? 'border-green-200 bg-green-50' : result.userAnswer === 'Not answered' ? 'border-gray-200 bg-gray-50' : 'border-red-200 bg-red-50'}">
                                <div class="flex items-start justify-between mb-2">
                                    <div class="font-medium text-sm">Question ${index + 1}</div>
                                    <div class="flex items-center space-x-2">
                                        ${result.difficulty ? `<span class="px-2 py-1 rounded text-xs bg-gray-100">${result.difficulty}</span>` : ''}
                                        <span class="text-sm ${result.isCorrect ? 'text-green-600' : result.userAnswer === 'Not answered' ? 'text-gray-600' : 'text-red-600'}">
                                            ${result.isCorrect ? '✓ Correct' : result.userAnswer === 'Not answered' ? '○ Not answered' : '✗ Incorrect'}
                                        </span>
                                    </div>
                                </div>
                                <p class="text-sm mb-2">${result.question}</p>
                                <div class="text-xs space-y-1">
                                    <div><strong>Your answer:</strong> <span class="${result.isCorrect ? 'text-green-600' : result.userAnswer === 'Not answered' ? 'text-gray-600' : 'text-red-600'}">${result.userAnswer}</span></div>
                                    <div><strong>Correct answer:</strong> <span class="text-green-600">${result.correctAnswer}</span></div>
                                    ${result.explanation ? `<div class="text-gray-600 mt-2"><strong>Explanation:</strong> ${result.explanation}</div>` : ''}
                                </div>
                            </div>
                        `).join('')}
                    </div>
                </div>
                <!-- Action Buttons -->
                <div class="flex flex-col sm:flex-row gap-4 justify-center">
                    <button onclick="jdQuiz.restartQuiz()" class="bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 px-6 rounded-lg transition duration-300">
                        <i class="fas fa-redo mr-2"></i>Try Again
                    </button>
                    <button onclick="jdQuiz.newQuiz()" class="bg-green-600 hover:bg-green-700 text-white font-bold py-3 px-6 rounded-lg transition duration-300">
                        <i class="fas fa-plus mr-2"></i>New Quiz
                    </button>
                    <button onclick="jdQuiz.downloadResults()" class="bg-purple-600 hover:bg-purple-700 text-white font-bold py-3 px-6 rounded-lg transition duration-300">
                        <i class="fas fa-download mr-2"></i>Download Results
                    </button>
                </div>
            </div>
        `;
        // Render charts
        setTimeout(() => {
            this.renderScorePieChart(correct, answered, unanswered);
            this.renderDifficultyBarChart(results, difficultyTotals, difficultyCorrect, difficultyAnswered, difficultyUnanswered);
        }, 100);
        // Show suggestions
        this.showSuggestions(results);
    }

    renderScorePieChart(correct, answered, unanswered) {
        const ctx = document.getElementById('scorePieChart').getContext('2d');
        if (this.scorePieChart) this.scorePieChart.destroy();
        this.scorePieChart = new Chart(ctx, {
            type: 'pie',
            data: {
                labels: ['Correct', 'Incorrect', 'Unanswered'],
                datasets: [{
                    data: [correct, answered - correct, unanswered],
                    backgroundColor: ['#10B981', '#EF4444', '#F59E0B'],
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }

    renderDifficultyBarChart(results, difficultyTotals, difficultyCorrect, difficultyAnswered, difficultyUnanswered) {
        const ctx = document.getElementById('difficultyBarChart').getContext('2d');
        if (this.difficultyBarChart) this.difficultyBarChart.destroy();
        const difficulties = Object.keys(difficultyTotals).filter(d => difficultyTotals[d] > 0);
        this.difficultyBarChart = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: difficulties.map(d => d.charAt(0).toUpperCase() + d.slice(1)),
                datasets: [
                    {
                        label: 'Correct',
                        data: difficulties.map(d => difficultyCorrect[d]),
                        backgroundColor: '#10B981',
                    },
                    {
                        label: 'Incorrect',
                        data: difficulties.map(d => difficultyAnswered[d] - difficultyCorrect[d]),
                        backgroundColor: '#EF4444',
                    },
                    {
                        label: 'Unanswered',
                        data: difficulties.map(d => difficultyUnanswered[d]),
                        backgroundColor: '#F59E0B',
                    }
                ]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: { position: 'top' }
                },
                scales: {
                    x: { stacked: true },
                    y: { stacked: true, beginAtZero: true }
                }
            }
        });
    }

    showSuggestions(results) {
        const suggestionsContainer = document.getElementById('suggestionsContainer');
        // Find weak areas (categories/skills with most incorrect answers)
        const wrong = results.filter(r => !r.isCorrect && r.userAnswer !== 'Not answered');
        if (wrong.length === 0) {
            suggestionsContainer.innerHTML = `<div class="bg-green-50 border border-green-200 rounded-lg p-4 text-green-700 text-center font-semibold">Excellent! You answered all questions correctly or left some unanswered. Keep it up!</div>`;
            return;
        }
        // Count by skill/category
        const skillCount = {};
        wrong.forEach(r => {
            const key = r.skill || r.category || 'General';
            skillCount[key] = (skillCount[key] || 0) + 1;
        });
        // Sort by most wrong
        const sorted = Object.entries(skillCount).sort((a, b) => b[1] - a[1]);
        // Suggestion resources (expand as needed)
        const resources = {
            'python': { name: 'Python', url: 'https://realpython.com/' },
            'java': { name: 'Java', url: 'https://www.geeksforgeeks.org/java/' },
            'react': { name: 'React', url: 'https://reactjs.org/docs/getting-started.html' },
            'git': { name: 'Git', url: 'https://www.atlassian.com/git/tutorials' },
            'algorithms': { name: 'Algorithms', url: 'https://visualgo.net/en' },
            'sorting': { name: 'Sorting', url: 'https://www.geeksforgeeks.org/sorting-algorithms/' },
            'microservices': { name: 'Microservices', url: 'https://martinfowler.com/microservices/' },
            'load-balancing': { name: 'Load Balancing', url: 'https://www.nginx.com/learn/load-balancing/' },
            'teamwork': { name: 'Teamwork', url: 'https://www.atlassian.com/team-playbook/plays' },
            'general': { name: 'Programming', url: 'https://www.freecodecamp.org/' },
        };
        let html = `<div class="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
            <h4 class="font-semibold text-yellow-700 mb-2"><i class="fas fa-lightbulb mr-2"></i>Suggestions to Improve</h4>
            <ul class="list-disc pl-6 space-y-1">`;
        sorted.forEach(([skill, count]) => {
            const res = resources[skill] || { name: skill.charAt(0).toUpperCase() + skill.slice(1), url: 'https://www.google.com/search?q=' + encodeURIComponent(skill + ' tutorial') };
            html += `<li>Review <strong>${res.name}</strong> (<a href="${res.url}" target="_blank" class="text-blue-600 underline">Resource</a>) — ${count} question(s) incorrect</li>`;
        });
        html += `</ul></div>`;
        suggestionsContainer.innerHTML = html;
    }

    async downloadResults() {
        // Generate PDF with charts, answers, and suggestions
        const { jsPDF } = window.jspdf;
        const pdf = new jsPDF({ orientation: 'portrait', unit: 'pt', format: 'a4' });
        // Title
        pdf.setFontSize(22);
        pdf.setTextColor(44, 62, 80);
        pdf.text('CodeQuest JD Quiz Report', 40, 50);
        pdf.setFontSize(12);
        pdf.setTextColor(100, 100, 100);
        pdf.text(`Date: ${new Date().toLocaleString()}`, 40, 70);
        // Section: Charts
        pdf.setFontSize(14);
        pdf.setTextColor(44, 62, 80);
        pdf.text('Score Breakdown', 40, 100);
        pdf.text('Difficulty Analysis', 220, 100);
        // Score Pie Chart
        const pieCanvas = document.getElementById('scorePieChart');
        const pieImg = await html2canvas(pieCanvas, { backgroundColor: null }).then(canvas => canvas.toDataURL('image/png'));
        pdf.addImage(pieImg, 'PNG', 40, 110, 120, 120);
        // Difficulty Bar Chart
        const barCanvas = document.getElementById('difficultyBarChart');
        const barImg = await html2canvas(barCanvas, { backgroundColor: null }).then(canvas => canvas.toDataURL('image/png'));
        pdf.addImage(barImg, 'PNG', 220, 110, 120, 120);
        let y = 250;
        // Section: Suggestions
        pdf.setFontSize(14);
        pdf.setTextColor(44, 62, 80);
        pdf.text('Suggestions to Improve', 40, y);
        pdf.setFontSize(11);
        pdf.setTextColor(80, 80, 80);
        const suggestions = document.getElementById('suggestionsContainer').innerText;
        pdf.text(suggestions, 40, y + 18, { maxWidth: 500 });
        y += 60;
        // Section: Detailed Results
        pdf.setFontSize(14);
        pdf.setTextColor(44, 62, 80);
        pdf.text('Detailed Results', 40, y);
        y += 16;
        pdf.setFontSize(10);
        this.quizData.forEach((q, i) => {
            if (y > 750) { pdf.addPage(); y = 50; }
            // Get correct answer text
            let correctAnswer = q.correct_answer;
            if (typeof correctAnswer === 'number' && Array.isArray(q.options)) {
                correctAnswer = q.options[correctAnswer];
            }
            if (typeof q.correct === 'number' && Array.isArray(q.options)) {
                correctAnswer = q.options[q.correct];
            }
            const userAnswer = this.userAnswers[i] || 'Not answered';
            const isCorrect = userAnswer === correctAnswer;
            // Question
            pdf.setFont(undefined, 'bold');
            pdf.setTextColor(44, 62, 80);
            pdf.text(`${i + 1}. ${q.template || q.question}`, 40, y, { maxWidth: 500 }); y += 13;
            // User answer
            pdf.setFont(undefined, 'normal');
            if (isCorrect) {
                pdf.setTextColor(16, 185, 129); // green
                pdf.text(`Your answer: ${userAnswer} ✓`, 60, y);
            } else if (userAnswer === 'Not answered') {
                pdf.setTextColor(120, 120, 120); // gray
                pdf.text(`Your answer: Not answered`, 60, y);
            } else {
                pdf.setTextColor(239, 68, 68); // red
                pdf.text(`Your answer: ${userAnswer} ✗`, 60, y);
            }
            y += 12;
            // Correct answer
            pdf.setTextColor(16, 185, 129);
            pdf.text(`Correct answer: ${correctAnswer || 'Not available'}`, 60, y);
            y += 12;
            // Explanation
            if (q.explanation) {
                pdf.setTextColor(80, 80, 80);
                pdf.text(`Explanation: ${q.explanation}`, 60, y, { maxWidth: 480 });
                y += 12;
            }
            y += 8;
        });
        pdf.save('CodeQuest-JD-Quiz-Report.pdf');
    }

    // Utility methods
    showSection(sectionId) {
        document.getElementById(sectionId).classList.remove('hidden');
    }

    hideSection(sectionId) {
        document.getElementById(sectionId).classList.add('hidden');
    }

    showNotification(message, type = 'info') {
        // Create notification element
        const notification = document.createElement('div');
        notification.className = `fixed top-4 right-4 z-50 px-6 py-3 rounded-lg shadow-lg text-white max-w-sm ${
            type === 'success' ? 'bg-green-500' : 
            type === 'error' ? 'bg-red-500' : 
            type === 'warning' ? 'bg-yellow-500' : 'bg-blue-500'
        }`;
        notification.innerHTML = message;
        
        document.body.appendChild(notification);
        
        // Remove after 3 seconds
        setTimeout(() => {
            notification.remove();
        }, 3000);
    }

    // Add back the missing countByDifficulty method
    countByDifficulty(results, difficulty, correct) {
        return results.filter(r => r.difficulty === difficulty && (correct ? r.isCorrect : true)).length;
    }

    restartQuiz() {
        window.location.href = 'jd-quiz.html';
    }

    newQuiz() {
        window.location.href = 'jd-quiz.html';
    }
}

// Global functions for onclick handlers
function loadTemplate(company) {
    if (window.jdQuiz) {
        window.jdQuiz.loadTemplate(company);
    }
}

function analyzeAndGenerateQuiz() {
    if (window.jdQuiz) {
        window.jdQuiz.analyzeAndGenerateQuiz();
    }
}

function previousQuestion() {
    if (window.jdQuiz) {
        window.jdQuiz.previousQuestion();
    }
}

function nextQuestion() {
    if (window.jdQuiz) {
        window.jdQuiz.nextQuestion();
    }
}

function submitQuiz() {
    if (window.jdQuiz) {
        window.jdQuiz.submitQuiz();
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    window.jdQuiz = new JDQuizGenerator();
    console.log('🎯 JD Quiz Generator ready!');
});