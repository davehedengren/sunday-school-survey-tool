/**
 * Main application JavaScript for Student Prompt Board
 */

// Presenter view functionality
class PresenterView {
    constructor() {
        this.responses = [];
        this.displayOrder = []; // Shuffled indices for random mode
        this.currentIndex = 0;
        this.currentPage = 0;
        this.pages = [];
        this.minFontSize = 64;
        this.maxFontSize = Math.min(180, window.innerWidth * 0.14);
        this.isRandomMode = false;
        this.seenResponses = new Set(); // Track which responses we've shown
        
        this.init();
    }
    
    init() {
        this.bindKeyboardEvents();
        this.checkRandomMode();
        this.loadResponses();
        window.addEventListener('resize', () => this.renderCurrentResponse());
    }
    
    checkRandomMode() {
        const urlParams = new URLSearchParams(window.location.search);
        this.isRandomMode = urlParams.get('order') === 'random';
    }
    
    shuffleArray(array) {
        const shuffled = [...array];
        for (let i = shuffled.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]];
        }
        return shuffled;
    }
    
    setupDisplayOrder() {
        if (this.isRandomMode) {
            // Create shuffled indices
            const indices = Array.from({length: this.responses.length}, (_, i) => i);
            this.displayOrder = this.shuffleArray(indices);
        } else {
            // Use sequential order
            this.displayOrder = Array.from({length: this.responses.length}, (_, i) => i);
        }
        this.seenResponses.clear();
    }
    
    bindKeyboardEvents() {
        document.addEventListener('keydown', (e) => {
            switch(e.key) {
                case 'ArrowLeft':
                    e.preventDefault();
                    this.previousPage();
                    break;
                case 'ArrowRight':
                case ' ':
                    e.preventDefault();
                    this.nextPage();
                    break;
                case 'q':
                case 'Q':
                    e.preventDefault();
                    this.showQuestionFilter();
                    break;
                case 'b':
                case 'B':
                    e.preventDefault();
                    this.showBestDialog();
                    break;
                case 'f':
                case 'F':
                    e.preventDefault();
                    this.toggleFullscreen();
                    break;
                case 'r':
                case 'R':
                    e.preventDefault();
                    this.toggleRandomMode();
                    break;
                case '?':
                    e.preventDefault();
                    this.showHelp();
                    break;
            }
        });
    }
    
    loadResponses() {
        const surveyId = document.querySelector('[data-survey-id]')?.dataset.surveyId;
        const questionId = document.querySelector('[data-question-id]')?.dataset.questionId;
        
        if (!surveyId) return;
        
        let url = `/api/surveys/${surveyId}/responses`;
        if (questionId) url += `?question_id=${questionId}`;
        
        fetch(url)
            .then(response => response.json())
            .then(data => {
                this.responses = data;
                this.setupDisplayOrder();
                this.currentIndex = 0;
                this.renderCurrentResponse();
            })
            .catch(error => console.error('Error loading responses:', error));
    }
    
    renderCurrentResponse() {
        if (this.responses.length === 0) {
            this.showNoResponses();
            return;
        }
        
        // Get the actual response using display order
        const actualIndex = this.displayOrder[this.currentIndex];
        const response = this.responses[actualIndex];
        if (!response) return;
        
        // Mark this response as seen
        this.seenResponses.add(actualIndex);
        
        const container = document.querySelector('.response-card');
        const textElement = document.querySelector('.response-text');
        
        if (!container || !textElement) return;
        
        // Paginate the response content
        this.pages = this.paginateContent(response.content, container);
        
        // Ensure current page is valid
        if (this.currentPage >= this.pages.length) {
            this.currentPage = 0;
        }
        
        // Render current page
        if (this.pages.length > 0) {
            textElement.textContent = this.pages[this.currentPage];
            this.autoFitText(textElement, container);
        }
        
        // Update page indicator
        this.updatePageIndicator();
    }
    
    paginateContent(content, container) {
        const words = content.split(/(\s+)/);
        const pages = [];
        let currentPage = '';
        
        // Start with minimum font size for pagination calculations
        const testElement = document.createElement('div');
        testElement.style.cssText = `
            position: absolute;
            visibility: hidden;
            font-family: inherit;
            font-size: ${this.minFontSize}px;
            line-height: 1.2;
            word-wrap: break-word;
            hyphens: auto;
            width: ${container.clientWidth * 0.9}px;
        `;
        document.body.appendChild(testElement);
        
        for (let i = 0; i < words.length; i++) {
            const testText = currentPage + words[i];
            testElement.textContent = testText;
            
            if (testElement.scrollHeight > container.clientHeight * 0.7 && currentPage.trim()) {
                pages.push(currentPage.trim());
                currentPage = words[i];
            } else {
                currentPage += words[i];
            }
        }
        
        if (currentPage.trim()) {
            pages.push(currentPage.trim());
        }
        
        document.body.removeChild(testElement);
        return pages.length > 0 ? pages : [content];
    }
    
    autoFitText(element, container) {
        let fontSize = this.maxFontSize;
        
        // Binary search for optimal font size
        let low = this.minFontSize;
        let high = this.maxFontSize;
        
        while (low <= high) {
            const mid = Math.floor((low + high) / 2);
            element.style.fontSize = mid + 'px';
            
            if (element.scrollHeight <= container.clientHeight * 0.8) {
                fontSize = mid;
                low = mid + 1;
            } else {
                high = mid - 1;
            }
        }
        
        element.style.fontSize = fontSize + 'px';
    }
    
    nextPage() {
        if (this.currentPage < this.pages.length - 1) {
            this.currentPage++;
        } else {
            // Move to next response
            this.currentIndex = (this.currentIndex + 1) % this.displayOrder.length;
            this.currentPage = 0;
            
            // In random mode, if we've seen all responses, reshuffle
            if (this.isRandomMode && this.seenResponses.size >= this.responses.length) {
                this.setupDisplayOrder();
                this.currentIndex = 0;
            }
        }
        this.renderCurrentResponse();
    }
    
    previousPage() {
        if (this.currentPage > 0) {
            this.currentPage--;
        } else {
            // Move to previous response
            this.currentIndex = this.currentIndex > 0 ? this.currentIndex - 1 : this.displayOrder.length - 1;
            this.currentPage = 0; // Start at first page of previous response
        }
        this.renderCurrentResponse();
    }
    
    updatePageIndicator() {
        const indicator = document.querySelector('.page-indicator');
        if (!indicator) return;
        
        const responseNum = this.currentIndex + 1;
        const totalResponses = this.responses.length;
        const pageNum = this.currentPage + 1;
        const totalPages = this.pages.length;
        
        let modeText = '';
        if (this.isRandomMode) {
            const seenCount = this.seenResponses.size;
            modeText = ` • Random (${seenCount}/${totalResponses} seen)`;
        }
        
        if (totalPages > 1) {
            indicator.textContent = `Response ${responseNum}/${totalResponses} • Page ${pageNum}/${totalPages}${modeText}`;
        } else {
            indicator.textContent = `Response ${responseNum}/${totalResponses}${modeText}`;
        }
    }
    
    showNoResponses() {
        const textElement = document.querySelector('.response-text');
        if (textElement) {
            textElement.textContent = 'No responses yet';
            textElement.style.fontSize = '48px';
        }
        
        const indicator = document.querySelector('.page-indicator');
        if (indicator) {
            indicator.textContent = 'No responses';
        }
    }
    
    showQuestionFilter() {
        // This would open a modal or dropdown to filter by question
        console.log('Question filter not yet implemented');
    }
    
    showBestDialog() {
        // This would open the "best response" dialog
        console.log('Best response dialog not yet implemented');
    }
    
    toggleFullscreen() {
        if (!document.fullscreenElement) {
            document.documentElement.requestFullscreen();
        } else {
            document.exitFullscreen();
        }
    }
    
    toggleRandomMode() {
        const currentUrl = new URL(window.location);
        if (this.isRandomMode) {
            // Switch to sequential mode
            currentUrl.searchParams.delete('order');
        } else {
            // Switch to random mode
            currentUrl.searchParams.set('order', 'random');
        }
        window.location.href = currentUrl.toString();
    }
    
    showHelp() {
        alert(`Keyboard shortcuts:
← / → : Previous / Next page
Space: Next page
Q: Filter by question
B: Find best response
R: Toggle random/sequential mode
F: Toggle fullscreen
?: Show this help`);
    }
}

