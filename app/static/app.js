// API Base URL
const API_BASE = '/api';

// Current editing notification ID
let editingNotificationId = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeTabs();
    initializeModal();
    loadNotifications();
    loadSchedulerStatus();
    initializeAnalyzer();
    initializeScheduler();
});

// Tab Management
function initializeTabs() {
    const tabButtons = document.querySelectorAll('.tab-button');
    tabButtons.forEach(button => {
        button.addEventListener('click', () => {
            const tabName = button.dataset.tab;
            switchTab(tabName);
        });
    });
}

function switchTab(tabName) {
    // Update buttons
    document.querySelectorAll('.tab-button').forEach(btn => {
        btn.classList.remove('active');
    });
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');

    // Update content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    document.getElementById(tabName).classList.add('active');

    // Reload data if needed
    if (tabName === 'notifications') {
        loadNotifications();
    } else if (tabName === 'scheduler') {
        loadSchedulerStatus();
    }
}

// Modal Management
function initializeModal() {
    const modal = document.getElementById('notification-modal');
    const addBtn = document.getElementById('add-notification-btn');
    const closeBtns = document.querySelectorAll('.close-btn');
    const form = document.getElementById('notification-form');

    addBtn.addEventListener('click', () => {
        openModal();
    });

    closeBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            closeModal();
        });
    });

    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            closeModal();
        }
    });

    form.addEventListener('submit', handleFormSubmit);

    // Schedule type change
    document.getElementById('schedule_type').addEventListener('change', (e) => {
        const helpText = document.getElementById('schedule_help');
        const valueInput = document.getElementById('schedule_value');

        if (e.target.value === 'interval') {
            helpText.textContent = 'Run every N minutes';
            valueInput.placeholder = '5';
        } else {
            helpText.textContent = 'Cron expression (e.g., */5 * * * *)';
            valueInput.placeholder = '*/5 * * * *';
        }
    });
}

function openModal(notification = null) {
    const modal = document.getElementById('notification-modal');
    const form = document.getElementById('notification-form');
    const title = document.getElementById('modal-title');

    form.reset();

    if (notification) {
        editingNotificationId = notification.id;
        title.textContent = 'Edit Notification';

        // Populate form
        document.getElementById('name').value = notification.name;
        document.getElementById('symbol').value = notification.symbol;
        document.getElementById('interval').value = notification.interval;
        document.getElementById('chat_id').value = notification.chat_id;
        document.getElementById('schedule_type').value = notification.schedule_type;
        document.getElementById('schedule_value').value = notification.schedule_value;

        // Indicators
        document.querySelector('[name="use_rsi"]').checked = notification.use_rsi;
        document.querySelector('[name="use_macd"]').checked = notification.use_macd;
        document.querySelector('[name="use_sma"]').checked = notification.use_sma;
        document.querySelector('[name="use_bb"]').checked = notification.use_bb;
        document.querySelector('[name="use_volume"]').checked = notification.use_volume;
        document.querySelector('[name="use_atr"]').checked = notification.use_atr;

        // Filters
        document.getElementById('min_score').value = notification.min_score || '';
        document.querySelector('[name="direction_bullish"]').checked = notification.directions.includes('BULLISH');
        document.querySelector('[name="direction_bearish"]').checked = notification.directions.includes('BEARISH');
        document.querySelector('[name="direction_neutral"]').checked = notification.directions.includes('NEUTRAL');

        document.querySelector('[name="active"]').checked = notification.active;
    } else {
        editingNotificationId = null;
        title.textContent = 'Add Notification';
    }

    modal.classList.add('active');
}

function closeModal() {
    const modal = document.getElementById('notification-modal');
    modal.classList.remove('active');
    editingNotificationId = null;
}

