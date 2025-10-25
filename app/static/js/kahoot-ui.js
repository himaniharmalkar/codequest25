// Kahoot-Style Test Interface Enhancement
// This script enhances the test UI with Kahoot-like interactions

// Initialize test UI
function initKahootUI() {
  // Add event listeners to option cards
  document.querySelectorAll('.option-card').forEach(card => {
    card.addEventListener('click', function() {
      // Remove selected class and icon from all options
      document.querySelectorAll('.option-card').forEach(c => {
        c.classList.remove('selected');
        const checkIcon = c.querySelector('.selected-icon');
        if (checkIcon) checkIcon.remove();
      });

      // Add selected class and icon to clicked option
      this.classList.add('selected');
      const icon = document.createElement('span');
      icon.className = 'selected-icon';
      icon.innerHTML = '<i class="fas fa-check-circle" style="color:#10b981;font-size:1.5rem;margin-left:8px;"></i>';
      this.appendChild(icon);

      // Store the answer
      if (!window.currentTest.answers) window.currentTest.answers = {};
      const qid = this.getAttribute('onclick').match(/,\s*(\d+)/);
      if (qid && qid[1]) {
        window.currentTest.answers[parseInt(qid[1])] = this.getAttribute('data-option');
      }

      // Add animation
      this.style.animation = 'pulse 0.3s ease';
      setTimeout(() => {
        this.style.animation = '';
      }, 300);
    });
  });
}

