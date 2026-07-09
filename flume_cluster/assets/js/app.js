document.addEventListener('DOMContentLoaded', function() {
  initNavigation();
  initSidebarToggle();
  initTabs();
  initSearch();
  initFilters();
  initCheckboxes();
  initButtons();
  initNotifications();
});

function initNavigation() {
  const currentPath = window.location.pathname;
  const pageName = currentPath.split('/').pop().replace('.html', '');
  
  if (!pageName || pageName === 'index') {
    highlightNavItem('dashboard');
  } else {
    highlightNavItem(pageName);
  }
}

function highlightNavItem(key) {
  const navLinks = document.querySelectorAll('.nav-link');
  navLinks.forEach(link => {
    const navKey = link.getAttribute('data-nav-key');
    if (navKey === key) {
      link.style.background = 'rgba(15,118,110,0.3)';
      link.style.color = 'white';
      link.style.borderLeft = '3px solid #14B8A6';
      link.setAttribute('data-active', 'true');
    } else {
      link.style.background = '';
      link.style.color = '';
      link.style.borderLeft = '';
      link.setAttribute('data-active', 'false');
    }
  });
}

function initSidebarToggle() {
  const sidebar = document.querySelector('aside');
  const mainContent = document.querySelector('main').parentElement;
  const sidebarToggle = document.createElement('button');
  
  sidebarToggle.innerHTML = `
    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <line x1="3" y1="6" x2="21" y2="6"/>
      <line x1="3" y1="12" x2="21" y2="12"/>
      <line x1="3" y1="18" x2="21" y2="18"/>
    </svg>
  `;
  sidebarToggle.className = 'fixed top-4 left-4 z-50 w-10 h-10 rounded-lg bg-white shadow-lg flex items-center justify-center text-slate-600 hover:text-teal-600 hover:shadow-xl transition-all duration-200 lg:hidden';
  
  document.body.appendChild(sidebarToggle);
  
  sidebarToggle.addEventListener('click', function() {
    sidebar.classList.toggle('sidebar-collapse');
    mainContent.classList.toggle('content-expand');
  });
  
  document.addEventListener('click', function(e) {
    if (sidebar.classList.contains('sidebar-collapse')) return;
    if (window.innerWidth > 1024) return;
    
    if (!sidebar.contains(e.target) && !sidebarToggle.contains(e.target)) {
      sidebar.classList.add('sidebar-collapse');
      mainContent.classList.add('content-expand');
    }
  });
}

function initTabs() {
  const tabGroups = document.querySelectorAll('[data-tab-group]');
  
  tabGroups.forEach(group => {
    const tabs = group.querySelectorAll('[data-tab]');
    tabs.forEach(tab => {
      tab.addEventListener('click', function() {
        const targetId = this.getAttribute('data-tab');
        
        tabs.forEach(t => {
          t.classList.remove('bg-white', 'text-teal-600', 'shadow-sm');
          t.classList.add('text-slate-500', 'hover:text-slate-700');
        });
        
        this.classList.remove('text-slate-500', 'hover:text-slate-700');
        this.classList.add('bg-white', 'text-teal-600', 'shadow-sm');
        
        const panels = group.parentElement.querySelectorAll('[data-tab-panel]');
        panels.forEach(panel => {
          panel.classList.add('hidden');
        });
        
        const targetPanel = document.getElementById(targetId);
        if (targetPanel) {
          targetPanel.classList.remove('hidden');
        }
      });
    });
  });
}

function initSearch() {
  const searchInputs = document.querySelectorAll('input[type="text"][placeholder*="搜索"]');
  
  searchInputs.forEach(input => {
    input.addEventListener('input', function() {
      const searchTerm = this.value.toLowerCase();
      const table = this.closest('.bg-white').querySelector('table');
      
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
    });
  });
}

function initFilters() {
  const selectFilters = document.querySelectorAll('select');
  
  selectFilters.forEach(select => {
    select.addEventListener('change', function() {
      const filterValue = this.value;
      const filterType = this.getAttribute('data-filter');
      
      if (!filterType) return;
      
      const table = this.closest('.bg-white').querySelector('table');
      if (!table) return;
      
      const rows = table.querySelectorAll('tbody tr');
      rows.forEach(row => {
        const cell = row.querySelector(`[data-${filterType}]`);
        if (!cell) return;
        
        const cellValue = cell.textContent.trim();
        
        if (filterValue === '全部状态' || filterValue === '全部分组') {
          row.style.display = '';
        } else if (cellValue.includes(filterValue)) {
          row.style.display = '';
        } else {
          row.style.display = 'none';
        }
      });
    });
  });
}

function initCheckboxes() {
  const headerCheckboxes = document.querySelectorAll('thead input[type="checkbox"]');
  
  headerCheckboxes.forEach(checkbox => {
    checkbox.addEventListener('change', function() {
      const table = this.closest('table');
      const rowCheckboxes = table.querySelectorAll('tbody input[type="checkbox"]');
      
      rowCheckboxes.forEach(rowCheckbox => {
        rowCheckbox.checked = this.checked;
      });
    });
  });
}

