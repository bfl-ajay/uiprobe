// UIProbe Web Application JavaScript

class UIProbeApp {
    constructor() {
        this.ws = null;
        this.currentSessionId = null;
        this.charts = {};
        this.metricsData = {
            cpu: { labels: [], values: [] },
            memory: { labels: [], values: [] },
            disk: { labels: [], values: [] }
        };
        this.init();
    }

    init() {
        this.connectWebSocket();
        this.setupEventListeners();
        this.startMetricsPolling();
        this.loadSessions();
        
        // Poll sessions every 5 seconds
        setInterval(() => this.loadSessions(), 5000);
    }

    connectWebSocket() {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
        const basePath = window.BASE_PATH || '/uiprobe';
        const wsUrl = `${protocol}//${window.location.host}${basePath}/ws`;
        
        this.ws = new WebSocket(wsUrl);
        
        this.ws.onopen = () => {
            console.log('WebSocket connected');
            this.sendPing();
        };
        
        this.ws.onmessage = (event) => {
            const message = JSON.parse(event.data);
            this.handleWebSocketMessage(message);
        };
        
        this.ws.onerror = (error) => {
            console.error('WebSocket error:', error);
        };
        
        this.ws.onclose = () => {
            console.log('WebSocket disconnected, reconnecting...');
            setTimeout(() => this.connectWebSocket(), 3000);
        };
    }

    sendPing() {
        if (this.ws && this.ws.readyState === WebSocket.OPEN) {
            this.ws.send(JSON.stringify({ type: 'ping' }));
            setTimeout(() => this.sendPing(), 30000); // Ping every 30 seconds
        }
    }

    handleWebSocketMessage(message) {
        switch (message.type) {
            case 'progress':
                this.updateProgress(message.data);
                break;
            case 'complete':
                this.showResults(message.data);
                break;
            case 'error':
                this.showError(message.data);
                break;
        }
    }

    setupEventListeners() {
        document.getElementById('test-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.startTest();
        });

        document.getElementById('new-test-btn').addEventListener('click', () => {
            this.resetUI();
        });

