document.addEventListener('DOMContentLoaded', () => {
    // Check API Connection
    checkConnection();

    // DOM Elements
    const form = document.getElementById('order-form');
    const sideTabs = document.querySelectorAll('.side-tabs .tab-btn');
    const typeTabs = document.querySelectorAll('.type-tabs .tab-btn');
    const sideInput = document.getElementById('order-side');
    const typeInput = document.getElementById('order-type');
    
    const priceGroup = document.getElementById('group-price');
    const stopPriceGroup = document.getElementById('group-stop-price');
    const submitBtn = document.getElementById('submit-btn');
    const btnText = submitBtn.querySelector('.btn-text');
    const btnLoader = document.getElementById('btn-loader');
    
    // Switch Side (Buy/Sell)
    sideTabs.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const side = e.target.dataset.value;
            sideTabs.forEach(t => t.classList.remove('active'));
            e.target.classList.add('active');
            sideInput.value = side;
            
            // Update button styles
            submitBtn.className = 'btn-primary ' + (side === 'BUY' ? 'buy-action' : 'sell-action');
            updateButtonText();
        });
    });
    
    // Switch Order Type
    typeTabs.forEach(btn => {
        btn.addEventListener('click', (e) => {
            const type = e.target.dataset.value;
            typeTabs.forEach(t => t.classList.remove('active'));
            e.target.classList.add('active');
            typeInput.value = type;
            
            // Toggle input visibility
            if (type === 'MARKET') {
                priceGroup.style.display = 'none';
                stopPriceGroup.style.display = 'none';
            } else if (type === 'LIMIT') {
                priceGroup.style.display = 'block';
                stopPriceGroup.style.display = 'none';
            } else if (type === 'STOP_LIMIT') {
                priceGroup.style.display = 'block';
                stopPriceGroup.style.display = 'block';
            }
            updateButtonText();
        });
    });

    const updateButtonText = () => {
        btnText.textContent = `Place ${sideInput.value} ${typeInput.value} Order`;
    };

    // Logging function
    const consoleOutput = document.getElementById('console-output');
    const log = (msg, type = 'system') => {
        const time = new Date().toLocaleTimeString();
        const div = document.createElement('div');
        div.className = `log-entry ${type}`;
        div.innerHTML = `<span class="timestamp">[${time}]</span> <span class="message">${msg}</span>`;
        consoleOutput.appendChild(div);
        consoleOutput.scrollTop = consoleOutput.scrollHeight;
    };

    async function checkConnection() {
        try {
            const res = await fetch('/api/test_connection');
            const data = await res.json();
            const statusDiv = document.getElementById('network-status');
            
            if (data.success) {
                log('Connected to Binance Testnet ✅', 'success');
                statusDiv.innerHTML = '<div class="status-indicator"></div><span>Testnet Online</span>';
                submitBtn.disabled = false;
            } else {
                log('Failed to connect to Testnet ❌', 'error');
                statusDiv.innerHTML = '<div class="status-indicator" style="background:#ff1744;box-shadow:none;animation:none"></div><span style="color:#ff1744">Offline</span>';
            }
        } catch (err) {
            log('Server not reachable. Is app.py running?', 'error');
        }
    }

    // Form Submission
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const payload = {
            symbol: document.getElementById('symbol').value.toUpperCase(),
            side: sideInput.value,
            type: typeInput.value,
            qty: parseFloat(document.getElementById('quantity').value)
        };
        
        if (typeInput.value === 'LIMIT' || typeInput.value === 'STOP_LIMIT') {
            payload.price = parseFloat(document.getElementById('price').value);
        }
        if (typeInput.value === 'STOP_LIMIT') {
            payload.stopPrice = parseFloat(document.getElementById('stopPrice').value);
        }

        // Loading state
        submitBtn.disabled = true;
        btnText.style.display = 'none';
        btnLoader.style.display = 'block';
        
        log(`Sending ${payload.side} order request for ${payload.symbol}...`, 'system');

        try {
            const response = await fetch('/api/order', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            
            const result = await response.json();
            
            if (result.success) {
                log(`Order executed! ID: ${result.data.order_id}`, 'success');
                displayResult(result.data);
            } else {
                log(`Error: ${result.error}`, 'error');
                document.getElementById('result-display').style.display = 'none';
            }
        } catch (err) {
            log(`Exception: ${err.message}`, 'error');
        } finally {
            // Restore button
            submitBtn.disabled = false;
            btnText.style.display = 'inline-block';
            btnLoader.style.display = 'none';
        }
    });

    const displayResult = (data) => {
        const resDiv = document.getElementById('result-display');
        resDiv.style.display = 'block';
        
        document.getElementById('res-badge').textContent = data.status || 'FILLED';
        document.getElementById('res-id').textContent = `Order #${data.order_id}`;
        document.getElementById('res-symbol').textContent = data.symbol;
        
        const sideEl = document.getElementById('res-side');
        sideEl.textContent = data.side;
        sideEl.style.color = data.side === 'BUY' ? 'var(--accent-buy)' : 'var(--accent-sell)';
        
        document.getElementById('res-type').textContent = data.type;
        document.getElementById('res-qty').textContent = data.quantity.toFixed(4);
        document.getElementById('res-exec').textContent = data.executed.toFixed(4);
        
        let priceText = '$' + (data.avg_price > 0 ? data.avg_price.toFixed(2) : (data.limit_price || 0));
        document.getElementById('res-price').textContent = priceText;
        
        // Pulse animation on update
        resDiv.animate([
            { transform: 'scale(0.98)', opacity: 0.5 },
            { transform: 'scale(1)', opacity: 1 }
        ], { duration: 300, easing: 'ease-out' });
    };
});