// Render question in Kahoot style
function renderKahootQuestion(question, questionNumber, totalQuestions) {
  const testSection = document.getElementById('testSection');
  if (!testSection) return;
  
  testSection.innerHTML = `
    <div class="test-container active" style="background: #f8fafc; border-radius: 1rem; box-shadow: 0 2px 16px rgba(16,185,129,0.08); padding: 2rem;">
      <!-- Progress Bar -->
      <div class="progress-container" style="margin-bottom:1rem;">
        <div class="progress-bar" style="height:8px; border-radius:4px; background:#e5e7eb;">
          <div style="height:8px; border-radius:4px; background:linear-gradient(90deg,#10b981,#34d399); width:${(questionNumber / totalQuestions) * 100}%"></div>
        </div>
      </div>

      <!-- Timer + Attempted + Map -->
      <div style="display:flex; align-items:center; justify-content:space-between; gap:12px; margin-bottom:1rem; flex-wrap:wrap;">
        <div class="timer-text" id="timerDisplay" style="font-size:1.2rem; color:#1e293b; font-weight:600;">
          <i class="fas fa-clock"></i> 0:30
        </div>
        <div id="attemptedBadge" style="font-weight:600; color:#0f172a; background:#e2e8f0; border-radius:999px; padding:6px 12px;">
          Attempted ${countAttempted()}/${totalQuestions}
        </div>
        <button onclick="openQuestionMap()" style="border:none; background:#eef2ff; color:#3730a3; font-weight:600; border-radius:8px; padding:8px 12px; cursor:pointer;">
          <i class="fas fa-th"></i> Question Map
        </button>
      </div>

      <!-- Question Card -->
      <div class="question-card" style="background:#fff; border-radius:1rem; box-shadow:0 1px 8px rgba(52,211,153,0.08); padding:1.5rem;">
        <div class="question-number" style="font-size:1rem; color:#64748b; margin-bottom:0.5rem;">
          Question ${questionNumber} of ${totalQuestions}
        </div>

        <div class="question-text" style="font-size:1.25rem; color:#0f172a; font-weight:500; margin-bottom:1.5rem;">
          ${question.question}
        </div>

        <!-- Answer Options -->
        <div class="options-grid" style="display:grid; grid-template-columns:repeat(2,1fr); gap:1rem;">
          ${question.options.map((option, index) => `
            <div class="option-card" data-option="${option}" onclick="selectOption('${option}', ${question.id})" style="background:#f1f5f9; border-radius:0.75rem; padding:1rem; cursor:pointer; transition:box-shadow 0.2s; box-shadow:0 1px 4px rgba(16,185,129,0.06); display:flex; align-items:center;">
              <span class="option-letter" style="font-size:1.1rem; font-weight:700; color:#10b981; margin-right:0.75rem;">${String.fromCharCode(65 + index)}</span>
              <div class="option-text" style="font-size:1rem; color:#334155;">${option}</div>
            </div>
          `).join('')}
        </div>
      </div>

      <!-- Navigation Buttons -->
      <div class="nav-buttons" style="margin-top:2rem; display:flex; gap:1rem; justify-content:flex-end;">
        ${questionNumber > 1 ? `
          <button class="nav-button" onclick="previousQuestion()" style="background:#e0e7ff; color:#3730a3; border-radius:0.5rem; padding:0.75rem 1.5rem; font-weight:600; border:none; cursor:pointer;">
            <i class="fas fa-arrow-left"></i> Previous
          </button>
        ` : ''}

        ${questionNumber < totalQuestions ? `
          <button class="nav-button" onclick="nextQuestion()" id="nextBtn" style="background:linear-gradient(135deg,#10b981,#34d399); color:white; border-radius:0.5rem; padding:0.75rem 1.5rem; font-weight:600; border:none; cursor:pointer;">
            Next <i class="fas fa-arrow-right"></i>
          </button>
        ` : `
          <button class="nav-button" onclick="submitTest()" id="submitBtn" style="background:linear-gradient(135deg,#10b981,#34d399); color:white; border-radius:0.5rem; padding:0.75rem 1.5rem; font-weight:600; border:none; cursor:pointer;">
            <i class="fas fa-check"></i> Submit Test
          </button>
        `}
      </div>
    </div>

    <!-- Question Map Modal -->
    <div id="questionMapModal" style="display:none; position:fixed; inset:0; background:rgba(15,23,42,0.6); z-index:9999; align-items:center; justify-content:center;">
      <div style="background:#ffffff; width:min(720px, 92vw); max-height:80vh; overflow:auto; border-radius:12px; box-shadow:0 10px 30px rgba(0,0,0,0.2); padding:20px;">
        <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:12px;">
          <h3 style="font-size:1.25rem; color:#0f172a;">Question Map</h3>
          <button onclick="closeQuestionMap()" style="border:none; background:#f1f5f9; color:#0f172a; border-radius:8px; padding:6px 10px; cursor:pointer;">Close</button>
        </div>
        <div id="questionMapGrid" style="display:grid; grid-template-columns:repeat(auto-fill, minmax(44px,1fr)); gap:10px;"></div>
      </div>
    </div>
  `;
  
  // Initialize UI interactions
  initKahootUI();
  // Restore selected state if answer exists
  if (window.currentTest.answers && window.currentTest.answers[question.id]) {
    const selectedOption = window.currentTest.answers[question.id];
    document.querySelectorAll('.option-card').forEach(card => {
      if (card.getAttribute('data-option') === selectedOption) {
        card.classList.add('selected');
        const icon = document.createElement('span');
        icon.className = 'selected-icon';
        icon.innerHTML = '<i class="fas fa-check-circle" style="color:#10b981;font-size:1.5rem;margin-left:8px;"></i>';
        card.appendChild(icon);
      }
    });
  }
  // Restart timer each render
  if (window.questionTimer) clearInterval(window.questionTimer);
  window.questionTimer = startQuestionTimer(30);
  // Build/update question map grid
  buildQuestionMap();
}

// Select option with animation
function selectOption(option, questionId) {
  // Store the answer
  if (!currentTest.answers) currentTest.answers = {};
  currentTest.answers[questionId] = option;
  // Update attempted badge
  const badge = document.getElementById('attemptedBadge');
  if (badge) {
    const total = currentTest.questions.length;
    badge.textContent = `Attempted ${countAttempted()}/${total}`;
  }
  // Refresh question map if open
  buildQuestionMap();
  
  // Play sound effect (optional)
  playClickSound();
}

