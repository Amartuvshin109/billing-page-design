// Dashboard JavaScript functions

// Tab switching
let currentTab = 'calls';

function switchTab(tabName) {
    // Hide all tab contents
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.add('hidden');
    });
    
    // Remove active class from all tabs
    document.querySelectorAll('.tab-button').forEach(button => {
        button.classList.remove('border-emerald-600', 'dark:border-emerald-400', 'text-emerald-600', 'dark:text-emerald-400');
        button.classList.add('border-transparent', 'text-gray-600', 'dark:text-gray-400');
    });
    
    // Show selected tab content
    document.getElementById('content-' + tabName).classList.remove('hidden');
    
    // Add active class to selected tab
    const activeTab = document.getElementById('tab-' + tabName);
    activeTab.classList.add('border-emerald-600', 'dark:border-emerald-400', 'text-emerald-600', 'dark:text-emerald-400');
    activeTab.classList.remove('border-transparent', 'text-gray-600', 'dark:text-gray-400');
    
    currentTab = tabName;
}

// User menu toggle
let userMenuOpen = false;

function toggleUserMenu() {
    userMenuOpen = !userMenuOpen;
    const menu = document.getElementById('user-menu');
    const arrow = document.getElementById('user-menu-arrow');
    
    if (userMenuOpen) {
        menu.classList.remove('hidden');
        arrow.style.transform = 'rotate(180deg)';
    } else {
        menu.classList.add('hidden');
        arrow.style.transform = 'rotate(0deg)';
    }
}

// Close user menu when clicking outside
document.addEventListener('click', function(event) {
    const userMenu = document.getElementById('user-menu');
    const userButton = event.target.closest('button[onclick="toggleUserMenu()"]');
    
    if (userMenuOpen && !userMenu.contains(event.target) && !userButton) {
        toggleUserMenu();
    }
});

// Modal functions
function openProfileModal() {
    document.getElementById('profile-modal').classList.remove('hidden');
    toggleUserMenu();
    // Reinitialize icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
}

function closeProfileModal() {
    document.getElementById('profile-modal').classList.add('hidden');
}

function openPaymentModal() {
    document.getElementById('payment-modal').classList.remove('hidden');
    if (userMenuOpen) {
        toggleUserMenu();
    }
    // Reinitialize icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
}

function closePaymentModal() {
    document.getElementById('payment-modal').classList.add('hidden');
}

// Close modals on Escape key
document.addEventListener('keydown', function(event) {
    if (event.key === 'Escape') {
        closeProfileModal();
        closePaymentModal();
        closeProfileEditModal();
        closePlanSwitchModal();
        closeChangePasswordModal();
    }
});

// Initialize first tab as active
document.addEventListener('DOMContentLoaded', function() {
    switchTab('calls');
    
    // Update language-dependent content
    updateDashboardTranslations();
});

// Update dashboard-specific translations
function updateDashboardTranslations() {
    const lang = localStorage.getItem('language') || 'mn';
    
    // Update month names
    document.querySelectorAll('.month-name').forEach(el => {
        const enText = el.getAttribute('data-en');
        const mnText = el.getAttribute('data-mn');
        el.textContent = lang === 'en' ? enText : mnText;
    });
    
    // Update payment method names
    document.querySelectorAll('.method-text').forEach(el => {
        const enText = el.getAttribute('data-en');
        const mnText = el.getAttribute('data-mn');
        el.textContent = lang === 'en' ? enText : mnText;
    });
}

// Override toggleLanguage to update dashboard-specific content
const originalToggleLanguage = window.toggleLanguage;
window.toggleLanguage = function() {
    originalToggleLanguage();
    updateDashboardTranslations();
};

// Profile Edit Modal Functions
function openProfileEditModal() {
    document.getElementById('profile-edit-modal').classList.remove('hidden');
    if (userMenuOpen) {
        toggleUserMenu();
    }
    // Reinitialize icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
}

function closeProfileEditModal() {
    document.getElementById('profile-edit-modal').classList.add('hidden');
}

