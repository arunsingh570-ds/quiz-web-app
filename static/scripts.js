function validateRegister() {
    let name = document.querySelector('input[name="name"]');
    let password = document.querySelector('input[name="password"]');

    if (name && name.value.trim().length < 3) {
        alert("Name must be at least 3 characters");
        return false;
    }

    if (password && password.value.trim().length < 4) {
        alert("Password must be at least 4 characters");
        return false;
    }

    return true;
}

function checkQuiz() {
    let radios = document.querySelectorAll('input[type="radio"]');
    let checked = false;

    radios.forEach(function(radio) {
        if (radio.checked) {
            checked = true;
        }
    });

    if (!checked) {
        alert("Please select at least one answer");
        return false;
    }

    return true;
}

function formatTime(seconds) {
    let minutes = Math.floor(seconds / 60);
    let secs = seconds % 60;
    return minutes + ":" + String(secs).padStart(2, "0");
}

function updateProgress() {
    let questions = document.querySelectorAll(".quiz-card, .question-card");
    let totalQuestions = questions.length;
    let answeredQuestions = 0;

    questions.forEach(function(card) {
        let selected = card.querySelector('input[type="radio"]:checked');
        if (selected) {
            answeredQuestions++;
        }
    });

    let percent = totalQuestions > 0 ? Math.round((answeredQuestions / totalQuestions) * 100) : 0;

    let progressBar = document.getElementById("progressBar");
    if (progressBar) {
        progressBar.style.width = percent + "%";
        progressBar.textContent = percent + "%";
    }
}

function lockQuestion(card) {
    if (card.dataset.locked === "true") return;

    card.dataset.locked = "true";
    card.classList.add("locked");

    let options = card.querySelectorAll(".question-option");
    let hasAnswered = false;

    options.forEach(function(option) {
        if (option.checked) {
            hasAnswered = true;
        }
    });

    // Sirf unanswered question lock hone par disable karo
    if (!hasAnswered) {
        options.forEach(function(option) {
            option.disabled = true;
        });
    }

    let timerBadge = card.querySelector(".question-timer, .questionTimer");
    if (timerBadge) {
        timerBadge.textContent = "Locked";
        timerBadge.classList.remove("bg-warning", "text-dark");
        timerBadge.classList.add("bg-danger");
    }

    if (!hasAnswered) {
        let msg = card.querySelector(".lock-message, .lockMessage");
        if (msg) {
            msg.classList.remove("d-none");
        }
    }
}

function startQuestionTimer(card) {
    if (card.dataset.started === "true" || card.dataset.locked === "true") return;

    card.dataset.started = "true";
    let timeLeft = 30;

    let timerBadge = card.querySelector(".question-timer, .questionTimer");
    if (timerBadge) {
        timerBadge.textContent = timeLeft + " sec";
    }

    let interval = setInterval(function() {
        let anyAnswered = card.querySelector('input[type="radio"]:checked');

        if (anyAnswered) {
            clearInterval(interval);
            card.classList.add("answered");

            // IMPORTANT:
            // Answered question ke options disable nahi karne
            // warna checked value form ke saath submit nahi hoti

            if (timerBadge) {
                timerBadge.textContent = "Answered";
                timerBadge.classList.remove("bg-warning", "text-dark");
                timerBadge.classList.add("bg-success");
            }

            updateProgress();
            return;
        }

        timeLeft--;

        if (timerBadge) {
            timerBadge.textContent = timeLeft + " sec";
        }

        if (timeLeft <= 0) {
            clearInterval(interval);
            lockQuestion(card);
            updateProgress();
        }
    }, 1000);

    card.dataset.timerId = interval;
}

document.addEventListener("DOMContentLoaded", function () {
    let quizForm = document.getElementById("quizForm");
    let overallTimer = document.getElementById("overallTimer");
    let questionCards = document.querySelectorAll(".question-card, .quiz-card");

    if (quizForm && overallTimer && questionCards.length > 0) {
        let totalQuestions = questionCards.length;
        let totalTime = totalQuestions * 30;

        overallTimer.textContent = formatTime(totalTime);

        let overallInterval = setInterval(function () {
            totalTime--;
            overallTimer.textContent = formatTime(totalTime);

            if (totalTime <= 0) {
                clearInterval(overallInterval);
                alert("Overall quiz time is over. Quiz submitted.");
                quizForm.submit();
            }
        }, 1000);

        questionCards.forEach(function(card) {
            card.addEventListener("click", function() {
                startQuestionTimer(card);
            });

            let options = card.querySelectorAll(".question-option");
            options.forEach(function(option) {
                option.addEventListener("change", function() {
                    if (card.dataset.locked === "true") {
                        option.checked = false;
                        return;
                    }
                    updateProgress();
                });
            });
        });

        updateProgress();
    }
});