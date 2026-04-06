const API_BASE = '';

let token = localStorage.getItem('token');

const loginView = document.getElementById('login-view');
const dashboardView = document.getElementById('dashboard-view');
const loginForm = document.getElementById('login-form');
const loginError = document.getElementById('login-error');

function showView(viewId) {
    document.querySelectorAll('.view').forEach(el => {
        el.classList.remove('active-view');
    });
    document.getElementById(viewId).classList.add('active-view');
}

if (token) {
    loadDashboard();
}

loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    loginError.textContent = '';
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    const formData = new FormData();
    formData.append('username', email);
    formData.append('password', password);

    try {
        const response = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const data = await response.json();
            throw new Error(data.detail || 'Login failed');
        }

        const data = await response.json();
        token = data.access_token;
        localStorage.setItem('token', token);
        loadDashboard();
    } catch (err) {
        loginError.textContent = err.message;
    }
});

document.getElementById('logout-btn').addEventListener('click', () => {
    localStorage.removeItem('token');
    token = null;
    showView('login-view');
});

async function loadDashboard() {
    showView('dashboard-view');
    
    try {
        const headers = { 'Authorization': `Bearer ${token}` };

        const userRes = await fetch(`${API_BASE}/users/me`, { headers });
        if (!userRes.ok) throw new Error('Session expired');
        const userData = await userRes.json();
        document.getElementById('user-display').textContent = `${userData.name} (${userData.role})`;

        const sumRes = await fetch(`${API_BASE}/dashboard/summary`, { headers });
        const summary = await sumRes.json();
        
        document.getElementById('net-balance').textContent = `$${summary.net_balance.toFixed(2)}`;
        document.getElementById('total-income').textContent = `$${summary.total_income.toFixed(2)}`;
        document.getElementById('total-expenses').textContent = `$${summary.total_expenses.toFixed(2)}`;
        document.getElementById('record-count').textContent = summary.record_count;

        const tbody = document.getElementById('records-body');
        tbody.innerHTML = '';
        summary.recent_records.forEach(record => {
            const tr = document.createElement('tr');
            const dateStr = new Date(record.date).toLocaleDateString();
            
            const badgeClass = record.type === 'income' ? 'type-income' : 'type-expense';
            const amountPrefix = record.type === 'income' ? '+' : '-';
            
            tr.innerHTML = `
                <td>${dateStr}</td>
                <td>${record.category}</td>
                <td><span class="type-badge ${badgeClass}">${record.type}</span></td>
                <td>${amountPrefix}$${record.amount.toFixed(2)}</td>
            `;
            tbody.appendChild(tr);
        });

        if (userData.role === 'analyst' || userData.role === 'admin') {
            const insRes = await fetch(`${API_BASE}/dashboard/insights`, { headers });
            if (insRes.ok) {
                const insights = await insRes.json();
                const container = document.getElementById('insights-content');
                
                let html = '';
                if (insights.top_expense_category.category) {
                    html += `
                        <div class="insight-item">
                            <label>Top Expense Category</label>
                            <div>${insights.top_expense_category.category} ($${insights.top_expense_category.total.toFixed(2)})</div>
                        </div>
                    `;
                }
                if (insights.top_income_category.category) {
                    html += `
                        <div class="insight-item">
                            <label>Top Income Category</label>
                            <div>${insights.top_income_category.category} ($${insights.top_income_category.total.toFixed(2)})</div>
                        </div>
                    `;
                }
                
                html += `
                    <div class="insight-item">
                        <label>Average Transaction</label>
                        <div>$${insights.average_transaction_amount.toFixed(2)}</div>
                    </div>
                `;
                
                container.innerHTML = html;
            }
        } else {
            document.getElementById('insights-content').innerHTML = '<p style="color:var(--text-muted);font-size:0.875rem;">Insights are restricted to Analyst and Admin roles.</p>';
        }

    } catch (err) {
        console.error(err);
        localStorage.removeItem('token');
        token = null;
        showView('login-view');
        loginError.textContent = 'Session expired. Please log in again.';
    }
}