async function handleFormSubmit(e) {
    e.preventDefault();

    const formData = new FormData(e.target);

    // Build directions array
    const directions = [];
    if (formData.get('direction_bullish')) directions.push('BULLISH');
    if (formData.get('direction_bearish')) directions.push('BEARISH');
    if (formData.get('direction_neutral')) directions.push('NEUTRAL');

    const data = {
        name: formData.get('name'),
        symbol: formData.get('symbol').toUpperCase(),
        interval: formData.get('interval'),
        chat_id: formData.get('chat_id'),
        schedule_type: formData.get('schedule_type'),
        schedule_value: formData.get('schedule_value'),
        use_rsi: formData.get('use_rsi') === 'on',
        use_macd: formData.get('use_macd') === 'on',
        use_sma: formData.get('use_sma') === 'on',
        use_bb: formData.get('use_bb') === 'on',
        use_volume: formData.get('use_volume') === 'on',
        use_atr: formData.get('use_atr') === 'on',
        min_score: formData.get('min_score') ? parseInt(formData.get('min_score')) : null,
        directions: directions,
        active: formData.get('active') === 'on'
    };

    try {
        let response;
        if (editingNotificationId) {
            response = await fetch(`${API_BASE}/notifications/${editingNotificationId}`, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });
        } else {
            response = await fetch(`${API_BASE}/notifications`, {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });
        }

        if (response.ok) {
            closeModal();
            loadNotifications();
        } else {
            const error = await response.json();
            alert(`Error: ${error.detail || 'Failed to save notification'}`);
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

// Notifications Management
async function loadNotifications() {
    const container = document.getElementById('notifications-list');
    container.innerHTML = '<div class="loading">Loading notifications...</div>';

    try {
        const response = await fetch(`${API_BASE}/notifications`);
        const notifications = await response.json();

        if (notifications.length === 0) {
            container.innerHTML = '<p style="text-align: center; color: #6c757d;">No notifications configured. Click "Add Notification" to get started.</p>';
            return;
        }

        container.innerHTML = notifications.map(n => createNotificationCard(n)).join('');

        // Attach event listeners
        notifications.forEach(n => {
            document.getElementById(`edit-${n.id}`).addEventListener('click', () => openModal(n));
            document.getElementById(`delete-${n.id}`).addEventListener('click', () => deleteNotification(n.id));
            document.getElementById(`test-${n.id}`).addEventListener('click', () => testNotification(n.id));
            document.getElementById(`toggle-${n.id}`).addEventListener('click', () => toggleNotification(n.id));
        });
    } catch (error) {
        container.innerHTML = `<div class="error">Error loading notifications: ${error.message}</div>`;
    }
}

function createNotificationCard(notification) {
    const activeStatus = notification.active ? 'status-active' : 'status-inactive';
    const activeText = notification.active ? 'Active' : 'Inactive';

    let lastStatusBadge = '';
    if (notification.last_status) {
        const statusClass = `status-${notification.last_status}`;
        lastStatusBadge = `<span class="status-badge ${statusClass}">${notification.last_status}</span>`;
    }

    const indicators = [];
    if (notification.use_rsi) indicators.push('RSI');
    if (notification.use_macd) indicators.push('MACD');
    if (notification.use_sma) indicators.push('SMA');
    if (notification.use_bb) indicators.push('BB');
    if (notification.use_volume) indicators.push('VOL');
    if (notification.use_atr) indicators.push('ATR');

    const patternTypes = [];
    if (notification.directions.includes('BULLISH')) patternTypes.push('🟢 Bullish');
    if (notification.directions.includes('BEARISH')) patternTypes.push('🔴 Bearish');
    if (notification.directions.includes('NEUTRAL')) patternTypes.push('⚪ Neutral');

    return `
        <div class="notification-card">
            <div class="notification-header">
                <div class="notification-title">
                    <h3>${notification.name}</h3>
                    <div class="notification-meta">
                        <span class="status-badge ${activeStatus}">${activeText}</span>
                        ${lastStatusBadge}
                    </div>
                </div>
                <div class="notification-actions">
                    <button id="test-${notification.id}" class="btn btn-success btn-sm">🧪 Test</button>
                    <button id="toggle-${notification.id}" class="btn btn-secondary btn-sm">${notification.active ? '⏸' : '▶️'}</button>
                    <button id="edit-${notification.id}" class="btn btn-primary btn-sm">✏️ Edit</button>
                    <button id="delete-${notification.id}" class="btn btn-danger btn-sm">🗑️</button>
                </div>
            </div>

            <div class="notification-body">
                <div class="notification-info">
                    <strong>Symbol</strong>
                    ${notification.symbol}
                </div>
                <div class="notification-info">
                    <strong>Interval</strong>
                    ${notification.interval}
                </div>
                <div class="notification-info">
                    <strong>Schedule</strong>
                    ${notification.schedule_type === 'interval' ? `Every ${notification.schedule_value} min` : notification.schedule_value}
                </div>
                <div class="notification-info">
                    <strong>Pattern Types</strong>
                    ${patternTypes.join(', ')}
                </div>
                <div class="notification-info">
                    <strong>Indicators</strong>
                    ${indicators.join(', ')}
                </div>
            </div>

            <div class="notification-footer">
                ${notification.last_run ? `Last run: ${new Date(notification.last_run).toLocaleString()}` : 'Not run yet'}
                ${notification.last_error ? `<br><span style="color: #dc3545;">Error: ${notification.last_error}</span>` : ''}
            </div>
        </div>
    `;
}

async function deleteNotification(id) {
    if (!confirm('Are you sure you want to delete this notification?')) return;

    try {
        const response = await fetch(`${API_BASE}/notifications/${id}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            loadNotifications();
        } else {
            alert('Failed to delete notification');
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

async function testNotification(id) {
    try {
        const response = await fetch(`${API_BASE}/notifications/${id}/test`, {
            method: 'POST'
        });

        const result = await response.json();
        if (result.status === 'success') {
            alert('Notification sent successfully!');
        } else {
            alert(`Notification failed: ${result.error || 'Unknown error'}`);
        }
        loadNotifications();
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

async function toggleNotification(id) {
    try {
        const response = await fetch(`${API_BASE}/notifications/${id}/toggle`, {
            method: 'POST'
        });

        if (response.ok) {
            loadNotifications();
        } else {
            alert('Failed to toggle notification');
        }
    } catch (error) {
        alert(`Error: ${error.message}`);
    }
}

// Analyzer
function initializeAnalyzer() {
    document.getElementById('analyze-btn').addEventListener('click', async () => {
        const symbol = document.getElementById('analyze-symbol').value.toUpperCase();
        const interval = document.getElementById('analyze-interval').value;
        const resultDiv = document.getElementById('analysis-result');

        if (!symbol) {
            alert('Please enter a symbol');
            return;
        }

        resultDiv.innerHTML = '<div class="loading">Analyzing...</div>';

        try {
            const response = await fetch(`${API_BASE}/analyze/${symbol}?interval=${interval}`);
            const result = await response.json();

            if (result.success) {
                resultDiv.innerHTML = createAnalysisCard(result);
            } else {
                resultDiv.innerHTML = `<div class="error">${result.error}</div>`;
            }
        } catch (error) {
            resultDiv.innerHTML = `<div class="error">Error: ${error.message}</div>`;
        }
    });
}

function createAnalysisCard(analysis) {
    const directionClass = `direction-${analysis.direction.toLowerCase()}`;
    const directionEmoji = analysis.direction === 'BULLISH' ? '🟢' : analysis.direction === 'BEARISH' ? '🔴' : '⚪';

    const patterns = Object.entries(analysis.patterns).map(([name, signal]) => {
        const signalType = signal > 0 ? 'Bullish' : 'Bearish';
        return `<span class="pattern-item">${name.replace('CDL', '')}: ${signalType}</span>`;
    }).join('');

    const indicators = analysis.indicators;

    return `
        <div class="analysis-card">
            <div class="analysis-header">
                <div>
                    <div class="analysis-direction ${directionClass}">
                        ${directionEmoji} ${analysis.direction}
                    </div>
                    <p>Score: ${analysis.score}</p>
                </div>
                <div>
                    <h4>${analysis.symbol}</h4>
                    <p>$${analysis.current_price.toFixed(2)}</p>
                    <p style="font-size: 0.85em; color: #6c757d;">${analysis.timestamp}</p>
                </div>
            </div>

            ${patterns ? `
                <div class="analysis-section">
                    <h3>Patterns Detected</h3>
                    ${patterns}
                </div>
            ` : ''}

            <div class="analysis-section">
                <h3>Technical Indicators</h3>
                <div class="analysis-grid">
                    ${indicators.RSI !== undefined ? `
                        <div class="indicator-item">
                            <strong>RSI</strong>
                            <span>${indicators.RSI.toFixed(2)}</span>
                        </div>
                    ` : ''}
                    ${indicators.MACD !== undefined ? `
                        <div class="indicator-item">
                            <strong>MACD</strong>
                            <span>${indicators.MACD.toFixed(4)}</span>
                        </div>
                    ` : ''}
                    ${indicators.SMA_20 !== undefined ? `
                        <div class="indicator-item">
                            <strong>SMA(20)</strong>
                            <span>$${indicators.SMA_20.toFixed(2)}</span>
                        </div>
                    ` : ''}
                    ${indicators.SMA_50 !== undefined ? `
                        <div class="indicator-item">
                            <strong>SMA(50)</strong>
                            <span>$${indicators.SMA_50.toFixed(2)}</span>
                        </div>
                    ` : ''}
                    ${indicators.BB_Upper !== undefined ? `
                        <div class="indicator-item">
                            <strong>BB Upper</strong>
                            <span>$${indicators.BB_Upper.toFixed(2)}</span>
                        </div>
                    ` : ''}
                    ${indicators.BB_Lower !== undefined ? `
                        <div class="indicator-item">
                            <strong>BB Lower</strong>
                            <span>$${indicators.BB_Lower.toFixed(2)}</span>
                        </div>
                    ` : ''}
                    ${indicators.ATR !== undefined ? `
                        <div class="indicator-item">
                            <strong>ATR</strong>
                            <span>${indicators.ATR.toFixed(4)}</span>
                        </div>
                    ` : ''}
                </div>
            </div>
        </div>
    `;
}

// Scheduler Status
function initializeScheduler() {
    document.getElementById('reload-scheduler-btn').addEventListener('click', async () => {
        try {
            const response = await fetch(`${API_BASE}/scheduler/reload`, {
                method: 'POST'
            });

            if (response.ok) {
                alert('Scheduler reloaded successfully');
                loadSchedulerStatus();
            } else {
                alert('Failed to reload scheduler');
            }
        } catch (error) {
            alert(`Error: ${error.message}`);
        }
    });
}

async function loadSchedulerStatus() {
    const container = document.getElementById('scheduler-status');
    container.innerHTML = '<div class="loading">Loading scheduler status...</div>';

    try {
        const response = await fetch(`${API_BASE}/scheduler/status`);
        const status = await response.json();

        const runningBadge = status.running ?
            '<span class="status-badge status-success">Running</span>' :
            '<span class="status-badge status-error">Stopped</span>';

        let jobsList = '<p>No scheduled jobs</p>';
        if (Object.keys(status.jobs).length > 0) {
            jobsList = Object.entries(status.jobs).map(([jobId, job]) => `
                <div class="status-item">
                    <strong>${jobId}</strong>
                    <div>
                        <div>Next run: ${job.next_run ? new Date(job.next_run).toLocaleString() : 'N/A'}</div>
                        <div style="font-size: 0.85em; color: #6c757d;">${job.trigger}</div>
                    </div>
                </div>
            `).join('');
        }

        container.innerHTML = `
            <div class="status-item">
                <strong>Status</strong>
                ${runningBadge}
            </div>
            <div class="status-item">
                <strong>Jobs Count</strong>
                <span>${status.jobs_count}</span>
            </div>
            <div style="margin-top: 20px;">
                <h3 style="margin-bottom: 10px;">Scheduled Jobs</h3>
                ${jobsList}
            </div>
        `;
    } catch (error) {
        container.innerHTML = `<div class="error">Error loading scheduler status: ${error.message}</div>`;
    }
}