function initButtons() {
  const buttons = document.querySelectorAll('button');
  
  buttons.forEach(button => {
    button.addEventListener('click', function(e) {
      if (this.classList.contains('confirm-delete')) {
        if (!confirm('确定要删除吗？')) {
          e.preventDefault();
          return;
        }
      }
      
      if (this.classList.contains('refresh-btn')) {
        const icon = this.querySelector('svg');
        if (icon) {
          icon.style.transition = 'transform 0.5s ease';
          icon.style.transform = 'rotate(360deg)';
          setTimeout(() => {
            icon.style.transform = 'rotate(0deg)';
          }, 500);
        }
      }
      
      if (this.classList.contains('nav-link')) {
        e.preventDefault();
        const href = this.getAttribute('href');
        if (href && href !== '#') {
          window.location.href = href;
        }
      }
    });
  });
}

function initNotifications() {
  const bellButtons = document.querySelectorAll('.notification-bell');
  
  bellButtons.forEach(button => {
    button.addEventListener('click', function() {
      const existingPanel = document.querySelector('.notification-panel');
      if (existingPanel) {
        existingPanel.remove();
        return;
      }
      
      const panel = document.createElement('div');
      panel.className = 'notification-panel fixed right-6 top-16 w-80 bg-white rounded-xl shadow-xl border border-slate-200 z-50 animate-slide-in';
      panel.innerHTML = `
        <div class="px-4 py-3 border-b border-slate-100">
          <h3 class="text-sm font-semibold text-slate-800">通知</h3>
          <span class="text-xs text-slate-400 ml-2">3 条未读</span>
        </div>
        <div class="max-h-80 overflow-y-auto">
          <div class="px-4 py-3 border-b border-slate-50 hover:bg-slate-50 cursor-pointer">
            <div class="flex items-start gap-3">
              <div class="w-2 h-2 rounded-full bg-amber-500 mt-2"></div>
              <div>
                <p class="text-sm text-slate-700">agent-node-03 Channel 接近满载</p>
                <p class="text-xs text-slate-400 mt-1">2 分钟前</p>
              </div>
            </div>
          </div>
          <div class="px-4 py-3 border-b border-slate-50 hover:bg-slate-50 cursor-pointer">
            <div class="flex items-start gap-3">
              <div class="w-2 h-2 rounded-full bg-amber-500 mt-2"></div>
              <div>
                <p class="text-sm text-slate-700">agent-node-01 采集速率下降</p>
                <p class="text-xs text-slate-400 mt-1">8 分钟前</p>
              </div>
            </div>
          </div>
          <div class="px-4 py-3 hover:bg-slate-50 cursor-pointer">
            <div class="flex items-start gap-3">
              <div class="w-2 h-2 rounded-full bg-red-500 mt-2"></div>
              <div>
                <p class="text-sm text-slate-700">agent-node-05 Sink 写入 HDFS 超时</p>
                <p class="text-xs text-slate-400 mt-1">15 分钟前</p>
              </div>
            </div>
          </div>
        </div>
        <div class="px-4 py-3 border-t border-slate-100">
          <button class="w-full text-xs text-teal-600 hover:text-teal-700 font-medium">查看全部通知</button>
        </div>
      `;
      
      document.body.appendChild(panel);
      
      document.addEventListener('click', function closePanel(e) {
        if (!panel.contains(e.target) && !button.contains(e.target)) {
          panel.remove();
          document.removeEventListener('click', closePanel);
        }
      });
    });
  });
}

function updateTimeAgo() {
  const timeElements = document.querySelectorAll('.time-ago');
  
  timeElements.forEach(element => {
    const seconds = parseInt(element.getAttribute('data-seconds'));
    if (isNaN(seconds)) return;
    
    let text = '';
    if (seconds < 60) {
      text = seconds + ' 秒前';
    } else if (seconds < 3600) {
      text = Math.floor(seconds / 60) + ' 分钟前';
    } else if (seconds < 86400) {
      text = Math.floor(seconds / 3600) + ' 小时前';
    } else {
      text = Math.floor(seconds / 86400) + ' 天前';
    }
    
    element.textContent = text;
  });
}

setInterval(updateTimeAgo, 60000);

function showToast(message, type = 'success') {
  const toast = document.createElement('div');
  const colors = {
    success: 'bg-green-500',
    error: 'bg-red-500',
    warning: 'bg-amber-500',
    info: 'bg-blue-500'
  };
  
  toast.className = `fixed bottom-6 right-6 px-4 py-3 rounded-lg ${colors[type]} text-white text-sm shadow-lg z-50 animate-slide-in flex items-center gap-2`;
  toast.innerHTML = `
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      ${type === 'success' ? '<polyline points="20 6 9 17 4 12"/>' : ''}
      ${type === 'error' ? '<circle cx="12" cy="12" r="10"/><line x1="15" y1="9" x2="9" y2="15"/><line x1="9" y1="9" x2="15" y2="15"/>' : ''}
      ${type === 'warning' ? '<path d="M12 9v4"/><path d="M12 17h.01"/><circle cx="12" cy="12" r="10"/>' : ''}
      ${type === 'info' ? '<circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/>' : ''}
    </svg>
    ${message}
  `;
  
  document.body.appendChild(toast);
  
  setTimeout(() => {
    toast.style.opacity = '0';
    toast.style.transform = 'translateY(10px)';
    toast.style.transition = 'opacity 0.3s, transform 0.3s';
    setTimeout(() => toast.remove(), 300);
  }, 3000);
}

function initCharts() {
  if (typeof Chart !== 'undefined') {
    Chart.defaults.color = '#64748B';
    Chart.defaults.borderColor = '#E2E8F0';
    Chart.defaults.font.family = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif";
  }
}

window.addEventListener('load', initCharts);