// QR Code generation
function generateQR(text, canvasId) {
    const canvas = document.getElementById(canvasId);
    if (!canvas) return;
    
    try {
        // Using qrcode-generator library
        const qr = qrcode(0, 'M');
        qr.addData(text);
        qr.make();
        
        const size = 200;
        const cellSize = Math.floor(size / qr.getModuleCount());
        const actualSize = cellSize * qr.getModuleCount();
        
        canvas.width = actualSize;
        canvas.height = actualSize;
        
        const ctx = canvas.getContext('2d');
        ctx.fillStyle = '#ffffff';
        ctx.fillRect(0, 0, actualSize, actualSize);
        ctx.fillStyle = '#000000';
        
        for (let row = 0; row < qr.getModuleCount(); row++) {
            for (let col = 0; col < qr.getModuleCount(); col++) {
                if (qr.isDark(row, col)) {
                    ctx.fillRect(col * cellSize, row * cellSize, cellSize, cellSize);
                }
            }
        }
    } catch (error) {
        console.error('QR generation error:', error);
        // Fallback: show text
        const ctx = canvas.getContext('2d');
        canvas.width = 200;
        canvas.height = 200;
        ctx.fillStyle = '#f0f0f0';
        ctx.fillRect(0, 0, 200, 200);
        ctx.fillStyle = '#333';
        ctx.font = '12px sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('QR Code', 100, 90);
        ctx.fillText('Error', 100, 110);
    }
}