// Count attempted answers
function countAttempted() {
  if (!window.currentTest || !window.currentTest.answers) return 0;
  return Object.values(window.currentTest.answers).filter(Boolean).length;
}

// Build question map UI
function buildQuestionMap() {
  const grid = document.getElementById('questionMapGrid');
  if (!grid) return;
  grid.innerHTML = '';
  const total = currentTest.questions.length;
  for (let i = 0; i < total; i++) {
    const q = currentTest.questions[i];
    const attempted = !!currentTest.answers[q.id];
    const isCurrent = i === currentQuestionIndex;
    const btn = document.createElement('button');
    btn.textContent = (i + 1).toString();
    btn.style.border = 'none';
    btn.style.borderRadius = '10px';
    btn.style.padding = '10px 0';
    btn.style.cursor = 'pointer';
    btn.style.fontWeight = '700';
    btn.style.color = isCurrent ? '#fff' : attempted ? '#065f46' : '#334155';
    btn.style.background = isCurrent ? '#10b981' : attempted ? '#d1fae5' : '#e2e8f0';
    btn.addEventListener('click', () => gotoQuestion(i));
    grid.appendChild(btn);
  }
}

// Open/close question map
function openQuestionMap() {
  const modal = document.getElementById('questionMapModal');
  if (modal) modal.style.display = 'flex';
}
function closeQuestionMap() {
  const modal = document.getElementById('questionMapModal');
  if (modal) modal.style.display = 'none';
}

// Jump to a specific question index
function gotoQuestion(index) {
  if (index < 0 || index >= currentTest.questions.length) return;
  currentQuestionIndex = index;
  renderKahootQuestion(
    currentTest.questions[currentQuestionIndex],
    currentQuestionIndex + 1,
    currentTest.questions.length
  );
  closeQuestionMap();
}

// Next question with transition
function nextQuestion() {
  const currentCard = document.querySelector('.question-card');
  if (currentCard) {
    currentCard.style.animation = 'slideInDown 0.5s ease-out reverse';
    setTimeout(() => {
      currentQuestionIndex++;
      if (currentQuestionIndex < currentTest.questions.length) {
        // Adaptive reorder after each 5 questions
        if (typeof maybeReorderForAdaptive === 'function') {
          maybeReorderForAdaptive(5);
        }
        renderKahootQuestion(
          currentTest.questions[currentQuestionIndex],
          currentQuestionIndex + 1,
          currentTest.questions.length
        );
      } else {
        // Last question reached, show submit button
        renderKahootQuestion(
          currentTest.questions[currentTest.questions.length - 1],
          currentTest.questions.length,
          currentTest.questions.length
        );
        document.getElementById('nextBtn')?.classList.add('hidden');
        document.getElementById('submitBtn')?.classList.remove('hidden');
      }
    }, 300);
  }
}

// Previous question
function previousQuestion() {
  const currentCard = document.querySelector('.question-card');
  if (currentCard) {
    currentCard.style.animation = 'slideInDown 0.5s ease-out reverse';
    setTimeout(() => {
      currentQuestionIndex--;
      if (currentQuestionIndex >= 0) {
        renderKahootQuestion(
          currentTest.questions[currentQuestionIndex],
          currentQuestionIndex + 1,
          currentTest.questions.length
        );
      } else {
        // If at first question, stay at first
        currentQuestionIndex = 0;
        renderKahootQuestion(
          currentTest.questions[0],
          1,
          currentTest.questions.length
        );
      }
    }, 300);
  }
}

