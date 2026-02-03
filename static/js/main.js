// Sign Language Generator - Enhanced JavaScript with Mobile Menu

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initMobileMenu();
    initAlerts();
    initForms();
    initAnimations();
    initAccessibility();
    initPerformance();
});

// Mobile Menu Toggle
function initMobileMenu() {
    const mobileMenuButton = document.getElementById('mobile-menu-button');
    const mobileMenu = document.getElementById('mobile-menu');
    const menuIcon = document.getElementById('menu-icon');
    
    console.log('Mobile menu elements:', { mobileMenuButton, mobileMenu, menuIcon }); // Debug log
    
    if (mobileMenuButton && mobileMenu) {
        mobileMenuButton.addEventListener('click', function(e) {
            e.preventDefault();
            e.stopPropagation();
            
            const isExpanded = mobileMenuButton.getAttribute('aria-expanded') === 'true';
            console.log('Menu button clicked, isExpanded:', isExpanded); // Debug log
            
            // Toggle menu visibility with animation
            if (mobileMenu.classList.contains('hidden')) {
                mobileMenu.classList.remove('hidden');
                mobileMenu.style.maxHeight = '0px';
                mobileMenu.style.opacity = '0';
                
                // Animate in
                setTimeout(() => {
                    mobileMenu.style.maxHeight = '400px';
                    mobileMenu.style.opacity = '1';
                }, 10);
            } else {
                // Animate out
                mobileMenu.style.maxHeight = '0px';
                mobileMenu.style.opacity = '0';
                
                setTimeout(() => {
                    mobileMenu.classList.add('hidden');
                }, 300);
            }
            
            // Update aria-expanded
            mobileMenuButton.setAttribute('aria-expanded', !isExpanded);
            
            // Toggle icon
            if (menuIcon) {
                if (isExpanded) {
                    menuIcon.classList.remove('fa-times');
                    menuIcon.classList.add('fa-bars');
                } else {
                    menuIcon.classList.remove('fa-bars');
                    menuIcon.classList.add('fa-times');
                }
            }
        });
        
        // Close mobile menu when clicking outside
        document.addEventListener('click', function(event) {
            if (!mobileMenuButton.contains(event.target) && !mobileMenu.contains(event.target)) {
                closeMobileMenu();
            }
        });
        
        // Close mobile menu on window resize
        window.addEventListener('resize', function() {
            if (window.innerWidth >= 768) { // md breakpoint
                closeMobileMenu();
            }
        });
        
        // Close mobile menu when clicking on menu links
        const menuLinks = mobileMenu.querySelectorAll('a, button');
        menuLinks.forEach(link => {
            link.addEventListener('click', function() {
                setTimeout(closeMobileMenu, 100); // Small delay for better UX
            });
        });
    } else {
        console.error('Mobile menu elements not found'); // Debug log
    }
    
    function closeMobileMenu() {
        if (mobileMenu && !mobileMenu.classList.contains('hidden')) {
            mobileMenu.style.maxHeight = '0px';
            mobileMenu.style.opacity = '0';
            
            setTimeout(() => {
                mobileMenu.classList.add('hidden');
            }, 300);
            
            mobileMenuButton.setAttribute('aria-expanded', 'false');
            
            if (menuIcon) {
                menuIcon.classList.add('fa-bars');
                menuIcon.classList.remove('fa-times');
            }
        }
    }
}

// Alert Management
function initAlerts() {
    const alerts = document.querySelectorAll('[role="alert"]');
    alerts.forEach(function(alert) {
        // Auto-dismiss success alerts after 5 seconds
        if (alert.classList.contains('bg-green-50') || alert.classList.contains('bg-success-50')) {
            setTimeout(function() {
                alert.style.opacity = '0';
                alert.style.transform = 'translateY(-20px)';
                setTimeout(() => alert.remove(), 300);
            }, 5000);
        }
        
        // Add close button functionality
        const closeButton = alert.querySelector('button');
        if (closeButton) {
            closeButton.addEventListener('click', function() {
                alert.style.opacity = '0';
                alert.style.transform = 'translateY(-20px)';
                setTimeout(() => alert.remove(), 300);
            });
        }
    });
}