        document.getElementById('view-reports-btn').addEventListener('click', () => {
            this.viewReports();
        });
    }

    async startTest() {
        const form = document.getElementById('test-form');
        const formData = new FormData(form);
        const repoUrl = formData.get('repo_url');
        const baseUrl = formData.get('base_url');
        const branch = formData.get('branch') || null;

        const btn = document.getElementById('start-test-btn');
        btn.disabled = true;
        btn.innerHTML = '<span class="btn-icon">⏳</span> Starting...';

        try {
            const basePath = window.BASE_PATH || '/uiprobe';
            const response = await fetch(`${basePath}/api/test/start`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ repo_url: repoUrl, base_url: baseUrl, branch: branch })
            });

            const data = await response.json();
            
            if (data.success) {
                this.currentSessionId = data.session_id;
                this.showProgress();
                this.loadSessions(); // Update session stats including active tests
            } else {
                alert('Failed to start test: ' + (data.message || 'Unknown error'));
                btn.disabled = false;
                btn.innerHTML = '<span class="btn-icon">▶️</span> Start Test';
            }
        } catch (error) {
            console.error('Error starting test:', error);
            alert('Error starting test: ' + error.message);
            btn.disabled = false;
            btn.innerHTML = '<span class="btn-icon">▶️</span> Start Test';
        }
    }

    showProgress() {
        document.getElementById('progress-section').style.display = 'block';
        document.getElementById('results-section').style.display = 'none';
        document.getElementById('test-form').style.display = 'none';
        
        // Reset progress
        this.updateProgressBar(0);
        this.resetSteps();
    }

    updateProgress(data) {
        const { step, total_steps, step_name, message, progress, data: extraData } = data;

        // Update step name and message
        document.getElementById('progress-step-name').textContent = step_name;
        document.getElementById('progress-message').textContent = message;
        
        // Update progress bar
        const overallProgress = ((step - 1) / total_steps) * 100 + (progress / total_steps);
        this.updateProgressBar(overallProgress);
        document.getElementById('progress-percentage').textContent = Math.round(overallProgress) + '%';

        // Update steps
        for (let i = 1; i <= total_steps; i++) {
            const stepEl = document.getElementById(`step-${i}`);
            if (i < step) {
                stepEl.classList.add('completed');
                stepEl.classList.remove('active');
            } else if (i === step) {
                stepEl.classList.add('active');
                stepEl.classList.remove('completed');
            } else {
                stepEl.classList.remove('active', 'completed');
            }
        }

        // Update details
        if (extraData) {
            const detailsEl = document.getElementById('progress-details');
            let detailsHTML = '<strong>Details:</strong><br>';
            for (const [key, value] of Object.entries(extraData)) {
                detailsHTML += `${key}: ${value}<br>`;
            }
            detailsEl.innerHTML = detailsHTML;
        }
    }

    updateProgressBar(percentage) {
        document.getElementById('progress-bar').style.width = percentage + '%';
    }

    resetSteps() {
        for (let i = 1; i <= 5; i++) {
            const stepEl = document.getElementById(`step-${i}`);
            stepEl.classList.remove('active', 'completed');
        }
    }

    showResults(data) {
        document.getElementById('progress-section').style.display = 'none';
        document.getElementById('results-section').style.display = 'block';

        const results = data.results;
        document.getElementById('health-score').textContent = results.health_score + '/100';
        document.getElementById('bugs-count').textContent = results.bugs;
        document.getElementById('errors-count').textContent = results.errors;
        document.getElementById('suggestions-count').textContent = results.suggestions;

        // Re-enable form
        document.getElementById('test-form').style.display = 'block';
        const btn = document.getElementById('start-test-btn');
        btn.disabled = false;
        btn.innerHTML = '<span class="btn-icon">▶️</span> Start Test';

        this.loadSessions();
    }

    showError(data) {
        alert('Test failed: ' + data.message);
        document.getElementById('progress-section').style.display = 'none';
        document.getElementById('test-form').style.display = 'block';
        
        const btn = document.getElementById('start-test-btn');
        btn.disabled = false;
        btn.innerHTML = '<span class="btn-icon">▶️</span> Start Test';
    }

    resetUI() {
        document.getElementById('progress-section').style.display = 'none';
        document.getElementById('results-section').style.display = 'none';
        document.getElementById('test-form').style.display = 'block';
        document.getElementById('test-form').reset();
        this.currentSessionId = null;
    }

    viewReports() {
        if (this.currentSessionId) {
            const basePath = window.BASE_PATH || '/uiprobe';
            window.open(`${basePath}/api/test/${this.currentSessionId}/results`, '_blank');
        }
    }

    async loadSessions() {
        try {
            const basePath = window.BASE_PATH || '/uiprobe';
            const response = await fetch(`${basePath}/api/sessions`);
            const data = await response.json();
            
            this.updateSessionStats(data);
            this.renderSessions(data.sessions);
        } catch (error) {
            console.error('Error loading sessions:', error);
        }
    }

    updateSessionStats(data) {
        const active = data.sessions.filter(s => s.status === 'running' || s.status === 'starting').length;
        document.getElementById('active-tests').textContent = active;
        document.getElementById('total-sessions').textContent = data.total;
    }

    renderSessions(sessions) {
        const container = document.getElementById('sessions-list');
        
        if (sessions.length === 0) {
            container.innerHTML = '<div class="empty-state">No test sessions yet. Start a test to see results here.</div>';
            return;
        }

        // Sort by most recent first
        sessions.sort((a, b) => new Date(b.started_at) - new Date(a.started_at));

        container.innerHTML = sessions.slice(0, 10).map(session => `
            <div class="session-item fade-in">
                <div class="session-info">
                    <div class="session-repo">${this.extractRepoName(session.repo_url)}</div>
                    <div class="session-url">${session.base_url}</div>
                </div>
                <div class="session-status ${session.status}">${session.status}</div>
            </div>
        `).join('');
    }

    extractRepoName(url) {
        const match = url.match(/\/([^\/]+)\.git$/);
        return match ? match[1] : url;
    }

    async startMetricsPolling() {
        this.initCharts();
        setInterval(() => this.updateMetrics(), 2000);
        this.updateMetrics();
    }

    initCharts() {
        const chartOptions = {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: { enabled: false }
            },
            scales: {
                x: { display: false },
                y: { 
                    display: false,
                    min: 0,
                    max: 100
                }
            },
            elements: {
                point: { radius: 0 },
                line: { 
                    borderWidth: 2,
                    tension: 0.4
                }
            }
        };

        this.charts.cpu = new Chart(document.getElementById('cpu-chart'), {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    data: [],
                    borderColor: '#6366f1',
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    fill: true
                }]
            },
            options: chartOptions
        });

        this.charts.memory = new Chart(document.getElementById('memory-chart'), {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    data: [],
                    borderColor: '#8b5cf6',
                    backgroundColor: 'rgba(139, 92, 246, 0.1)',
                    fill: true
                }]
            },
            options: chartOptions
        });

        this.charts.disk = new Chart(document.getElementById('disk-chart'), {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    data: [],
                    borderColor: '#10b981',
                    backgroundColor: 'rgba(16, 185, 129, 0.1)',
                    fill: true
                }]
            },
            options: chartOptions
        });
    }

    async updateMetrics() {
        try {
            const basePath = window.BASE_PATH || '/uiprobe';
            const response = await fetch(`${basePath}/api/system/metrics`);
            const metrics = await response.json();

            // Update values
            document.getElementById('cpu-value').textContent = Math.round(metrics.cpu_usage) + '%';
            document.getElementById('memory-value').textContent = Math.round(metrics.memory_usage) + '%';
            document.getElementById('disk-value').textContent = Math.round(metrics.disk_usage) + '%';

            // Update charts
            this.updateChart('cpu', metrics.cpu_usage);
            this.updateChart('memory', metrics.memory_usage);
            this.updateChart('disk', metrics.disk_usage);

            // Update AI model status (using inbuilt solution)
            this.updateModelStatus({ available: true, type: "inbuilt" });

        } catch (error) {
            console.error('Error updating metrics:', error);
        }
    }

    updateChart(chartName, value) {
        const chart = this.charts[chartName];
        const now = new Date().toLocaleTimeString();
        
        chart.data.labels.push(now);
        chart.data.datasets[0].data.push(value);

        // Keep only last 20 data points
        if (chart.data.labels.length > 20) {
            chart.data.labels.shift();
            chart.data.datasets[0].data.shift();
        }

        chart.update('none');
    }

    updateModelStatus(modelInfo) {
        const indicator = document.getElementById('model-indicator');
        const text = document.getElementById('model-text');
        const info = document.getElementById('model-info');

        if (modelInfo && modelInfo.available) {
            indicator.classList.add('active');
            text.textContent = 'Ready';
            info.innerHTML = `
                <div>Type: Inbuilt AI Solution</div>
                <div>Status: Active</div>
            `;
        } else {
            indicator.classList.remove('active');
            text.textContent = 'Not Available';
            info.innerHTML = '<div>AI model not available</div>';
        }
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new UIProbeApp();
});