// Display score in Kahoot style
function displayKahootScore(score, totalQuestions) {
  const testSection = document.getElementById('testSection');
  if (!testSection) return;
  
  const percentage = Math.round((score / totalQuestions) * 100);
  const emoji = percentage >= 80 ? '🎉' : percentage >= 60 ? '👍' : percentage >= 40 ? '😊' : '💪';
  const message = percentage >= 80 ? 'Excellent!' : percentage >= 60 ? 'Good Job!' : percentage >= 40 ? 'Keep Practicing!' : 'Don\'t Give Up!';
  
  testSection.innerHTML = `
    <div class="test-container active" style="display: flex; align-items: center; justify-content: center;">
      <div class="score-card">
        <div style="font-size: 4rem; margin-bottom: 1rem;">${emoji}</div>
        <h2 style="font-size: 2.5rem; color: #1e293b; margin-bottom: 1rem;">${message}</h2>
        <div class="score-number">${score}/${totalQuestions}</div>
        <div class="score-label">Correct Answers</div>
        
        <div style="margin: 2rem 0;">
          <div style="font-size: 3rem; font-weight: bold; color: ${percentage >= 60 ? '#10b981' : '#f59e0b'};">
            ${percentage}%
          </div>
          <div style="color: #64748b; font-size: 1.2rem;">Accuracy</div>
        </div>
        
        <div class="nav-buttons" style="margin-top: 2rem;">
          <button class="nav-button" onclick="window.location.reload()" style="background: linear-gradient(135deg, #667eea, #764ba2); color: white;">
            <i class="fas fa-redo"></i> Try Again
          </button>
          <button class="nav-button" onclick="window.location.href='/'" style="background: linear-gradient(135deg, #10b981, #34d399); color: white;">
            <i class="fas fa-home"></i> Home
          </button>
        </div>
      </div>
    </div>
  `;
  
  // Add confetti animation for high scores
  if (percentage >= 80) {
    createConfetti();
  }
}

// Confetti animation for celebrations
function createConfetti() {
  const colors = ['#ff6ac1', '#7386ff', '#10b981', '#f59e0b', '#e11d48'];
  const confettiCount = 50;
  
  for (let i = 0; i < confettiCount; i++) {
    const confetti = document.createElement('div');
    confetti.style.position = 'fixed';
    confetti.style.width = '10px';
    confetti.style.height = '10px';
    confetti.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
    confetti.style.left = Math.random() * 100 + '%';
    confetti.style.top = '-10px';
    confetti.style.opacity = '1';
    confetti.style.borderRadius = '50%';
    confetti.style.zIndex = '9999';
    confetti.style.pointerEvents = 'none';
    
    document.body.appendChild(confetti);
    
    const fallDuration = 2 + Math.random() * 2;
    const fallDistance = 100 + Math.random() * 20;
    
    confetti.animate([
      { transform: 'translateY(0) rotate(0deg)', opacity: 1 },
      { transform: `translateY(${fallDistance}vh) rotate(${360 * Math.random()}deg)`, opacity: 0 }
    ], {
      duration: fallDuration * 1000,
      easing: 'cubic-bezier(0.25, 0.46, 0.45, 0.94)'
    }).onfinish = () => confetti.remove();
  }
}

// Sound effect for clicks (optional - silent by default)
function playClickSound() {
  // You can add actual sound here if you have audio files
  // const audio = new Audio('/static/sounds/click.mp3');
  // audio.play();
}

// Timer countdown for Kahoot effect
function startQuestionTimer(seconds = 30) {
  let remaining = seconds;
  const timerDisplay = document.getElementById('timerDisplay');
  
  const interval = setInterval(() => {
    remaining--;
    
    if (timerDisplay) {
      const mins = Math.floor(remaining / 60);
      const secs = remaining % 60;
      timerDisplay.innerHTML = `<i class="fas fa-clock"></i> ${mins}:${secs.toString().padStart(2, '0')}`;
      
      // Change color when time is running out
      if (remaining <= 10) {
        timerDisplay.style.color = '#ef4444';
        timerDisplay.style.animation = 'pulse 0.5s infinite';
      }
    }
    
    if (remaining <= 0) {
      clearInterval(interval);
      // Auto-advance to next question if no answer selected
      const nextBtn = document.getElementById('nextBtn');
      if (nextBtn) {
        nextBtn.click();
      }
    }
  }, 1000);
  
  return interval;
}

// Export functions for use in main script
if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    renderKahootQuestion,
    displayKahootScore,
    selectOption,
    nextQuestion,
    previousQuestion
  };
}