// Enhanced Form Handling
function initForms() {
    const forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        // Loading states for form submissions
        form.addEventListener('submit', function(e) {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn && !submitBtn.disabled) {
                const originalText = submitBtn.innerHTML;
                submitBtn.innerHTML = `
                    <svg class="animate-spin -ml-1 mr-3 h-4 w-4 text-white inline" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24">
                        <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
                        <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                    </svg>
                    Processing...
                `;
                submitBtn.disabled = true;
                
                // Re-enable after 10 seconds as fallback
                setTimeout(() => {
                    submitBtn.innerHTML = originalText;
                    submitBtn.disabled = false;
                }, 10000);
            }
        });

        // Real-time validation feedback
        const inputs = form.querySelectorAll('input, textarea');
        inputs.forEach(function(input) {
            input.addEventListener('blur', function() {
                validateField(input);
            });
            
            input.addEventListener('input', function() {
                if (input.classList.contains('border-red-500')) {
                    validateField(input);
                }
            });
        });
    });
}

// Field Validation
function validateField(field) {
    const isValid = field.checkValidity();
    
    // Remove existing validation classes
    field.classList.remove('border-red-500', 'border-green-500', 'focus:ring-red-500', 'focus:ring-green-500');
    
    if (field.value.trim() !== '') {
        if (isValid) {
            field.classList.add('border-green-500', 'focus:ring-green-500');
        } else {
            field.classList.add('border-red-500', 'focus:ring-red-500');
        }
    }
}

// Smooth Animations
function initAnimations() {
    // Intersection Observer for fade-in animations
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
            if (entry.isIntersecting) {
                entry.target.style.opacity = '1';
                entry.target.style.transform = 'translateY(0)';
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    // Only observe elements that are specifically marked for animation
    const animateElements = document.querySelectorAll('.animate-on-scroll');
    animateElements.forEach(function(el, index) {
        el.style.opacity = '0';
        el.style.transform = 'translateY(30px)';
        el.style.transition = 'opacity 0.6s ease-out, transform 0.6s ease-out';
        
        setTimeout(() => {
            observer.observe(el);
        }, index * 100);
    });
}

// Accessibility Enhancements
function initAccessibility() {
    // Keyboard navigation for interactive elements
    const interactiveElements = document.querySelectorAll('[class*="hover:"], button, a');
    interactiveElements.forEach(function(element) {
        if (!element.hasAttribute('tabindex') && element.tagName !== 'A' && element.tagName !== 'BUTTON') {
            element.setAttribute('tabindex', '0');
        }
        
        element.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' || e.key === ' ') {
                if (element.tagName !== 'A' && element.tagName !== 'BUTTON') {
                    e.preventDefault();
                    element.click();
                }
            }
        });
    });

    // Focus management for forms
    const forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        const firstInput = form.querySelector('input, textarea');
        if (firstInput && (!document.activeElement || document.activeElement === document.body)) {
            firstInput.focus();
        }
    });

    // Skip link for screen readers
    if (!document.querySelector('.skip-link')) {
        const skipLink = document.createElement('a');
        skipLink.href = '#main-content';
        skipLink.className = 'sr-only focus:not-sr-only focus:absolute focus:top-4 focus:left-4 bg-blue-600 text-white px-4 py-2 rounded-lg z-50';
        skipLink.textContent = 'Skip to main content';
        document.body.insertBefore(skipLink, document.body.firstChild);
    }
}