// Handle avatar upload
function handleAvatarUpload(event) {
    const file = event.target.files[0];
    if (file) {
        // Check file size (max 5MB)
        if (file.size > 5 * 1024 * 1024) {
            alert('Файлын хэмжээ хэтэрсэн байна. 5MB-аас бага файл сонгоно уу.');
            return;
        }
        
        // Check file type
        if (!file.type.startsWith('image/')) {
            alert('Зөвхөн зургийн файл оруулна уу.');
            return;
        }
        
        // Read and preview
        const reader = new FileReader();
        reader.onload = function(e) {
            const preview = document.getElementById('edit-avatar-preview');
            const imageUrl = e.target.result;
            
            // Update preview
            if (preview.tagName === 'IMG') {
                preview.src = imageUrl;
            } else {
                // Replace div with img
                const newImg = document.createElement('img');
                newImg.id = 'edit-avatar-preview';
                newImg.src = imageUrl;
                newImg.className = 'w-24 h-24 rounded-full border-4 border-purple-500/50 shadow-lg';
                preview.parentNode.replaceChild(newImg, preview);
            }
            
            // Store in hidden field (in production, upload to server)
            document.getElementById('edit-avatar-url').value = imageUrl;
        };
        reader.readAsDataURL(file);
    }
}

// Save profile edits
async function saveProfileEdit() {
    const name = document.getElementById('edit-name').value;
    const email = document.getElementById('edit-email').value;
    const avatarUrl = document.getElementById('edit-avatar-url').value;
    
    // Validation
    if (!name || name.trim() === '') {
        alert('Нэр оруулна уу.');
        return;
    }
    
    if (!email || !email.includes('@')) {
        alert('Зөв имэйл оруулна уу.');
        return;
    }
    
    try {
        const response = await fetch('/api/update-profile', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                name: name,
                email: email,
                avatar_url: avatarUrl
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert('✅ Мэдээлэл амжилттай шинэчлэгдлээ!');
            closeProfileEditModal();
            // Reload page to show updated info
            location.reload();
        } else {
            alert('❌ Алдаа гарлаа: ' + (data.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('❌ Сервертэй холбогдож чадсангүй.');
    }
}

// Plan Switch Modal Functions
function openPlanSwitchModal() {
    document.getElementById('plan-switch-modal').classList.remove('hidden');
    if (userMenuOpen) {
        toggleUserMenu();
    }
    // Reinitialize icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
}

function closePlanSwitchModal() {
    document.getElementById('plan-switch-modal').classList.add('hidden');
}

// Select plan
function selectPlan(plan) {
    document.getElementById('selected-plan').value = plan;
    
    // Update UI
    const prepaidCard = document.getElementById('plan-prepaid');
    const postpaidCard = document.getElementById('plan-postpaid');
    
    prepaidCard.classList.remove('border-emerald-500', 'bg-emerald-500/10');
    postpaidCard.classList.remove('border-green-500', 'bg-green-500/10');
    
    prepaidCard.classList.add('border-gray-300', 'dark:border-gray-600', 'bg-white', 'dark:bg-gray-700');
    postpaidCard.classList.add('border-gray-300', 'dark:border-gray-600', 'bg-white', 'dark:bg-gray-700');
    
    if (plan === 'PREPAID') {
        prepaidCard.classList.remove('border-gray-300', 'dark:border-gray-600', 'bg-white', 'dark:bg-gray-700');
        prepaidCard.classList.add('border-emerald-500', 'bg-emerald-500/10');
    } else {
        postpaidCard.classList.remove('border-gray-300', 'dark:border-gray-600', 'bg-white', 'dark:bg-gray-700');
        postpaidCard.classList.add('border-green-500', 'bg-green-500/10');
    }
}

// Confirm plan switch
async function confirmPlanSwitch() {
    const selectedPlan = document.getElementById('selected-plan').value;
    
    // Confirm action
    const confirmMsg = selectedPlan === 'PREPAID' 
        ? 'Урьдчилсан төлбөрт багц руу шилжих үү?' 
        : 'Дараа төлбөрт багц руу шилжих үү?';
    
    if (!confirm(confirmMsg)) {
        return;
    }
    
    try {
        const response = await fetch('/api/switch-plan', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                plan: selectedPlan
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert('✅ ' + data.message);
            closePlanSwitchModal();
            // Reload page to show updated plan
            location.reload();
        } else {
            alert('❌ Алдаа гарлаа: ' + (data.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('❌ Сервертэй холбогдож чадсангүй.');
    }
}

// ==============================================
// Change Password Modal Functions
// ==============================================

function openChangePasswordModal() {
    document.getElementById('change-password-modal').classList.remove('hidden');
    if (userMenuOpen) {
        toggleUserMenu();
    }
    // Clear password fields
    document.getElementById('current-password').value = '';
    document.getElementById('new-password').value = '';
    document.getElementById('confirm-new-password').value = '';
    // Reinitialize icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
}

function closeChangePasswordModal() {
    document.getElementById('change-password-modal').classList.add('hidden');
    // Clear password fields
    document.getElementById('current-password').value = '';
    document.getElementById('new-password').value = '';
    document.getElementById('confirm-new-password').value = '';
}

// Change password
async function changePassword() {
    const currentPassword = document.getElementById('current-password').value;
    const newPassword = document.getElementById('new-password').value;
    const confirmNewPassword = document.getElementById('confirm-new-password').value;
    
    // Validation
    if (!currentPassword || !newPassword || !confirmNewPassword) {
        alert('❌ Бүх талбаруудыг бөглөнө үү!');
        return;
    }
    
    if (newPassword.length < 6) {
        alert('❌ Шинэ нууц үг хамгийн багадаа 6 тэмдэгт байх ёстой!');
        return;
    }
    
    if (newPassword !== confirmNewPassword) {
        alert('❌ Шинэ нууц үг таарахгүй байна!');
        return;
    }
    
    if (currentPassword === newPassword) {
        alert('❌ Шинэ нууц үг одоогийн нууц үгтэй ижил байна!');
        return;
    }
    
    try {
        const response = await fetch('/api/change-password', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                current_password: currentPassword,
                new_password: newPassword
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            alert('✅ ' + data.message);
            closeChangePasswordModal();
        } else {
            alert('❌ Алдаа гарлаа: ' + (data.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error:', error);
        alert('❌ Сервертэй холбогдож чадсангүй.');
    }
}

// ==============================================
// History Search and Toggle Functions
// ==============================================

let historyVisible = true;

// Toggle history visibility
function toggleHistoryVisibility() {
    historyVisible = !historyVisible;
    const container = document.getElementById('history-container');
    const toggleBtn = document.getElementById('toggle-history-btn');
    const toggleIcon = document.getElementById('toggle-icon');
    const toggleText = document.getElementById('toggle-text');
    
    if (historyVisible) {
        container.classList.remove('hidden');
        toggleIcon.setAttribute('data-lucide', 'eye');
        toggleText.textContent = 'Нуух';
    } else {
        container.classList.add('hidden');
        toggleIcon.setAttribute('data-lucide', 'eye-off');
        toggleText.textContent = 'Харах';
    }
    
    // Reinitialize icons
    if (typeof lucide !== 'undefined') {
        lucide.createIcons();
    }
}

// Search history
function searchHistory() {
    const searchTerm = document.getElementById('history-search').value.toLowerCase();
    
    // Get current active tab
    const activeTab = currentTab;
    
    // Get table based on active tab
    let table;
    if (activeTab === 'calls') {
        table = document.getElementById('calls-table');
    } else if (activeTab === 'sms') {
        table = document.getElementById('sms-table');
    } else if (activeTab === 'recharge') {
        table = document.getElementById('recharge-table');
    }
    
    if (!table) return;
    
    const rows = table.querySelectorAll('tbody tr');
    
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        
        if (text.includes(searchTerm)) {
            row.style.display = '';
        } else {
            row.style.display = 'none';
        }
    });
}