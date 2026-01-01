/**
 * 商品管理系统 - 主要JavaScript功能
 */

// ========== 页面加载完成后执行 ==========
document.addEventListener('DOMContentLoaded', function() {
    initSidebar();
    initModals();
    initToasts();
    initFormValidation();
    initTableActions();
    initDropdowns();
});

// ========== 侧边栏功能 ==========
function initSidebar() {
    const sidebar = document.getElementById('sidebar');
    const sidebarToggle = document.getElementById('sidebarToggle');
    const mainWrapper = document.getElementById('mainWrapper');
    
    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('collapsed');
            
            // 保存折叠状态到localStorage
            const isCollapsed = sidebar.classList.contains('collapsed');
            localStorage.setItem('sidebarCollapsed', isCollapsed);
        });
        
        // 恢复上次的折叠状态
        const savedState = localStorage.getItem('sidebarCollapsed');
        if (savedState === 'true') {
            sidebar.classList.add('collapsed');
        }
    }
    
    // 移动端：点击外部关闭侧边栏
    if (window.innerWidth <= 1024) {
        mainWrapper?.addEventListener('click', function() {
            sidebar?.classList.remove('show');
        });
    }
    
    // 高亮当前页面导航
    highlightActiveNav();
}

function highlightActiveNav() {
    const currentPath = window.location.pathname;
    const navItems = document.querySelectorAll('.sidebar-nav-item');
    
    navItems.forEach(item => {
        const href = item.getAttribute('href');
        if (href === currentPath || (href !== '/' && currentPath.startsWith(href))) {
            item.classList.add('active');
        } else {
            item.classList.remove('active');
        }
    });
}

// ========== 模态框功能 ==========
function initModals() {
    // 关闭按钮
    document.querySelectorAll('.modal-close, [data-dismiss="modal"]').forEach(btn => {
        btn.addEventListener('click', function() {
            closeModal(this.closest('.modal'));
        });
    });
    
    // 点击背景关闭
    document.querySelectorAll('.modal-backdrop').forEach(backdrop => {
        backdrop.addEventListener('click', function() {
            closeModal(document.querySelector('.modal.show'));
        });
    });
    
    // ESC键关闭
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') {
            const openModal = document.querySelector('.modal.show');
            if (openModal) closeModal(openModal);
        }
    });
}

function openModal(modalId) {
    const modal = document.getElementById(modalId);
    const backdrop = document.querySelector('.modal-backdrop');
    
    if (modal) {
        modal.classList.add('show');
        backdrop?.classList.add('show');
        document.body.style.overflow = 'hidden';
    }
}

function closeModal(modal) {
    if (!modal) return;
    
    const backdrop = document.querySelector('.modal-backdrop');
    modal.classList.remove('show');
    backdrop?.classList.remove('show');
    document.body.style.overflow = '';
}

// ========== 提示消息 Toast ==========
function initToasts() {
    // 自动关闭toast
    document.querySelectorAll('.toast').forEach(toast => {
        setTimeout(() => {
            toast.style.animation = 'slideOut 0.3s ease-out forwards';
            setTimeout(() => toast.remove(), 300);
        }, 3000);
    });
}

function showToast(message, type = 'info') {
    const colors = {
        success: 'var(--color-success)',
        warning: 'var(--color-warning)',
        danger: 'var(--color-danger)',
        info: 'var(--color-info)'
    };
    
    const icons = {
        success: 'fa-check-circle',
        warning: 'fa-exclamation-triangle',
        danger: 'fa-times-circle',
        info: 'fa-info-circle'
    };
    
    const toast = document.createElement('div');
    toast.className = `alert alert-${type}`;
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 9999;
        min-width: 300px;
        animation: slideIn 0.3s ease-out;
    `;
    toast.innerHTML = `
        <i class="fas ${icons[type]}"></i>
        ${message}
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease-out forwards';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// ========== 表单验证 ==========
function initFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            }
            
            // 添加验证样式
            const inputs = form.querySelectorAll('input, textarea, select');
            inputs.forEach(input => {
                if (input.validity.valid) {
                    input.classList.remove('is-invalid');
                    input.classList.add('is-valid');
                } else {
                    input.classList.remove('is-valid');
                    input.classList.add('is-invalid');
                }
            });
        });
        
        // 实时验证
        const inputs = form.querySelectorAll('input, textarea, select');
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                if (this.validity.valid) {
                    this.classList.remove('is-invalid');
                    this.classList.add('is-valid');
                } else {
                    this.classList.remove('is-valid');
                    this.classList.add('is-invalid');
                }
            });
        });
    });
}

