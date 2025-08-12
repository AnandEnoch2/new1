// Heart Disease Prediction App JavaScript

// Initialize tooltips
document.addEventListener('DOMContentLoaded', function() {
    // Initialize Bootstrap tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Add fade-in animation to main content
    const mainContent = document.querySelector('main');
    if (mainContent) {
        mainContent.classList.add('fade-in');
    }
    
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
});

// Utility functions
function showLoading(element, originalText) {
    element.disabled = true;
    element.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
    element.originalText = originalText;
}

function hideLoading(element) {
    element.disabled = false;
    element.innerHTML = element.originalText || 'Submit';
}

function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container') || createToastContainer();
    
    const toastId = 'toast-' + Date.now();
    const toastHTML = `
        <div id="${toastId}" class="toast" role="alert" aria-live="assertive" aria-atomic="true">
            <div class="toast-header">
                <i class="fas fa-${getToastIcon(type)} me-2 text-${type}"></i>
                <strong class="me-auto">Notification</strong>
                <button type="button" class="btn-close" data-bs-dismiss="toast"></button>
            </div>
            <div class="toast-body">
                ${message}
            </div>
        </div>
    `;
    
    toastContainer.insertAdjacentHTML('beforeend', toastHTML);
    
    const toastElement = document.getElementById(toastId);
    const toast = new bootstrap.Toast(toastElement);
    toast.show();
    
    // Remove toast element after it's hidden
    toastElement.addEventListener('hidden.bs.toast', function() {
        toastElement.remove();
    });
}

function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    container.style.zIndex = '11';
    document.body.appendChild(container);
    return container;
}

function getToastIcon(type) {
    const icons = {
        'success': 'check-circle',
        'error': 'exclamation-triangle',
        'warning': 'exclamation-triangle',
        'info': 'info-circle',
        'danger': 'exclamation-triangle'
    };
    return icons[type] || 'info-circle';
}

// Form validation helpers
function validateRequired(form) {
    const requiredFields = form.querySelectorAll('[required]');
    let isValid = true;
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            field.classList.add('is-invalid');
            isValid = false;
        } else {
            field.classList.remove('is-invalid');
        }
    });
    
    return isValid;
}

function validateNumericRange(input, min, max) {
    const value = parseFloat(input.value);
    if (isNaN(value) || value < min || value > max) {
        input.classList.add('is-invalid');
        return false;
    }
    input.classList.remove('is-invalid');
    return true;
}

// Patient form validation
if (document.getElementById('patient-form')) {
    document.getElementById('patient-form').addEventListener('submit', function(e) {
        if (!validateRequired(this)) {
            e.preventDefault();
            showToast('Please fill in all required fields', 'error');
        }
    });
}

// Prediction form enhancements
if (document.getElementById('prediction-form')) {
    const form = document.getElementById('prediction-form');
    
    // Add form validation
    form.addEventListener('submit', function(e) {
        if (!validateRequired(this)) {
            e.preventDefault();
            showToast('Please fill in all required fields', 'error');
            return;
        }
        
        // Validate numeric ranges
        const numericFields = [
            { field: 'age', min: 1, max: 120 },
            { field: 'resting_bp_systolic', min: 80, max: 250 },
            { field: 'cholesterol', min: 100, max: 600 },
            { field: 'max_hr', min: 60, max: 220 },
            { field: 'oldpeak', min: 0, max: 10 }
        ];
        
        let isValid = true;
        numericFields.forEach(({ field, min, max }) => {
            const input = form.querySelector(`[name="${field}"]`);
            if (input && !validateNumericRange(input, min, max)) {
                isValid = false;
            }
        });
        
        if (!isValid) {
            e.preventDefault();
            showToast('Please check the numeric values in the form', 'error');
        }
    });
    
    // Add real-time validation feedback
    const numericInputs = form.querySelectorAll('input[type="number"]');
    numericInputs.forEach(input => {
        input.addEventListener('blur', function() {
            const min = parseFloat(this.getAttribute('min'));
            const max = parseFloat(this.getAttribute('max'));
            if (min !== null && max !== null) {
                validateNumericRange(this, min, max);
            }
        });
    });
}

