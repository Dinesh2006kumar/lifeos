document.addEventListener('DOMContentLoaded', () => {
    // 1. Live Clock
    initLiveClock();
    
    // 2. Sidebar Toggle
    initSidebarToggle();
    
    // 3. Quotes & Weather Loader
    loadQuoteAndWeather();
    
    // 4. Quick Toggles for items
    initQuickToggles();
});

function initLiveClock() {
    const clockEl = document.getElementById('live-clock');
    if (!clockEl) return;
    
    function updateClock() {
        const now = new Date();
        const options = { 
            hour: '2-digit', 
            minute: '2-digit', 
            second: '2-digit', 
            hour12: true 
        };
        clockEl.innerHTML = `<i class="fa-regular fa-clock"></i> ${now.toLocaleTimeString('en-US', options)}`;
    }
    
    updateClock();
    setInterval(updateClock, 1000);
}

function initSidebarToggle() {
    const toggleBtn = document.getElementById('sidebar-toggle-btn');
    const sidebar = document.querySelector('.sidebar');
    
    if (toggleBtn && sidebar) {
        toggleBtn.addEventListener('click', () => {
            sidebar.classList.toggle('open');
        });
        
        // Close sidebar when clicking outside on mobile
        document.addEventListener('click', (e) => {
            if (window.innerWidth <= 768) {
                if (!sidebar.contains(e.target) && !toggleBtn.contains(e.target) && sidebar.classList.contains('open')) {
                    sidebar.classList.remove('open');
                }
            }
        });
    }
}

async function loadQuoteAndWeather() {
    const quoteText = document.getElementById('quote-text');
    const quoteAuthor = document.getElementById('quote-author');
    const weatherTemp = document.getElementById('weather-temp');
    const weatherDesc = document.getElementById('weather-desc');
    const weatherIcon = document.getElementById('weather-icon');
    
    if (quoteText && quoteAuthor) {
        try {
            const res = await fetch('/api/quote');
            if (res.ok) {
                const data = await res.json();
                quoteText.textContent = `"${data.text}"`;
                quoteAuthor.textContent = `- ${data.author}`;
            }
        } catch (e) {
            console.error('Failed to load quote', e);
        }
    }
    
    if (weatherTemp && weatherDesc && weatherIcon) {
        try {
            const res = await fetch('/api/weather');
            if (res.ok) {
                const data = await res.json();
                weatherTemp.textContent = `${data.temp}°C`;
                weatherDesc.textContent = data.desc;
                // Update icon class
                weatherIcon.className = `fa-solid ${data.icon}`;
            }
        } catch (e) {
            console.error('Failed to load weather', e);
        }
    }
}

