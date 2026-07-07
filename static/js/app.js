/**
 * CardioInsight Frontend Application Logic
 */

document.addEventListener('DOMContentLoaded', () => {
    
    // ============================================================
    // DOM Elements
    // ============================================================
    const navbar = document.getElementById('navbar');
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const mobileMenu = document.getElementById('mobile-menu');
    const form = document.getElementById('prediction-form');
    const submitBtn = document.getElementById('submit-btn');
    const resultsPlaceholder = document.getElementById('results-placeholder');
    const resultsLoading = document.getElementById('results-loading');
    const resultsContainer = document.getElementById('results-container');
    const riskBadge = document.getElementById('risk-badge');
    const classLabel = document.getElementById('class-label');
    const probText = document.getElementById('prob-text');
    const probValue = document.getElementById('prob-value');
    const resetBtn = document.getElementById('reset-btn');
    
    let probabilityChartInstance = null;

    // ============================================================
    // UI Interactions
    // ============================================================

    // Navbar scroll effect
    window.addEventListener('scroll', () => {
        if (window.scrollY > 20) {
            navbar.classList.add('shadow-premium', 'bg-white/95');
            navbar.classList.remove('bg-primary/90');
        } else {
            navbar.classList.remove('shadow-premium', 'bg-white/95');
            navbar.classList.add('bg-primary/90');
        }
        revealOnScroll();
    });

    // Mobile menu toggle
    mobileMenuBtn.addEventListener('click', () => {
        mobileMenu.classList.toggle('hidden');
    });

    // Close mobile menu on link click
    document.querySelectorAll('#mobile-menu a').forEach(link => {
        link.addEventListener('click', () => {
            mobileMenu.classList.add('hidden');
        });
    });

    // Scroll reveal animation
    function revealOnScroll() {
        const reveals = document.querySelectorAll('.reveal');
        const windowHeight = window.innerHeight;
        const elementVisible = 100;

        reveals.forEach(reveal => {
            const elementTop = reveal.getBoundingClientRect().top;
            if (elementTop < windowHeight - elementVisible) {
                reveal.classList.add('active');
            }
        });
    }
    
    // Trigger once on load
    revealOnScroll();

    // FAQ Accordion
    document.querySelectorAll('.faq-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const content = btn.nextElementSibling;
            const isExpanded = btn.getAttribute('aria-expanded') === 'true';
            
            // Close all others
            document.querySelectorAll('.faq-btn').forEach(otherBtn => {
                otherBtn.setAttribute('aria-expanded', 'false');
                otherBtn.nextElementSibling.classList.add('hidden');
            });
            
            // Toggle current
            if (!isExpanded) {
                btn.setAttribute('aria-expanded', 'true');
                content.classList.remove('hidden');
            }
        });
    });

    // Reset button
    if (resetBtn) {
        resetBtn.addEventListener('click', () => {
            form.reset();
            showState('placeholder');
            // Scroll to form top smoothly
            document.getElementById('prediction').scrollIntoView({ behavior: 'smooth' });
        });
    }

    // ============================================================
    // Form Validation & Submission
    // ============================================================

    if (form) {
        // Clear validation styles on input
        form.querySelectorAll('input, select').forEach(element => {
            element.addEventListener('input', function() {
                this.classList.remove('invalid');
                const errorMsg = this.parentElement.querySelector('.error-msg');
                if (errorMsg) errorMsg.classList.add('hidden');
            });
        });

        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            // Basic client-side validation
            let isValid = true;
            const formData = {};
            
            form.querySelectorAll('input, select').forEach(element => {
                if (element.hasAttribute('required') && !element.value) {
                    isValid = false;
                    markInvalid(element);
                } else if (element.type === 'number') {
                    const val = parseFloat(element.value);
                    const min = parseFloat(element.getAttribute('min'));
                    const max = parseFloat(element.getAttribute('max'));
                    
                    if (isNaN(val) || (min !== null && val < min) || (max !== null && val > max)) {
                        isValid = false;
                        markInvalid(element, `Value must be between ${min} and ${max}`);
                    } else {
                        formData[element.id] = val;
                    }
                } else {
                    formData[element.id] = element.value;
                }
            });

            if (!isValid) return;

            // Submit data
            try {
                showState('loading');
                
                const response = await fetch('/api/predict', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(formData)
                });
                
                const data = await response.json();
                
                if (!response.ok) {
                    throw new Error(data.error || 'Failed to generate prediction');
                }
                
                // Simulate slightly longer processing for UX (makes the app feel like it's "working")
                setTimeout(() => {
                    renderResults(data);
                    showState('result');
                }, 800);
                
            } catch (error) {
                console.error("Prediction error:", error);
                alert("Error: " + error.message);
                showState('placeholder');
            }
        });
    }

    function markInvalid(element, msg = "Required field") {
        element.classList.add('invalid');
        const errorMsg = element.parentElement.querySelector('.error-msg');
        if (errorMsg) {
            errorMsg.textContent = msg;
            errorMsg.classList.remove('hidden');
        }
    }

    function showState(state) {
        resultsPlaceholder.classList.add('hidden');
        resultsLoading.classList.add('hidden');
        resultsContainer.classList.add('hidden');
        
        if (state === 'placeholder') resultsPlaceholder.classList.remove('hidden');
        if (state === 'loading') resultsLoading.classList.remove('hidden');
        if (state === 'result') {
            resultsContainer.classList.remove('hidden');
            // Animate scroll slightly to make sure results are visible on mobile
            if (window.innerWidth < 1024) {
                resultsContainer.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
        }
    }

    // ============================================================
    // Chart Rendering
    // ============================================================

    function renderResults(data) {
        // Setup UI texts
        const probPct = (data.probability * 100).toFixed(1);
        probValue.textContent = `${probPct}%`;
        probText.textContent = `${probPct}%`;
        classLabel.textContent = data.label;
        
        // Setup Risk Badge colors
        riskBadge.className = 'px-4 py-1.5 rounded-full text-sm font-bold tracking-wide mb-6'; // Reset
        if (data.risk_color === 'sage') {
            riskBadge.classList.add('bg-accent/20', 'text-[#5c6b48]');
        } else if (data.risk_color === 'gold') {
            riskBadge.classList.add('bg-highlight/20', 'text-[#8a6b33]');
        } else {
            riskBadge.classList.add('bg-danger/20', 'text-[#a64327]');
        }
        riskBadge.textContent = `${data.risk_level.toUpperCase()} RISK`;

        // Render Gauge Chart
        renderProbabilityGauge(data.probability, data.risk_color);
    }

    function renderProbabilityGauge(probability, colorKey) {
        const ctx = document.getElementById('probabilityChart').getContext('2d');
        
        // Destroy existing chart if it exists
        if (probabilityChartInstance) {
            probabilityChartInstance.destroy();
        }

        // Map abstract color keys to hex values for Chart.js
        const colors = {
            'sage': '#A3B18A',
            'gold': '#C9A66B',
            'coral': '#E07A5F'
        };
        const activeColor = colors[colorKey] || '#2B2B2B';

        probabilityChartInstance = new Chart(ctx, {
            type: 'doughnut',
            data: {
                datasets: [{
                    data: [probability, 1 - probability],
                    backgroundColor: [activeColor, '#F3F4F6'],
                    borderWidth: 0,
                    borderRadius: [10, 0] // Rounded edges on the active bar
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: true,
                cutout: '80%',
                plugins: {
                    tooltip: { enabled: false },
                    legend: { display: false }
                },
                animation: {
                    animateScale: true,
                    animateRotate: true,
                    duration: 1500,
                    easing: 'easeOutQuart'
                }
            }
        });
    }

});
