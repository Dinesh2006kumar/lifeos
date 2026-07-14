// Browser Notification Dispatcher and scheduler
document.addEventListener('DOMContentLoaded', () => {
    initBrowserNotifications();
});

function initBrowserNotifications() {
    // 1. Request Permission if enabled in settings
    const enableNotificationsBtn = document.getElementById('enable-browser-notifications');
    
    if (enableNotificationsBtn) {
        enableNotificationsBtn.addEventListener('click', () => {
            requestNotificationPermission();
        });
    }

    // If already granted, run schedule checker
    if (Notification.permission === 'granted') {
        startNotificationScheduler();
    }
}

function requestNotificationPermission() {
    if (!('Notification' in window)) {
        console.warn('This browser does not support desktop notifications');
        return;
    }
    
    Notification.requestPermission().then((permission) => {
        if (permission === 'granted') {
            if (typeof showToast === 'function') {
                showToast('Web notifications successfully enabled!', 'success');
            }
            new Notification('LifeOS', {
                body: 'You will now receive alerts for upcoming schedule items.',
                icon: '/static/uploads/default_avatar.png'
            });
            startNotificationScheduler();
        } else {
            if (typeof showToast === 'function') {
                showToast('Notification permission denied.', 'warning');
            }
        }
    });
}

function startNotificationScheduler() {
    // Poll the DOM or server every 60 seconds to check for items
    // For simplicity, we scan the schedule list elements loaded on the current page.
    setInterval(checkUpcomingSchedules, 60000);
    // Also run once immediately
    checkUpcomingSchedules();
}

// Keep track of sent notifications to avoid duplicate triggers
const triggeredAlerts = new Set();

function checkUpcomingSchedules() {
    // Find all schedule items on the dashboard/schedule page
    const scheduleItems = document.querySelectorAll('.schedule-item-row');
    if (!scheduleItems.length) return;
    
    const now = new Date();
    const currentHour = now.getHours();
    const currentMin = now.getMinutes();
    
    scheduleItems.forEach(item => {
        const timeStr = item.dataset.time; // e.g. "07:00 AM" or "07:30 PM"
        const taskName = item.dataset.name;
        const itemId = item.dataset.id;
        
        if (!timeStr || !taskName || triggeredAlerts.has(itemId)) return;
        
        const parsedTime = parseTimeString(timeStr);
        if (!parsedTime) return;
        
        // Check if task is within the current minute
        if (parsedTime.hours === currentHour && parsedTime.minutes === currentMin) {
            triggeredAlerts.add(itemId);
            triggerNativeNotification(taskName, timeStr);
        }
    });
}

function parseTimeString(timeStr) {
    // Input format: "07:00 AM" or "07:30 PM"
    const match = timeStr.match(/^(\d+):(\d+)\s*(AM|PM)$/i);
    if (!match) return null;
    
    let hours = parseInt(match[1]);
    const minutes = parseInt(match[2]);
    const ampm = match[3].toUpperCase();
    
    if (ampm === 'PM' && hours < 12) hours += 12;
    if (ampm === 'AM' && hours === 12) hours = 0;
    
    return { hours, minutes };
}

function triggerNativeNotification(taskName, timeStr) {
    if (Notification.permission === 'granted') {
        new Notification('LifeOS Daily Schedule Alert', {
            body: `Starting now: "${taskName}" scheduled at ${timeStr}`,
            icon: '/static/uploads/default_avatar.png'
        });
        
        if (typeof showToast === 'function') {
            showToast(`Schedule Alert: ${taskName} starting now!`, 'info');
        }
    }
}