// Performance Optimizations
function initPerformance() {
    // Lazy load images - only for images specifically marked for lazy loading
    const images = document.querySelectorAll('img[data-src]');
    const imageObserver = new IntersectionObserver(function(entries) {
        entries.forEach(function(entry) {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.removeAttribute('data-src');
                img.classList.add('opacity-100');
                img.classList.remove('opacity-0');
                imageObserver.unobserve(img);
            }
        });
    });

    images.forEach(function(img) {
        img.classList.add('opacity-0', 'transition-opacity', 'duration-300');
        imageObserver.observe(img);
    });

    // Preload critical resources - don't affect existing images
    const criticalImages = document.querySelectorAll('img[src*="sign"]:not([data-src])');
    criticalImages.forEach(function(img) {
        const link = document.createElement('link');
        link.rel = 'preload';
        link.as = 'image';
        link.href = img.src;
        document.head.appendChild(link);
    });
}

// Utility Functions
function showToast(message, type = 'info') {
    const toastColors = {
        info: 'bg-blue-50 border-blue-200 text-blue-800',
        success: 'bg-green-50 border-green-200 text-green-800',
        warning: 'bg-yellow-50 border-yellow-200 text-yellow-800',
        error: 'bg-red-50 border-red-200 text-red-800'
    };
    
    const toast = document.createElement('div');
    toast.className = `fixed top-4 right-4 z-50 ${toastColors[type]} border px-4 py-3 rounded-lg shadow-lg max-w-sm animate-fade-in-up`;
    toast.innerHTML = `
        <div class="flex items-center">
            <span>${message}</span>
            <button type="button" class="ml-4 text-current hover:text-opacity-75" onclick="this.parentElement.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        if (toast.parentNode) {
            toast.style.opacity = '0';
            toast.style.transform = 'translateX(100%)';
            setTimeout(() => toast.remove(), 300);
        }
    }, 5000);
}

function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            showToast('Copied to clipboard!', 'success');
        });
    } else {
        // Fallback for older browsers
        const textArea = document.createElement('textarea');
        textArea.value = text;
        textArea.className = 'sr-only';
        document.body.appendChild(textArea);
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
        showToast('Copied to clipboard!', 'success');
    }
}

// Enhanced Character Counter
function initCharacterCounter() {
    const textInputs = document.querySelectorAll('textarea[maxlength]');
    textInputs.forEach(function(input) {
        const maxLength = parseInt(input.getAttribute('maxlength'));
        const counter = document.createElement('div');
        counter.className = 'mt-2 flex justify-between items-center text-sm';
        
        function updateCounter() {
            const current = input.value.length;
            const remaining = maxLength - current;
            const percentage = (current / maxLength) * 100;
            
            counter.innerHTML = `
                <span class="text-gray-500">
                    <i class="fas fa-keyboard mr-1"></i>
                    ${current} / ${maxLength} characters
                </span>
                <div class="w-24 bg-gray-200 rounded-full h-1">
                    <div class="h-1 rounded-full transition-all duration-300 ${percentage > 80 ? 'bg-yellow-500' : percentage > 95 ? 'bg-red-500' : 'bg-blue-500'}" 
                         style="width: ${percentage}%"></div>
                </div>
            `;
            
            if (remaining < 50) {
                counter.classList.add('text-yellow-600');
            } else if (remaining < 10) {
                counter.classList.add('text-red-600');
            } else {
                counter.classList.remove('text-yellow-600', 'text-red-600');
            }
        }
        
        input.addEventListener('input', updateCounter);
        input.parentNode.appendChild(counter);
        updateCounter();
    });
}

// Initialize character counter when DOM is ready
document.addEventListener('DOMContentLoaded', initCharacterCounter);

// Smooth scrolling for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Dark mode toggle (future enhancement)
function toggleDarkMode() {
    document.documentElement.classList.toggle('dark');
    localStorage.setItem('darkMode', document.documentElement.classList.contains('dark'));
}

// Initialize dark mode from localStorage
if (localStorage.getItem('darkMode') === 'true') {
    document.documentElement.classList.add('dark');
}