// ========== 表格操作 ==========
function initTableActions() {
    // 全选功能
    const selectAllCheckbox = document.querySelector('[data-select-all]');
    if (selectAllCheckbox) {
        selectAllCheckbox.addEventListener('change', function() {
            const checkboxes = document.querySelectorAll('[data-select-item]');
            checkboxes.forEach(cb => cb.checked = this.checked);
            updateBatchActions();
        });
    }
    
    // 单选功能
    document.querySelectorAll('[data-select-item]').forEach(checkbox => {
        checkbox.addEventListener('change', updateBatchActions);
    });
}

// ========== 下拉菜单 (顶部用户菜单) ==========
function initDropdowns() {
    // 切换下拉菜单
    document.querySelectorAll('.dropdown-toggle').forEach(toggle => {
        // 鼠标点击
        toggle.addEventListener('click', function(e) {
            e.preventDefault();
            const parent = this.closest('.dropdown');
            const menu = parent?.querySelector('.dropdown-menu');
            if (!menu) return;

            // 切换当前菜单
            const isShown = menu.classList.contains('show');
            closeAllDropdowns();
            if (!isShown) {
                menu.classList.add('show');
                this.setAttribute('aria-expanded', 'true');
            } else {
                this.setAttribute('aria-expanded', 'false');
            }
        });

        // 键盘激活（Enter / Space）
        toggle.addEventListener('keydown', function(e) {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                this.click();
            }
        });
    });

    // 点击页面其它地方关闭下拉
    document.addEventListener('click', function(e) {
        if (!e.target.closest('.dropdown')) {
            closeAllDropdowns();
        }
    });

    // ESC 关闭
    document.addEventListener('keydown', function(e) {
        if (e.key === 'Escape') closeAllDropdowns();
    });
}

function closeAllDropdowns() {
    document.querySelectorAll('.dropdown-menu.show').forEach(menu => {
        menu.classList.remove('show');
        const toggle = menu.closest('.dropdown')?.querySelector('.dropdown-toggle');
        if (toggle) toggle.setAttribute('aria-expanded', 'false');
    });
}

function updateBatchActions() {
    const selectedCount = document.querySelectorAll('[data-select-item]:checked').length;
    const batchActions = document.querySelector('.batch-actions');
    
    if (batchActions) {
        if (selectedCount > 0) {
            batchActions.style.display = 'flex';
            batchActions.querySelector('.selected-count').textContent = selectedCount;
        } else {
            batchActions.style.display = 'none';
        }
    }
}

// ========== 确认对话框 ==========
function confirmDelete(message = '确定要删除吗？此操作不可撤销！') {
    return confirm(message);
}

// ========== 图片预览 ==========
function previewImage(input) {
    if (input.files && input.files[0]) {
        const reader = new FileReader();
        
        reader.onload = function(e) {
            const preview = document.getElementById('imagePreview');
            if (preview) {
                preview.src = e.target.result;
                preview.style.display = 'block';
            }
        };
        
        reader.readAsDataURL(input.files[0]);
    }
}

// ========== 数字格式化 ==========
function formatNumber(num) {
    return num.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

function formatCurrency(amount) {
    return '¥' + formatNumber(amount.toFixed(2));
}

// ========== 日期格式化 ==========
function formatDate(date) {
    const d = new Date(date);
    const year = d.getFullYear();
    const month = String(d.getMonth() + 1).padStart(2, '0');
    const day = String(d.getDate()).padStart(2, '0');
    return `${year}-${month}-${day}`;
}

function formatDateTime(date) {
    const d = new Date(date);
    const dateStr = formatDate(date);
    const hours = String(d.getHours()).padStart(2, '0');
    const minutes = String(d.getMinutes()).padStart(2, '0');
    return `${dateStr} ${hours}:${minutes}`;
}

// ========== 复制到剪贴板 ==========
function copyToClipboard(text) {
    if (navigator.clipboard) {
        navigator.clipboard.writeText(text).then(() => {
            showToast('已复制到剪贴板', 'success');
        });
    } else {
        // 降级方案
        const textarea = document.createElement('textarea');
        textarea.value = text;
        document.body.appendChild(textarea);
        textarea.select();
        document.execCommand('copy');
        document.body.removeChild(textarea);
        showToast('已复制到剪贴板', 'success');
    }
}

// ========== 导出全局函数 ==========
window.openModal = openModal;
window.closeModal = closeModal;
window.showToast = showToast;
window.confirmDelete = confirmDelete;
window.previewImage = previewImage;
window.formatCurrency = formatCurrency;
window.formatDate = formatDate;
window.formatDateTime = formatDateTime;
window.copyToClipboard = copyToClipboard;
