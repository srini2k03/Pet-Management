// Main JavaScript functionality

document.addEventListener('DOMContentLoaded', function() {
    // Initialize confirmation modal functionality
    initConfirmationModal();
    
    // Initialize flash message auto-hide
    initFlashMessages();
});

// Confirmation Modal
function initConfirmationModal() {
    const modal = document.getElementById('confirmationModal');
    if (!modal) return;
    
    const closeBtn = modal.querySelector('.close');
    const cancelBtn = document.getElementById('modalCancel');
    const modalMessage = document.getElementById('modalMessage');
    const modalYesBtn = document.getElementById('modalYes');
    
    // Close modal when clicking X
    closeBtn.addEventListener('click', function() {
        modal.style.display = 'none';
    });
    
    // Close modal when clicking Cancel
    cancelBtn.addEventListener('click', function() {
        modal.style.display = 'none';
    });
    
    // Close modal when clicking outside
    window.addEventListener('click', function(event) {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });
    
    // Function to show confirmation modal
    window.showConfirmation = function(message, onConfirm) {
        modalMessage.textContent = message;
        modal.style.display = 'block';
        
        // Remove previous event listener if exists
        const newYesBtn = modalYesBtn.cloneNode(true);
        modalYesBtn.parentNode.replaceChild(newYesBtn, modalYesBtn);
        
        // Add new event listener
        newYesBtn.addEventListener('click', function() {
            modal.style.display = 'none';
            if (typeof onConfirm === 'function') {
                onConfirm();
            }
        });
    };
}

// Flash Messages
function initFlashMessages() {
    const flashMessages = document.querySelectorAll('.flash-message');
    
    flashMessages.forEach(function(message) {
        // Auto-hide flash messages after 5 seconds
        setTimeout(function() {
            message.style.opacity = '0';
            setTimeout(function() {
                message.style.display = 'none';
            }, 500);
        }, 5000);
    });
}

// Format date as YYYY-MM-DD
function formatDate(date) {
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

// Format time from 24h to 12h format
function formatTime(time24h) {
    if (!time24h) return '';
    
    const [hours, minutes] = time24h.split(':');
    const hour = parseInt(hours, 10);
    const period = hour >= 12 ? 'PM' : 'AM';
    const hour12 = hour % 12 || 12;
    
    return `${hour12}:${minutes} ${period}`;
}

// Calculate duration between two times in minutes
function calculateDuration(startTime, endTime) {
    if (!startTime || !endTime) return 0;
    
    const [startHours, startMinutes] = startTime.split(':').map(Number);
    const [endHours, endMinutes] = endTime.split(':').map(Number);
    
    const startTotalMinutes = startHours * 60 + startMinutes;
    const endTotalMinutes = endHours * 60 + endMinutes;
    
    // Handle case where end time is on the next day
    if (endTotalMinutes < startTotalMinutes) {
        return (24 * 60 - startTotalMinutes) + endTotalMinutes;
    }
    
    return endTotalMinutes - startTotalMinutes;
}

// Weather-based rescheduling
function checkWeatherForActivities() {
    // This function would be called when weather data is updated
    // It would check outdoor activities against current weather conditions
    // and suggest rescheduling if needed
    
    // Example implementation:
    const weatherCondition = document.getElementById('weatherCondition');
    const weatherTemp = document.getElementById('weatherTemp');
    
    if (!weatherCondition || !weatherTemp) return;
    
    const condition = weatherCondition.dataset.condition;
    const temp = parseFloat(weatherTemp.dataset.temp);
    
    const outdoorActivities = document.querySelectorAll('[data-activity-type="outdoor"]');
    
    if (condition === 'Rain' || condition === 'Snow' || temp < 5) {
        outdoorActivities.forEach(activity => {
            activity.classList.add('weather-warning');
            
            // Add reschedule button if not already present
            if (!activity.querySelector('.reschedule-btn')) {
                const rescheduleBtn = document.createElement('button');
                rescheduleBtn.className = 'button reschedule-btn';
                rescheduleBtn.textContent = 'Reschedule';
                rescheduleBtn.addEventListener('click', function(e) {
                    e.stopPropagation(); // Prevent event bubbling
                    const activityId = activity.dataset.activityId;
                    // Open reschedule form or modal
                    // This would be implemented based on the application's UI
                });
                activity.appendChild(rescheduleBtn);
            }
        });
    } else {
        // Remove weather warnings if weather is good
        outdoorActivities.forEach(activity => {
            activity.classList.remove('weather-warning');
            const rescheduleBtn = activity.querySelector('.reschedule-btn');
            if (rescheduleBtn) {
                rescheduleBtn.remove();
            }
        });
    }
}