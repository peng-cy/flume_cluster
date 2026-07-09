let trafficChart = null;

function formatNumber(num) {
  if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'K';
  }
  return num.toLocaleString();
}

function formatTimeAgo(timestamp) {
  const now = new Date();
  const past = new Date(timestamp);
  const diffMs = now - past;
  const diffMins = Math.floor(diffMs / 60000);
  
  if (diffMins < 1) return '刚刚';
  if (diffMins < 60) return `${diffMins} 分钟前`;
  if (diffMins < 1440) return `${Math.floor(diffMins / 60)} 小时前`;
  return `${Math.floor(diffMins / 1440)} 天前`;
}

function getStatusBadge(status) {
  const statusMap = {
    'running': { color: 'bg-green-50 text-green-700', dot: 'bg-green-500', text: '运行中' },
    'online': { color: 'bg-green-50 text-green-700', dot: 'bg-green-500', text: '在线' },
    'warning': { color: 'bg-amber-50 text-amber-700', dot: 'bg-amber-500', text: '告警' },
    'offline': { color: 'bg-slate-100 text-slate-500', dot: 'bg-slate-400', text: '离线' },
    'stopped': { color: 'bg-slate-100 text-slate-500', dot: 'bg-slate-400', text: '已停止' }
  };
  const s = statusMap[status] || statusMap['offline'];
  return `<span class="inline-flex items-center gap-1.5 text-xs font-medium ${s.color} px-2 py-0.5 rounded-full"><span class="w-1.5 h-1.5 ${s.dot} rounded-full"></span>${s.text}</span>`;
}

function getSeverityDot(severity) {
  const map = {
    'critical': 'bg-red-500',
    'warning': 'bg-amber-500',
    'info': 'bg-green-500'
  };
  return map[severity] || 'bg-slate-400';
}

async function loadDashboardSummary() {
  const summary = await getDashboardSummary();
  if (!summary) return;
  
  document.getElementById('stat-agents').textContent = summary.agent_count;
  document.getElementById('stat-rate').textContent = formatNumber(summary.collect_rate);
  document.getElementById('stat-channel').textContent = summary.channel_fill_rate + '%';
  document.getElementById('stat-alerts').textContent = summary.alert_count;
}

async function loadAgentStatusList() {
  const agents = await getAgentStatusList();
  if (!agents) return;
  
  const tbody = document.querySelector('.agent-status-table tbody');
  if (!tbody) return;
  
  tbody.innerHTML = agents.map(agent => `
    <tr class="border-t border-[#E2E8F0] hover:bg-slate-50/50 transition-colors duration-100">
      <td class="px-5 py-3 font-medium text-slate-800">${agent.agent_name}</td>
      <td class="px-5 py-3 text-slate-500 font-mono text-xs">${agent.host_ip}</td>
      <td class="px-5 py-3">${getStatusBadge(agent.status)}</td>
      <td class="px-5 py-3">${formatNumber(agent.collect_rate)} events/s</td>
      <td class="px-5 py-3">
        <div class="w-20 h-1.5 bg-slate-100 rounded-full overflow-hidden">
          <div class="h-full ${agent.channel_fill_rate > 80 ? 'bg-amber-500' : 'bg-teal-500'} rounded-full" style="width:${agent.channel_fill_rate}%"></div>
        </div>
      </td>
      <td class="px-5 py-3 text-slate-400 text-xs">${formatTimeAgo(agent.last_heartbeat)}</td>
    </tr>
  `).join('');
}

