document.addEventListener('DOMContentLoaded', function() {
  const questions = document.querySelectorAll('.question-block');
  questions.forEach((q, idx) => {
    const nextBtn = q.querySelector('.next-btn');
    const prevBtn = q.querySelector('.prev-btn');
    if (nextBtn) {
      nextBtn.addEventListener('click', function() {
        q.style.display = 'none';
        questions[idx + 1].style.display = 'block';
      });
    }
    if (prevBtn) {
      prevBtn.addEventListener('click', function() {
        q.style.display = 'none';
        questions[idx - 1].style.display = 'block';
      });
    }
    // Option selection highlight
    const options = q.querySelectorAll('.option-label');
    options.forEach(label => {
      label.addEventListener('click', function() {
        options.forEach(l => l.classList.remove('selected'));
        label.classList.add('selected');
      });
    });
  });
});
