// Dark Mode Toggle
const darkModeToggle = document.getElementById('darkModeToggle');
const themeIcon = document.querySelector('.theme-icon');
const html = document.documentElement;

// Check for saved theme preference or default to light mode
const currentTheme = localStorage.getItem('theme') || 'light';
html.setAttribute('data-theme', currentTheme);
updateThemeIcon(currentTheme);

darkModeToggle.addEventListener('click', () => {
    const currentTheme = html.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    
    html.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
    updateThemeIcon(newTheme);
});

function updateThemeIcon(theme) {
    themeIcon.textContent = theme === 'dark' ? '☀️' : '🌙';
}

// Voice Input
const voiceBtn = document.getElementById('voiceBtn');
const taskTitle = document.getElementById('taskTitle');

if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    const recognition = new SpeechRecognition();
    
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';
    
    voiceBtn.addEventListener('click', () => {
        recognition.start();
        voiceBtn.classList.add('listening');
        taskTitle.placeholder = 'Listening...';
    });
    
    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        taskTitle.value = transcript;
        voiceBtn.classList.remove('listening');
        taskTitle.placeholder = 'What needs to be done?';
    };
    
    recognition.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        voiceBtn.classList.remove('listening');
        taskTitle.placeholder = 'What needs to be done?';
        
        if (event.error === 'not-allowed') {
            alert('Microphone access denied. Please allow microphone access to use voice input.');
        }
    };
    
    recognition.onend = () => {
        voiceBtn.classList.remove('listening');
        taskTitle.placeholder = 'What needs to be done?';
    };
} else {
    voiceBtn.style.display = 'none';
    console.warn('Speech recognition not supported in this browser');
}

// Drag and Drop Reordering
const tasksList = document.getElementById('tasksList');
let draggedElement = null;

if (tasksList) {
    const taskCards = tasksList.querySelectorAll('.task-card');
    
    taskCards.forEach(card => {
        card.addEventListener('dragstart', handleDragStart);
        card.addEventListener('dragover', handleDragOver);
        card.addEventListener('drop', handleDrop);
        card.addEventListener('dragend', handleDragEnd);
        card.addEventListener('dragenter', handleDragEnter);
        card.addEventListener('dragleave', handleDragLeave);
    });
}

function handleDragStart(e) {
    draggedElement = this;
    this.classList.add('dragging');
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/html', this.innerHTML);
}

function handleDragOver(e) {
    if (e.preventDefault) {
        e.preventDefault();
    }
    e.dataTransfer.dropEffect = 'move';
    return false;
}

function handleDragEnter(e) {
    if (this !== draggedElement) {
        this.style.borderTop = '3px solid #667eea';
    }
}

function handleDragLeave(e) {
    this.style.borderTop = '';
}

function handleDrop(e) {
    if (e.stopPropagation) {
        e.stopPropagation();
    }
    
    this.style.borderTop = '';
    
    if (draggedElement !== this) {
        const allCards = Array.from(tasksList.querySelectorAll('.task-card'));
        const draggedIndex = allCards.indexOf(draggedElement);
        const targetIndex = allCards.indexOf(this);
        
        if (draggedIndex < targetIndex) {
            this.parentNode.insertBefore(draggedElement, this.nextSibling);
        } else {
            this.parentNode.insertBefore(draggedElement, this);
        }
        
        saveTaskOrder();
    }
    
    return false;
}

function handleDragEnd(e) {
    this.classList.remove('dragging');
    
    const cards = tasksList.querySelectorAll('.task-card');
    cards.forEach(card => {
        card.style.borderTop = '';
    });
}

function saveTaskOrder() {
    const taskCards = tasksList.querySelectorAll('.task-card');
    const taskIds = Array.from(taskCards).map(card => parseInt(card.dataset.id));
    
    fetch('/reorder', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ task_ids: taskIds })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            console.log('Task order saved successfully');
        }
    })
    .catch(error => {
        console.error('Error saving task order:', error);
    });
}

// Filter Functionality
const filterButtons = document.querySelectorAll('.filter-btn');
const categoryFilterButtons = document.querySelectorAll('.category-filter-btn');

filterButtons.forEach(btn => {
    btn.addEventListener('click', () => {
        // Remove active class from all filter buttons
        filterButtons.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        const filter = btn.dataset.filter;
        filterTasks(filter);
    });
});

categoryFilterButtons.forEach(btn => {
    btn.addEventListener('click', () => {
        // Remove active class from all category filter buttons
        categoryFilterButtons.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        
        const category = btn.dataset.category;
        filterByCategory(category);
    });
});

function filterTasks(filter) {
    const taskCards = document.querySelectorAll('.task-card');
    
    taskCards.forEach(card => {
        const isCompleted = card.dataset.completed === 'true';
        
        switch(filter) {
            case 'all':
                card.classList.remove('hidden');
                break;
            case 'active':
                if (isCompleted) {
                    card.classList.add('hidden');
                } else {
                    card.classList.remove('hidden');
                }
                break;
            case 'completed':
                if (isCompleted) {
                    card.classList.remove('hidden');
                } else {
                    card.classList.add('hidden');
                }
                break;
        }
    });
}

