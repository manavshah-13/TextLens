document.addEventListener('DOMContentLoaded', () => {
    const messageInput = document.getElementById('message-input');
    const charCounter = document.getElementById('char-counter');
    const scanBtn = document.getElementById('scan-btn');
    const clearBtn = document.getElementById('clear-btn');
    const resultDisplay = document.getElementById('result-display');
    const resultVal = document.getElementById('result-val');
    const resultConfidence = document.getElementById('result-confidence');
    
    const recentScansList = document.getElementById('recent-scans-list');
    
    // Character Counter
    messageInput.addEventListener('input', () => {
        const length = messageInput.value.length;
        charCounter.textContent = `${length} / 2000 characters`;
    });

    // Sample Pills
    const samplePills = document.querySelectorAll('.sample-pill');
    samplePills.forEach(pill => {
        pill.addEventListener('click', () => {
            const sampleText = pill.getAttribute('data-text');
            messageInput.value = sampleText;
            // Update character count
            charCounter.textContent = `${sampleText.length} / 2000 characters`;
            // Scroll to the bottom of the textarea or focus
            messageInput.focus();
        });
    });

    // Fetch Scan History from API
    async function fetchHistory() {
        try {
            const res = await fetch('/api/history');
            if (!res.ok) throw new Error('Failed to fetch history');
            const data = await res.ok ? await res.json() : [];
            
            // Clear skeleton/existing list
            recentScansList.innerHTML = '';
            
            if (data.length === 0) {
                recentScansList.innerHTML = `
                    <div style="text-align: center; padding: 24px; color: var(--color-text-muted); font-size: 14px;">
                        No recent scans found.
                    </div>
                `;
                return;
            }

            data.forEach(item => {
                const scanItem = document.createElement('div');
                scanItem.className = 'scan-item';
                
                const isSafe = item.label === 'SAFE';
                const iconSvg = isSafe 
                    ? `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="feather feather-mail"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path><polyline points="22,6 12,13 2,6"></polyline></svg>`
                    : `<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" class="feather feather-alert-circle"><circle cx="12" cy="12" r="10"></circle><line x1="12" y1="8" x2="12" y2="12"></line><line x1="12" y1="16" x2="12.01" y2="16"></line></svg>`;
                
                const labelClass = isSafe ? 'safe' : 'spam';
                
                scanItem.innerHTML = `
                    <div class="scan-icon-container ${labelClass}">
                        ${iconSvg}
                    </div>
                    <div class="scan-details">
                        <span class="scan-title" title="${item.title}">${item.title}</span>
                    </div>
                    <div class="scan-tag ${labelClass}">${item.label}</div>
                `;
                recentScansList.appendChild(scanItem);
            });
        } catch (err) {
            console.error('Error fetching scan history:', err);
            recentScansList.innerHTML = `
                <div style="text-align: center; padding: 24px; color: var(--color-spam-text); font-size: 14px;">
                    Error loading scan history.
                </div>
            `;
        }
    }


    // Scan Button Submission Handler
    scanBtn.addEventListener('click', async () => {
        const text = messageInput.value.trim();
        if (!text) {
            alert('Please paste or type some message content to scan.');
            return;
        }

        // Disable button, show loading
        const originalBtnText = scanBtn.querySelector('.btn-text').textContent;
        scanBtn.querySelector('.btn-text').textContent = 'Scanning...';
        scanBtn.disabled = true;
        
        // Hide previous results
        resultDisplay.classList.add('hidden');

        try {
            const response = await fetch('/api/predict', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ text })
            });

            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.message || 'Error occurred while scanning.');
            }

            const result = await response.json();
            
            // Update results UI
            resultVal.textContent = result.label;
            resultVal.className = `result-val ${result.label.toLowerCase()}`;
            resultConfidence.textContent = `${result.confidence}%`;
            
            // Show result block
            resultDisplay.classList.remove('hidden');
            
            // Fetch history to update right column immediately
            await fetchHistory();
            
        } catch (err) {
            alert(err.message || 'Failed to scan message. Please try again.');
            console.error('Scan Error:', err);
        } finally {
            // Restore button state
            scanBtn.querySelector('.btn-text').textContent = originalBtnText;
            scanBtn.disabled = false;
        }
    });

    // Clear History Handler
    clearBtn.addEventListener('click', async () => {
        if (!confirm('Are you sure you want to clear the entire scan history?')) return;
        
        try {
            const res = await fetch('/api/history/clear', {
                method: 'POST'
            });
            if (!res.ok) throw new Error('Failed to clear history');
            
            // Refresh Dashboard data
            await fetchHistory();
        } catch (err) {
            alert('Error clearing scan history.');
            console.error(err);
        }
    });

    // Initial Dashboard Load
    fetchHistory();
});
