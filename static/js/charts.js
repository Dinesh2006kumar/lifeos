document.addEventListener('DOMContentLoaded', () => {
    initThemedCharts();
});

function initThemedCharts() {
    // Read current theme variables from document styles
    const style = getComputedStyle(document.body);
    const primaryColor = style.getPropertyValue('--primary').trim() || '#3b82f6';
    const accentColor = style.getPropertyValue('--accent').trim() || '#60a5fa';
    const textMainColor = style.getPropertyValue('--text-main').trim() || '#f8fafc';
    const textMutedColor = style.getPropertyValue('--text-muted').trim() || '#94a3b8';
    const successColor = style.getPropertyValue('--success').trim() || '#10b981';
    const dangerColor = style.getPropertyValue('--danger').trim() || '#ef4444';
    const warningColor = style.getPropertyValue('--warning').trim() || '#f59e0b';
    const infoColor = style.getPropertyValue('--info').trim() || '#0ea5e9';
    
    const fontSettings = {
        family: "'Outfit', sans-serif",
        size: 12
    };

    const commonOptions = {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
            legend: {
                labels: {
                    color: textMainColor,
                    font: fontSettings
                }
            },
            tooltip: {
                backgroundColor: 'rgba(15, 23, 42, 0.85)',
                titleColor: '#fff',
                bodyColor: '#fff',
                borderColor: 'rgba(255, 255, 255, 0.1)',
                borderWidth: 1,
                cornerRadius: 8,
                titleFont: { family: "'Outfit', sans-serif", weight: 'bold' },
                bodyFont: { family: "'Outfit', sans-serif" }
            }
        },
        scales: {
            x: {
                grid: { color: 'rgba(255, 255, 255, 0.05)' },
                ticks: { color: textMutedColor, font: fontSettings }
            },
            y: {
                grid: { color: 'rgba(255, 255, 255, 0.05)' },
                ticks: { color: textMutedColor, font: fontSettings }
            }
        }
    };

    // Helper to generate gradients
    function getGradient(ctx, colorStart, colorEnd) {
        const gradient = ctx.createLinearGradient(0, 0, 0, 300);
        gradient.addColorStop(0, colorStart);
        gradient.addColorStop(1, colorEnd);
        return gradient;
    }

    // 1. Productivity Score Chart (Line)
    const prodCanvas = document.getElementById('productivity-chart');
    if (prodCanvas) {
        const ctx = prodCanvas.getContext('2d');
        const labels = JSON.parse(prodCanvas.dataset.labels || '[]');
        const values = JSON.parse(prodCanvas.dataset.values || '[]');
        
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Productivity Score',
                    data: values,
                    borderColor: primaryColor,
                    backgroundColor: getGradient(ctx, 'rgba(59, 130, 246, 0.25)', 'rgba(59, 130, 246, 0)'),
                    fill: true,
                    tension: 0.35,
                    borderWidth: 3,
                    pointBackgroundColor: primaryColor,
                    pointBorderColor: '#fff',
                    pointRadius: 4,
                    pointHoverRadius: 6
                }]
            },
            options: commonOptions
        });
    }

    // 2. Study Topics Distribution (Doughnut / PolarArea)
    const studyCanvas = document.getElementById('study-distribution-chart');
    if (studyCanvas) {
        const ctx = studyCanvas.getContext('2d');
        const labels = JSON.parse(studyCanvas.dataset.labels || '[]');
        const values = JSON.parse(studyCanvas.dataset.values || '[]');
        
        const colorsList = [primaryColor, successColor, infoColor, warningColor, dangerColor, accentColor, '#ec4899'];
        
        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: labels,
                datasets: [{
                    data: values,
                    backgroundColor: colorsList,
                    borderColor: 'rgba(255, 255, 255, 0.1)',
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: { color: textMainColor, font: fontSettings }
                    }
                }
            }
        });
    }

    // 3. Sleep Analysis (Line/Bar Chart)
    const sleepCanvas = document.getElementById('sleep-history-chart');
    if (sleepCanvas) {
        const ctx = sleepCanvas.getContext('2d');
        const labels = JSON.parse(sleepCanvas.dataset.labels || '[]');
        const values = JSON.parse(sleepCanvas.dataset.values || '[]');
        
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Sleep Hours',
                    data: values,
                    backgroundColor: getGradient(ctx, 'rgba(139, 92, 246, 0.7)', 'rgba(139, 92, 246, 0.2)'),
                    borderRadius: 6,
                    borderWidth: 0
                }]
            },
            options: commonOptions
        });
    }

    // 4. Water Intake Analysis (Bar)
    const waterCanvas = document.getElementById('water-history-chart');
    if (waterCanvas) {
        const ctx = waterCanvas.getContext('2d');
        const labels = JSON.parse(waterCanvas.dataset.labels || '[]');
        const values = JSON.parse(waterCanvas.dataset.values || '[]');
        
        new Chart(ctx, {
            type: 'line',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Water (Liters)',
                    data: values,
                    borderColor: infoColor,
                    backgroundColor: getGradient(ctx, 'rgba(14, 165, 233, 0.3)', 'rgba(14, 165, 233, 0.0)'),
                    fill: true,
                    tension: 0.2,
                    borderWidth: 2,
                    pointBackgroundColor: infoColor
                }]
            },
            options: commonOptions
        });
    }

    // 5. Steps Analysis (Bar)
    const stepsCanvas = document.getElementById('steps-history-chart');
    if (stepsCanvas) {
        const ctx = stepsCanvas.getContext('2d');
        const labels = JSON.parse(stepsCanvas.dataset.labels || '[]');
        const values = JSON.parse(stepsCanvas.dataset.values || '[]');
        
        new Chart(ctx, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Steps Count',
                    data: values,
                    backgroundColor: getGradient(ctx, 'rgba(16, 185, 129, 0.7)', 'rgba(16, 185, 129, 0.2)'),
                    borderRadius: 6,
                }]
            },
            options: commonOptions
        });
    }

    // 6. Habit Completion Distribution (Radar/Polar)
    const habitCanvas = document.getElementById('habit-radar-chart');
    if (habitCanvas) {
        const ctx = habitCanvas.getContext('2d');
        const labels = JSON.parse(habitCanvas.dataset.labels || '[]');
        const values = JSON.parse(habitCanvas.dataset.values || '[]');
        
        new Chart(ctx, {
            type: 'radar',
            data: {
                labels: labels,
                datasets: [{
                    label: 'Completion %',
                    data: values,
                    borderColor: successColor,
                    backgroundColor: 'rgba(16, 185, 129, 0.2)',
                    borderWidth: 2,
                    pointBackgroundColor: successColor
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    r: {
                        angleLines: { color: 'rgba(255, 255, 255, 0.05)' },
                        grid: { color: 'rgba(255, 255, 255, 0.05)' },
                        pointLabels: { color: textMutedColor, font: fontSettings },
                        ticks: { backdropColor: 'transparent', color: textMutedColor, font: fontSettings }
                    }
                },
                plugins: {
                    legend: {
                        labels: { color: textMainColor, font: fontSettings }
                    }
                }
            }
        });
    }
}