async function loadHostResources() {
  const hosts = await getHostResources();
  if (!hosts) return;
  
  const tbody = document.querySelector('.host-resource-table tbody');
  if (!tbody) return;
  
  tbody.innerHTML = hosts.map(host => `
    <tr class="hover:bg-slate-50/50 transition-colors duration-100 ${host.status === 'warning' ? 'bg-red-50/30' : ''}">
      <td class="px-5 py-3.5">
        <div class="flex items-center gap-2.5">
          <div class="w-8 h-8 rounded-lg ${host.status === 'warning' ? 'bg-red-50' : 'bg-teal-50'} flex items-center justify-center flex-shrink-0">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="${host.status === 'warning' ? '#DC2626' : '#0F766E'}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
              <rect x="2" y="2" width="20" height="8" rx="2"/><rect x="2" y="14" width="20" height="8" rx="2"/>
              <circle cx="6" cy="6" r="1" fill="${host.status === 'warning' ? '#DC2626' : '#0F766E'}"/><circle cx="6" cy="18" r="1" fill="${host.status === 'warning' ? '#DC2626' : '#0F766E'}"/>
            </svg>
          </div>
          <div>
            <div class="font-medium text-slate-800 font-mono">${host.host_ip}</div>
            <div class="text-xs text-slate-400">${host.os_type} / ${host.cpu_cores}C${host.memory_gb}G</div>
          </div>
        </div>
      </td>
      <td class="px-5 py-3.5">${getStatusBadge(host.status)}</td>
      <td class="px-5 py-3.5">
        <div class="flex items-center gap-2">
          <div class="w-16 h-1.5 bg-slate-100 rounded-full overflow-hidden flex-shrink-0">
            <div class="h-full ${host.cpu_usage > 80 ? 'bg-red-500' : 'bg-teal-500'} rounded-full" style="width:${host.cpu_usage}%"></div>
          </div>
          <span class="text-xs font-mono ${host.cpu_usage > 80 ? 'text-red-600 font-medium' : 'text-slate-700'}">${host.cpu_usage}%</span>
        </div>
      </td>
      <td class="px-5 py-3.5">
        <div class="flex items-center gap-2">
          <div class="w-16 h-1.5 bg-slate-100 rounded-full overflow-hidden flex-shrink-0">
            <div class="h-full ${host.memory_usage > 80 ? 'bg-red-500' : 'bg-blue-500'} rounded-full" style="width:${host.memory_usage}%"></div>
          </div>
          <span class="text-xs font-mono ${host.memory_usage > 80 ? 'text-red-600 font-medium' : host.memory_usage > 60 ? 'text-amber-600' : 'text-slate-700'}">${host.memory_usage}%</span>
        </div>
      </td>
      <td class="px-5 py-3.5">
        <div class="flex items-center gap-2">
          <div class="w-16 h-1.5 bg-slate-100 rounded-full overflow-hidden flex-shrink-0">
            <div class="h-full ${host.disk_usage > 80 ? 'bg-red-500' : 'bg-amber-500'} rounded-full" style="width:${host.disk_usage}%"></div>
          </div>
          <span class="text-xs font-mono ${host.disk_usage > 80 ? 'text-red-600 font-medium' : host.disk_usage > 60 ? 'text-amber-600' : 'text-slate-700'}">${host.disk_usage}%</span>
        </div>
      </td>
      <td class="px-5 py-3.5 text-xs text-slate-500">${host.hostname}</td>
    </tr>
  `).join('');
}