// BMI Calculator (if height and weight are available)
function calculateBMI(weight, height) {
    // height in cm, weight in kg
    const heightM = height / 100;
    return weight / (heightM * heightM);
}

function getBMICategory(bmi) {
    if (bmi < 18.5) return 'Underweight';
    if (bmi < 25) return 'Normal weight';
    if (bmi < 30) return 'Overweight';
    return 'Obese';
}

// Add BMI calculation to forms with height and weight
document.addEventListener('DOMContentLoaded', function() {
    const weightInput = document.querySelector('input[name="weight"]');
    const heightInput = document.querySelector('input[name="height"]');
    
    if (weightInput && heightInput) {
        const bmiDisplay = document.createElement('div');
        bmiDisplay.className = 'mt-2 text-muted';
        bmiDisplay.id = 'bmi-display';
        
        // Insert after weight input
        weightInput.parentNode.appendChild(bmiDisplay);
        
        function updateBMI() {
            const weight = parseFloat(weightInput.value);
            const height = parseFloat(heightInput.value);
            
            if (weight && height) {
                const bmi = calculateBMI(weight, height);
                const category = getBMICategory(bmi);
                bmiDisplay.innerHTML = `<small>BMI: ${bmi.toFixed(1)} (${category})</small>`;
            } else {
                bmiDisplay.innerHTML = '';
            }
        }
        
        weightInput.addEventListener('input', updateBMI);
        heightInput.addEventListener('input', updateBMI);
        
        // Initial calculation
        updateBMI();
    }
});

// Tab navigation helpers
function nextTab(currentTabId) {
    const tabs = ['demographics', 'symptoms', 'vitals', 'laboratory', 'cardiac'];
    const currentIndex = tabs.indexOf(currentTabId);
    
    if (currentIndex < tabs.length - 1) {
        const nextTabId = tabs[currentIndex + 1];
        const nextTab = new bootstrap.Tab(document.getElementById(nextTabId + '-tab'));
        nextTab.show();
    }
}

function prevTab(currentTabId) {
    const tabs = ['demographics', 'symptoms', 'vitals', 'laboratory', 'cardiac'];
    const currentIndex = tabs.indexOf(currentTabId);
    
    if (currentIndex > 0) {
        const prevTabId = tabs[currentIndex - 1];
        const prevTab = new bootstrap.Tab(document.getElementById(prevTabId + '-tab'));
        prevTab.show();
    }
}

// Add tab navigation buttons if tabs exist
document.addEventListener('DOMContentLoaded', function() {
    const tabPanes = document.querySelectorAll('.tab-pane');
    
    tabPanes.forEach((pane, index) => {
        const buttonsDiv = document.createElement('div');
        buttonsDiv.className = 'd-flex justify-content-between mt-3';
        
        // Previous button (except for first tab)
        if (index > 0) {
            const prevBtn = document.createElement('button');
            prevBtn.type = 'button';
            prevBtn.className = 'btn btn-outline-secondary';
            prevBtn.innerHTML = '<i class="fas fa-arrow-left"></i> Previous';
            prevBtn.onclick = () => prevTab(pane.id);
            buttonsDiv.appendChild(prevBtn);
        } else {
            buttonsDiv.appendChild(document.createElement('div')); // Spacer
        }
        
        // Next button (except for last tab)
        if (index < tabPanes.length - 1) {
            const nextBtn = document.createElement('button');
            nextBtn.type = 'button';
            nextBtn.className = 'btn btn-primary';
            nextBtn.innerHTML = 'Next <i class="fas fa-arrow-right"></i>';
            nextBtn.onclick = () => nextTab(pane.id);
            buttonsDiv.appendChild(nextBtn);
        }
        
        pane.appendChild(buttonsDiv);
    });
});

// Export functions for global access
window.HeartDiseaseApp = {
    showToast,
    showLoading,
    hideLoading,
    validateRequired,
    validateNumericRange,
    calculateBMI,
    getBMICategory,
    nextTab,
    prevTab
};