function filterByCategory(category) {
    const taskCards = document.querySelectorAll('.task-card');
    
    taskCards.forEach(card => {
        if (category === 'all' || card.dataset.category === category) {
            card.classList.remove('hidden');
        } else {
            card.classList.add('hidden');
        }
    });
}

// Edit Task Modal
let currentEditTaskId = null;

function editTask(taskId) {
    currentEditTaskId = taskId;
    const taskCard = document.querySelector(`[data-id="${taskId}"]`);
    
    if (!taskCard) return;
    
    const title = taskCard.querySelector('.task-title').textContent;
    const description = taskCard.querySelector('.task-description')?.textContent || '';
    const category = taskCard.dataset.category;
    const priority = taskCard.querySelector('.badge-priority')?.textContent.trim().split(' ')[1] || 'Medium';
    
    document.getElementById('editTitle').value = title;
    document.getElementById('editDescription').value = description;
    document.getElementById('editCategory').value = category;
    document.getElementById('editPriority').value = priority;
    
    const editForm = document.getElementById('editForm');
    editForm.action = `/edit/${taskId}`;
    
    const modal = document.getElementById('editModal');
    modal.classList.add('active');
}

function closeEditModal() {
    const modal = document.getElementById('editModal');
    modal.classList.remove('active');
    currentEditTaskId = null;
}

// Close modal when clicking outside
document.getElementById('editModal')?.addEventListener('click', (e) => {
    if (e.target.id === 'editModal') {
        closeEditModal();
    }
});

// Add smooth scroll behavior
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

// Celebrate on 100% completion
function checkCompletion() {
    const completionMessage = document.querySelector('.completion-message');
    if (completionMessage) {
        // Add confetti effect or other celebration
        createConfetti();
    }
}

function createConfetti() {
    // Simple confetti effect
    const colors = ['#667eea', '#764ba2', '#ff6b6b', '#48bb78', '#ed8936'];
    const confettiCount = 50;
    
    for (let i = 0; i < confettiCount; i++) {
        const confetti = document.createElement('div');
        confetti.style.position = 'fixed';
        confetti.style.width = '10px';
        confetti.style.height = '10px';
        confetti.style.backgroundColor = colors[Math.floor(Math.random() * colors.length)];
        confetti.style.left = Math.random() * window.innerWidth + 'px';
        confetti.style.top = '-10px';
        confetti.style.borderRadius = '50%';
        confetti.style.pointerEvents = 'none';
        confetti.style.zIndex = '9999';
        
        document.body.appendChild(confetti);
        
        const duration = Math.random() * 3 + 2;
        const xMovement = (Math.random() - 0.5) * 100;
        
        confetti.animate([
            { transform: 'translateY(0) translateX(0) rotate(0deg)', opacity: 1 },
            { transform: `translateY(${window.innerHeight}px) translateX(${xMovement}px) rotate(${Math.random() * 360}deg)`, opacity: 0 }
        ], {
            duration: duration * 1000,
            easing: 'cubic-bezier(0.25, 0.46, 0.45, 0.94)'
        });
        
        setTimeout(() => {
            confetti.remove();
        }, duration * 1000);
    }
}

// Check for completion on page load
window.addEventListener('load', checkCompletion);

// Add animation to new tasks
const observer = new MutationObserver((mutations) => {
    mutations.forEach((mutation) => {
        mutation.addedNodes.forEach((node) => {
            if (node.classList && node.classList.contains('task-card')) {
                node.style.animation = 'slideIn 0.3s ease';
            }
        });
    });
});

if (tasksList) {
    observer.observe(tasksList, { childList: true });
}

// Auto-update progress bar without page reload (optional enhancement)
function updateProgress() {
    fetch('/stats')
        .then(response => response.json())
        .then(data => {
            // Update progress display if needed
            console.log('Stats:', data);
        })
        .catch(error => console.error('Error fetching stats:', error));
}

// Form validation
const taskForm = document.querySelector('.task-form');
if (taskForm) {
    taskForm.addEventListener('submit', (e) => {
        const titleInput = document.getElementById('taskTitle');
        if (!titleInput.value.trim()) {
            e.preventDefault();
            titleInput.focus();
            titleInput.style.borderColor = '#ff6b6b';
            setTimeout(() => {
                titleInput.style.borderColor = '';
            }, 2000);
        }
    });
}

console.log('🚀 S-Task initialized with all features!');
console.log('✅ Dark Mode Toggle');
console.log('✅ Voice Input');
console.log('✅ Drag & Drop Reordering');
console.log('✅ Task Categories with Colors');
console.log('✅ Progress Bar & Statistics');