async function loadTrafficChart() {
  const data = await getTrafficOverview();
  if (!data) return;
  
  const ctx = document.getElementById('trafficChart');
  if (!ctx) return;
  
  const labels = data.map(d => d.timestamp.substring(11, 16));
  const dataIn = data.map(d => d.events_in);
  const dataOut = data.map(d => d.events_out);
  
  if (trafficChart) {
    trafficChart.destroy();
  }
  
  trafficChart = new Chart(ctx, {
    type: 'line',
    data: {
      labels: labels,
      datasets: [
        {
          label: 'Events In',
          data: dataIn,
          borderColor: '#14B8A6',
          backgroundColor: 'rgba(20, 184, 166, 0.08)',
          borderWidth: 2,
          fill: true,
          tension: 0.4,
          pointRadius: 0,
          pointHoverRadius: 4,
          pointHoverBackgroundColor: '#14B8A6',
          pointHoverBorderColor: '#fff',
          pointHoverBorderWidth: 2
        },
        {
          label: 'Events Out',
          data: dataOut,
          borderColor: '#4ADE80',
          backgroundColor: 'rgba(74, 222, 128, 0.05)',
          borderWidth: 2,
          fill: true,
          tension: 0.4,
          pointRadius: 0,
          pointHoverRadius: 4,
          pointHoverBackgroundColor: '#4ADE80',
          pointHoverBorderColor: '#fff',
          pointHoverBorderWidth: 2
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: {
        mode: 'index',
        intersect: false
      },
      plugins: {
        legend: { display: false },
        tooltip: {
          backgroundColor: '#0F172A',
          titleColor: '#F1F5F9',
          bodyColor: '#CBD5E1',
          borderColor: '#334155',
          borderWidth: 1,
          padding: 10,
          cornerRadius: 8,
          titleFont: { size: 12 },
          bodyFont: { size: 11 },
          callbacks: {
            label: function(context) {
              return context.dataset.label + ': ' + context.parsed.y.toLocaleString() + ' events/s';
            }
          }
        }
      },
      scales: {
        x: {
          grid: { color: '#F1F5F9', drawBorder: false },
          ticks: { color: '#94A3B8', font: { size: 10, family: "'JetBrains Mono', monospace" }, maxTicksLimit: 8 },
          border: { display: false }
        },
        y: {
          min: 0,
          grid: { color: '#F1F5F9', drawBorder: false },
          ticks: {
            color: '#94A3B8',
            font: { size: 10, family: "'JetBrains Mono', monospace" },
            callback: function(value) {
              if (value >= 1000) return (value / 1000) + 'K';
              return value;
            },
            stepSize: 5000
          },
          border: { display: false }
        }
      }
    }
  });
}

async function loadAlertEvents() {
  const alerts = await getAlertEvents(4);
  if (!alerts) return;
  
  const container = document.querySelector('.alert-list-container');
  if (!container) return;
  
  container.innerHTML = alerts.map(alert => `
    <div class="px-5 py-3.5 flex items-start gap-3 hover:bg-slate-50/50 transition-colors duration-100 cursor-pointer">
      <span class="w-2.5 h-2.5 rounded-full ${getSeverityDot(alert.severity)} mt-1.5 flex-shrink-0"></span>
      <div class="flex-1 min-w-0">
        <p class="text-sm text-slate-700">${alert.agent_name} ${alert.message}</p>
        <p class="text-xs text-slate-400 mt-0.5">${formatTimeAgo(alert.alert_time)}</p>
      </div>
      <a href="monitoring.html" class="text-xs text-teal-600 hover:text-teal-700 font-medium flex-shrink-0 mt-0.5 transition-colors">查看</a>
    </div>
  `).join('');
}

async function loadSourceTop() {
  const sources = await getSourceTop();
  if (!sources) return;
  
  const container = document.querySelector('.source-top-container');
  if (!container) return;
  
  const maxCount = Math.max(...sources.map(s => s.events_count));
  
  container.innerHTML = sources.map(source => {
    const percentage = (source.events_count / maxCount * 100).toFixed(0);
    return `
      <div>
        <div class="flex items-center justify-between mb-1.5">
          <span class="text-sm font-medium text-slate-700 font-mono">${source.source_path}</span>
          <span class="text-xs text-slate-500">${source.events_count.toLocaleString()} events</span>
        </div>
        <div class="w-full h-2 bg-slate-100 rounded-full overflow-hidden">
          <div class="h-full bg-teal-500 rounded-full transition-all" style="width: ${percentage}%;"></div>
        </div>
      </div>
    `;
  }).join('');
}

async function loadAllDashboardData() {
  await Promise.all([
    loadDashboardSummary(),
    loadAgentStatusList(),
    loadHostResources(),
    loadTrafficChart(),
    loadAlertEvents(),
    loadSourceTop()
  ]);
}

window.addEventListener('load', function() {
  loadAllDashboardData();
  setInterval(loadAllDashboardData, 30000);
});