function initQuickToggles() {
    // 1. Task Toggle Handler
    document.querySelectorAll('.task-check-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const taskId = btn.dataset.id;
            try {
                const res = await fetch(`/api/quick_task_toggle/${taskId}`, { method: 'POST' });
                if (res.ok) {
                    const data = await res.json();
                    btn.classList.toggle('checked');
                    const titleSpan = btn.nextElementSibling;
                    if (titleSpan) {
                        titleSpan.classList.toggle('completed');
                    }
                    showToast(data.points_added > 0 ? `Task Completed! +${data.points_added} XP` : 'Task marked pending.', 'success');
                    updateXPBadges(data.xp, data.level);
                }
            } catch (e) {
                console.error(e);
            }
        });
    });

    // 2. Schedule Toggle Handler
    document.querySelectorAll('.schedule-check-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const itemId = btn.dataset.id;
            try {
                const res = await fetch(`/api/quick_schedule_toggle/${itemId}`, { method: 'POST' });
                if (res.ok) {
                    const data = await res.json();
                    btn.classList.toggle('checked');
                    const titleSpan = btn.nextElementSibling;
                    if (titleSpan) {
                        titleSpan.classList.toggle('completed');
                    }
                    showToast(data.completed ? 'Schedule Task Completed! +10 XP' : 'Schedule marked pending.', 'success');
                    updateXPBadges(data.xp, data.level);
                }
            } catch (e) {
                console.error(e);
            }
        });
    });

    // 3. Habit Toggle Handler
    document.querySelectorAll('.habit-check-btn').forEach(btn => {
        btn.addEventListener('click', async () => {
            const habitId = btn.dataset.id;
            try {
                const res = await fetch(`/api/quick_habit_toggle/${habitId}`, { method: 'POST' });
                if (res.ok) {
                    const data = await res.json();
                    btn.classList.toggle('checked');
                    const streakBadge = document.querySelector(`.streak-badge-${habitId}`);
                    if (streakBadge) {
                        streakBadge.innerHTML = `<i class="fa-solid fa-fire text-amber-500"></i> ${data.streak}`;
                    }
                    showToast(data.completed ? `Habit Checked! +${data.points_added} XP` : 'Habit unchecked.', 'success');
                    updateXPBadges(data.xp, data.level);
                }
            } catch (e) {
                console.error(e);
            }
        });
    });

    // 4. Quick Water Intake Logger
    const addWaterBtn = document.getElementById('quick-add-water');
    if (addWaterBtn) {
        addWaterBtn.addEventListener('click', async () => {
            try {
                const res = await fetch('/api/quick_health_update', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ field: 'water_intake', value: 0.25 })
                });
                if (res.ok) {
                    const data = await res.json();
                    const valEl = document.getElementById('dashboard-water-value');
                    if (valEl) {
                        valEl.textContent = `${data.value}L`;
                    }
                    showToast('Logged 250ml Water! +5 XP', 'info');
                    updateXPBadges(data.xp, null);
                }
            } catch (e) {
                console.error(e);
            }
        });
    }

    // 5. Quick Task Creator on Dashboard
    const quickTaskInput = document.getElementById('quick-task-title');
    const quickTaskBtn = document.getElementById('quick-task-add-btn');
    const dashboardTaskList = document.getElementById('dashboard-task-list');

    if (quickTaskBtn && quickTaskInput && dashboardTaskList) {
        const createTask = async () => {
            const title = quickTaskInput.value.trim();
            if (!title) return;
            try {
                const res = await fetch('/api/quick_task_add', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ title })
                });
                if (res.ok) {
                    const task = await res.json();
                    quickTaskInput.value = '';
                    
                    // Prepend new task element to dashboard tasks list
                    const li = document.createElement('div');
                    li.className = 'list-item';
                    li.innerHTML = `
                        <div class="item-left">
                            <button class="item-check-btn task-check-btn" data-id="${task.id}">
                                <i class="fa-solid fa-check"></i>
                            </button>
                            <span class="item-title">${task.title}</span>
                        </div>
                        <span class="badge badge-priority-Medium">Medium</span>
                    `;
                    dashboardTaskList.prepend(li);
                    
                    // Bind listener to newly created check button
                    const btn = li.querySelector('.task-check-btn');
                    btn.addEventListener('click', async () => {
                        try {
                            const toggleRes = await fetch(`/api/quick_task_toggle/${task.id}`, { method: 'POST' });
                            if (toggleRes.ok) {
                                const toggleData = await toggleRes.json();
                                btn.classList.toggle('checked');
                                li.querySelector('.item-title').classList.toggle('completed');
                                showToast(toggleData.points_added > 0 ? `Task Completed! +${toggleData.points_added} XP` : 'Task marked pending.', 'success');
                                updateXPBadges(toggleData.xp, toggleData.level);
                            }
                        } catch (err) {
                            console.error(err);
                        }
                    });
                    
                    showToast('Quick Task created!', 'success');
                }
            } catch (e) {
                console.error(e);
            }
        };

        quickTaskBtn.addEventListener('click', createTask);
        quickTaskInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter') createTask();
        });
    }
}

function updateXPBadges(xp, level) {
    const xpBadges = document.querySelectorAll('.xp-badge-val');
    xpBadges.forEach(el => {
        el.textContent = `${xp} XP`;
    });
    
    if (level) {
        const lvlBadges = document.querySelectorAll('.level-badge-val');
        lvlBadges.forEach(el => {
            el.textContent = `Lvl ${level}`;
        });
    }
}

function showToast(message, type = 'info') {
    const container = document.getElementById('toast-alerts-container');
    if (!container) return;
    
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    
    let icon = 'fa-info-circle';
    if (type === 'success') icon = 'fa-check-circle';
    if (type === 'danger') icon = 'fa-exclamation-triangle';
    if (type === 'warning') icon = 'fa-exclamation-circle';
    
    alert.innerHTML = `<i class="fa-solid ${icon}"></i> <span>${message}</span>`;
    container.appendChild(alert);
    
    // Auto remove after 3.5s
    setTimeout(() => {
        alert.style.opacity = '0';
        alert.style.transform = 'translateY(-20px)';
        alert.style.transition = 'all 0.3s ease';
        setTimeout(() => alert.remove(), 300);
    }, 3500);
}
