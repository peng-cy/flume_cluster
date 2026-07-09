const API_BASE_URL = 'http://localhost:5000/api';

async function fetchApi(endpoint) {
  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`);
    const data = await response.json();
    if (data.success) {
      return data.data;
    }
    console.error('API Error:', data.error);
    return null;
  } catch (error) {
    console.error('Fetch Error:', error);
    return null;
  }
}

async function getDashboardSummary() {
  return await fetchApi('/dashboard/summary');
}

async function getAgentStatusList() {
  return await fetchApi('/agents/status');
}

async function getHostResources() {
  return await fetchApi('/hosts/resources');
}

async function getTrafficOverview() {
  return await fetchApi('/traffic/overview');
}

async function getAlertEvents(limit = 20) {
  return await fetchApi(`/alerts/events?limit=${limit}`);
}

async function getSourceTop() {
  return await fetchApi('/sources/top');
}

async function getAgentTraffic(agentName, hours = 24) {
  return await fetchApi(`/agents/${agentName}/traffic?hours=${hours}`);
}

async function getAgentHostMapping() {
  return await fetchApi('/agent-host-mapping');
}