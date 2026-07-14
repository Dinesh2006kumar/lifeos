// Pomodoro and Focus Mode Timer
document.addEventListener('DOMContentLoaded', () => {
    initPomodoroTimer();
});

function initPomodoroTimer() {
    const timerDisplay = document.getElementById('pomodoro-timer');
    const startBtn = document.getElementById('pomodoro-start');
    const pauseBtn = document.getElementById('pomodoro-pause');
    const resetBtn = document.getElementById('pomodoro-reset');
    const typeLabel = document.getElementById('pomodoro-type');
    const focusToggle = document.getElementById('focus-mode-toggle');
    
    if (!timerDisplay) return;

    let timerInterval = null;
    let secondsRemaining = 25 * 60; // Default 25 minutes
    let isTimerRunning = false;
    let isBreak = false;

    function updateDisplay() {
        const minutes = Math.floor(secondsRemaining / 60);
        const seconds = secondsRemaining % 60;
        timerDisplay.textContent = `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
    }

    function playBeep() {
        try {
            const audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            const oscillator = audioCtx.createOscillator();
            const gainNode = audioCtx.createGain();
            
            oscillator.type = 'sine';
            oscillator.frequency.setValueAtTime(660, audioCtx.currentTime); // E5 note
            oscillator.connect(gainNode);
            gainNode.connect(audioCtx.destination);
            
            gainNode.gain.setValueAtTime(0.3, audioCtx.currentTime);
            gainNode.gain.exponentialRampToValueAtTime(0.01, audioCtx.currentTime + 0.8);
            
            oscillator.start();
            oscillator.stop(audioCtx.currentTime + 0.8);
        } catch (e) {
            console.error("Web Audio API failed or blocked", e);
        }
    }

    function handleTimerEnd() {
        clearInterval(timerInterval);
        isTimerRunning = false;
        playBeep();
        
        if (!isBreak) {
            // Completed 25 mins Focus
            if (typeof showToast === 'function') {
                showToast('Focus session complete! Time for a 5-minute break.', 'success');
            }
            isBreak = true;
            typeLabel.textContent = 'Break Mode';
            secondsRemaining = 5 * 60; // 5 mins break
        } else {
            // Completed 5 mins Break
            if (typeof showToast === 'function') {
                showToast('Break over! Back to work.', 'info');
            }
            isBreak = false;
            typeLabel.textContent = 'Focus Mode';
            secondsRemaining = 25 * 60; // 25 mins focus
        }
        
        updateDisplay();
        
        // Show start button
        startBtn.style.display = 'inline-flex';
        pauseBtn.style.display = 'none';
    }

    startBtn.addEventListener('click', () => {
        if (isTimerRunning) return;
        isTimerRunning = true;
        
        startBtn.style.display = 'none';
        pauseBtn.style.display = 'inline-flex';
        
        timerInterval = setInterval(() => {
            secondsRemaining--;
            updateDisplay();
            
            if (secondsRemaining <= 0) {
                handleTimerEnd();
            }
        }, 1000);
    });

    pauseBtn.addEventListener('click', () => {
        clearInterval(timerInterval);
        isTimerRunning = false;
        startBtn.style.display = 'inline-flex';
        pauseBtn.style.display = 'none';
    });

    resetBtn.addEventListener('click', () => {
        clearInterval(timerInterval);
        isTimerRunning = false;
        isBreak = false;
        typeLabel.textContent = 'Focus Mode';
        secondsRemaining = 25 * 60;
        updateDisplay();
        startBtn.style.display = 'inline-flex';
        pauseBtn.style.display = 'none';
    });

    // Initialize display state
    updateDisplay();
    pauseBtn.style.display = 'none';

    // Focus Mode Toggle (Hides sidebar and top bar for ultimate zen mode)
    if (focusToggle) {
        focusToggle.addEventListener('click', () => {
            const body = document.body;
            body.classList.toggle('zen-focus-active');
            
            // Inject focus styles if not already present
            let styleTag = document.getElementById('zen-focus-styles');
            if (!styleTag) {
                styleTag = document.createElement('style');
                styleTag.id = 'zen-focus-styles';
                styleTag.innerHTML = `
                    body.zen-focus-active .sidebar,
                    body.zen-focus-active .top-navbar {
                        display: none !important;
                    }
                    body.zen-focus-active .main-wrapper {
                        margin-left: 0 !important;
                    }
                    body.zen-focus-active .content-body {
                        padding: 20px !important;
                    }
                    .zen-indicator {
                        display: none;
                        position: fixed;
                        top: 20px;
                        right: 20px;
                        z-index: 2000;
                    }
                    body.zen-focus-active .zen-indicator {
                        display: block;
                    }
                `;
                document.head.appendChild(styleTag);
            }

            // Create zen indicator if not present
            let indicator = document.getElementById('zen-exit-btn');
            if (!indicator) {
                indicator = document.createElement('button');
                indicator.id = 'zen-exit-btn';
                indicator.className = 'btn-gradient zen-indicator';
                indicator.innerHTML = '<i class="fa-solid fa-expand"></i> Exit Focus Mode';
                indicator.addEventListener('click', () => {
                    body.classList.remove('zen-focus-active');
                });
                document.body.appendChild(indicator);
            }
        });
    }
}
