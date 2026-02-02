// Sign Language Generator JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Add loading indicator for form submissions
    const forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        form.addEventListener('submit', function() {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.innerHTML = '<span class="spinner-border spinner-border-sm" role="status"></span> Processing...';
                submitBtn.disabled = true;
            }
        });
    });

    // Character counter for text input
    const textInput = document.getElementById('text_input');
    if (textInput) {
        const maxLength = 500; // Set reasonable limit
        const counter = document.createElement('small');
        counter.className = 'form-text text-muted';
        counter.id = 'char-counter';
        textInput.parentNode.appendChild(counter);

        function updateCounter() {
            const remaining = maxLength - textInput.value.length;
            counter.textContent = `${textInput.value.length}/${maxLength} characters`;
            
            if (remaining < 50) {
                counter.className = 'form-text text-warning';
            } else if (remaining < 0) {
                counter.className = 'form-text text-danger';
            } else {
                counter.className = 'form-text text-muted';
            }
        }

        textInput.addEventListener('input', updateCounter);
        textInput.setAttribute('maxlength', maxLength);
        updateCounter();
    }
});