// Form handling utilities
function handleFormSubmit(form, callback) {
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const formData = new FormData(form);
        const submitBtn = form.querySelector('button[type="submit"]');
        
        // Show loading state
        if (submitBtn) {
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<span class="spinner"></span> Submitting...';
        }
        
        try {
            await callback(formData);
        } catch (error) {
            console.error('Form submission error:', error);
        } finally {
            // Reset button
            if (submitBtn) {
                submitBtn.disabled = false;
                submitBtn.innerHTML = submitBtn.dataset.originalText || 'Submit';
            }
        }
    });
}

// Student form submission
function initStudentForm() {
    const form = document.querySelector('#student-form');
    if (!form) return;
    
    // Store original button text
    const submitBtn = form.querySelector('button[type="submit"]');
    if (submitBtn) {
        submitBtn.dataset.originalText = submitBtn.textContent;
    }
    
    handleFormSubmit(form, async (formData) => {
        const answers = [];
        const textareas = form.querySelectorAll('textarea[name^="question_"]');
        
        textareas.forEach(textarea => {
            const questionId = textarea.name.replace('question_', '');
            const content = textarea.value.trim();
            
            if (content) {
                answers.push({
                    question_id: parseInt(questionId),
                    content: content
                });
            }
        });
        
        if (answers.length === 0) {
            alert('Please answer at least one question.');
            return;
        }
        
        const response = await fetch(form.action, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ answers })
        });
        
        if (response.ok) {
            // Show success message
            form.innerHTML = `
                <div class="card text-center">
                    <h2>Thank you!</h2>
                    <p>Your responses have been submitted successfully.</p>
                </div>
            `;
        } else {
            const error = await response.json();
            alert('Error: ' + (error.error || 'Failed to submit'));
        }
    });
}

// Admin utilities
function confirmDelete(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        // Show temporary feedback
        const feedback = document.createElement('div');
        feedback.textContent = 'Copied!';
        feedback.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: var(--accent);
            color: white;
            padding: 0.5rem 1rem;
            border-radius: 6px;
            z-index: 1000;
        `;
        document.body.appendChild(feedback);
        
        setTimeout(() => {
            document.body.removeChild(feedback);
        }, 2000);
    });
}

// Initialize based on page
document.addEventListener('DOMContentLoaded', () => {
    // Initialize presenter view if on presenter page
    if (document.querySelector('.presenter-container')) {
        new PresenterView();
    }
    
    // Initialize student form if present
    initStudentForm();
    
    // Generate QR codes
    const qrElements = document.querySelectorAll('[data-qr-text]');
    qrElements.forEach((element, index) => {
        const canvasId = `qr-canvas-${index}`;
        const canvas = document.createElement('canvas');
        canvas.id = canvasId;
        element.appendChild(canvas);
        generateQR(element.dataset.qrText, canvasId);
    });
    
    // Copy link functionality
    document.querySelectorAll('[data-copy-text]').forEach(button => {
        button.addEventListener('click', () => {
            copyToClipboard(button.dataset.copyText);
        });
    });
});

// Export for global access
window.PresenterView = PresenterView;
window.generateQR = generateQR;
window.confirmDelete = confirmDelete;
window.copyToClipboard = copyToClipboard;
