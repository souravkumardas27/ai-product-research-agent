/**
 * Frontend JavaScript for AI Product Research System
 * Handles API communication and real-time updates
 */

const API_BASE_URL = window.location.origin;

let currentSessionId = null;
let eventSource = null;

// DOM Elements
const researchForm = document.getElementById('researchForm');
const inputSection = document.getElementById('inputSection');
const progressSection = document.getElementById('progressSection');
const resultsSection = document.getElementById('resultsSection');
const submitBtn = document.getElementById('submitBtn');
const newResearchBtn = document.getElementById('newResearchBtn');

// Progress elements
const progressBar = document.getElementById('progressBar');
const progressPhase = document.getElementById('progressPhase');
const progressPercent = document.getElementById('progressPercent');

// Results element
const resultsContent = document.getElementById('resultsContent');

// Form submission
researchForm.addEventListener('submit', async (e) => {
    e.preventDefault();

    const productIdea = document.getElementById('productIdea').value;
    const productType = document.getElementById('productType').value;
    const targetMarket = document.getElementById('targetMarket').value;
    const enableRefinement = document.getElementById('enableRefinement').checked;

    await startResearch({
        product_idea: productIdea,
        product_type: productType,
        target_market: targetMarket,
        enable_refinement: enableRefinement
    });
});

// New research button
newResearchBtn.addEventListener('click', () => {
    resetUI();
});

// Start research
async function startResearch(data) {
    try {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Starting...';

        const response = await fetch(`${API_BASE_URL}/api/research`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        if (!response.ok) {
            throw new Error('Failed to start research');
        }

        const result = await response.json();
        currentSessionId = result.session_id;

        // Show progress section
        inputSection.classList.add('hidden');
        progressSection.classList.remove('hidden');

        // Start streaming progress updates
        streamProgress(currentSessionId);

    } catch (error) {
        console.error('Error starting research:', error);
        alert('Failed to start research. Please try again.');
        submitBtn.disabled = false;
        submitBtn.textContent = 'Start Research Analysis';
    }
}

// Stream progress updates
function streamProgress(sessionId) {
    eventSource = new EventSource(`${API_BASE_URL}/api/research/${sessionId}/stream`);

    eventSource.onmessage = (event) => {
        const data = JSON.parse(event.data);

        updateProgress(data);

        if (data.status === 'completed') {
            eventSource.close();
            loadResults(sessionId);
        } else if (data.status === 'failed') {
            eventSource.close();
            showError('Research failed. Please try again.');
        }
    };

    eventSource.onerror = (error) => {
        console.error('EventSource error:', error);
        eventSource.close();

        // Fallback to polling
        pollProgress(sessionId);
    };
}

// Fallback polling
async function pollProgress(sessionId) {
    const pollInterval = setInterval(async () => {
        try {
            const response = await fetch(`${API_BASE_URL}/api/research/${sessionId}/status`);
            const data = await response.json();

            updateProgress(data);

            if (data.status === 'completed') {
                clearInterval(pollInterval);
                loadResults(sessionId);
            } else if (data.status === 'failed') {
                clearInterval(pollInterval);
                showError('Research failed. Please try again.');
            }
        } catch (error) {
            console.error('Polling error:', error);
        }
    }, 2000);
}

// Update progress UI
function updateProgress(data) {
    const { status, progress, phase } = data;

    // Update progress bar
    progressBar.style.width = `${progress}%`;
    progressPercent.textContent = `${progress}%`;

    // Update phase text
    const phaseText = formatPhase(phase);
    progressPhase.textContent = phaseText;

    // Update agent status indicators
    updateAgentStatus(phase);
}

// Format phase text
function formatPhase(phase) {
    const phaseMap = {
        'initializing': 'Initializing research workflow...',
        'market_research_complete': 'Analyzing market and competitors...',
        'analysis_complete': 'Generating pricing and technical analysis...',
        'complete': 'Finalizing comprehensive report...'
    };

    return phaseMap[phase] || 'Processing...';
}

// Update agent status indicators
function updateAgentStatus(phase) {
    const statusMap = {
        'market_research_complete': ['market', 'competitor'],
        'analysis_complete': ['market', 'competitor', 'pricing', 'technical', 'prototype'],
        'complete': ['market', 'competitor', 'pricing', 'technical', 'prototype', 'aggregator']
    };

    const completedAgents = statusMap[phase] || [];

    ['market', 'competitor', 'pricing', 'technical', 'prototype', 'aggregator'].forEach(agent => {
        const indicator = document.getElementById(`status-${agent}`);
        if (indicator) {
            if (completedAgents.includes(agent)) {
                indicator.className = 'status-indicator status-complete';
            } else {
                indicator.className = 'status-indicator status-pending';
            }
        }
    });
}

// Load results
async function loadResults(sessionId) {
    try {
        const response = await fetch(`${API_BASE_URL}/api/research/${sessionId}/results`);

        if (!response.ok) {
            throw new Error('Failed to load results');
        }

        const results = await response.json();

        displayResults(results);

        // Show results section
        progressSection.classList.add('hidden');
        resultsSection.classList.remove('hidden');

    } catch (error) {
        console.error('Error loading results:', error);
        showError('Failed to load results.');
    }
}

// Display results
function displayResults(results) {
    const finalReport = results.final_report || {};

    let html = '';

    // Executive Summary
    if (finalReport.executive_summary) {
        html += `
            <div class="bg-indigo-50 border-l-4 border-indigo-600 p-6 rounded-lg">
                <h3 class="text-lg font-semibold text-indigo-900 mb-2">Executive Summary</h3>
                <p class="text-gray-700">${finalReport.executive_summary}</p>
            </div>
        `;
    }

    // Viability Score
    if (finalReport.overall_viability_score !== undefined) {
        const score = (finalReport.overall_viability_score * 100).toFixed(0);
        const scoreColor = score >= 70 ? 'green' : score >= 50 ? 'yellow' : 'red';

        html += `
            <div class="bg-white border border-gray-200 p-6 rounded-lg">
                <h3 class="text-lg font-semibold text-gray-900 mb-4">Viability Assessment</h3>
                <div class="flex items-center justify-between">
                    <span class="text-gray-700">Overall Viability Score</span>
                    <span class="text-3xl font-bold text-${scoreColor}-600">${score}%</span>
                </div>
                <div class="mt-4">
                    <span class="text-gray-700">Recommendation: </span>
                    <span class="font-semibold text-gray-900">${finalReport.recommendation || 'N/A'}</span>
                </div>
            </div>
        `;
    }

    // Key Sections
    const sections = [
        { key: 'market_opportunity', title: 'Market Opportunity' },
        { key: 'competitive_analysis', title: 'Competitive Analysis' },
        { key: 'business_model', title: 'Business Model' },
        { key: 'technical_strategy', title: 'Technical Strategy' }
    ];

    sections.forEach(section => {
        if (finalReport[section.key]) {
            html += `
                <div class="bg-white border border-gray-200 p-6 rounded-lg">
                    <h3 class="text-lg font-semibold text-gray-900 mb-4">${section.title}</h3>
                    <pre class="text-sm text-gray-700 whitespace-pre-wrap">${JSON.stringify(finalReport[section.key], null, 2)}</pre>
                </div>
            `;
        }
    });

    // Metrics
    if (results.metrics) {
        html += `
            <div class="bg-gray-50 border border-gray-200 p-6 rounded-lg">
                <h3 class="text-lg font-semibold text-gray-900 mb-4">Execution Metrics</h3>
                <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <div>
                        <p class="text-sm text-gray-600">Duration</p>
                        <p class="text-xl font-semibold text-gray-900">${results.metrics.duration_seconds.toFixed(1)}s</p>
                    </div>
                    <div>
                        <p class="text-sm text-gray-600">Agents</p>
                        <p class="text-xl font-semibold text-gray-900">${results.metrics.agents_executed}</p>
                    </div>
                    <div>
                        <p class="text-sm text-gray-600">Parallel Tasks</p>
                        <p class="text-xl font-semibold text-gray-900">${results.metrics.parallel_tasks}</p>
                    </div>
                    <div>
                        <p class="text-sm text-gray-600">Status</p>
                        <p class="text-xl font-semibold text-green-600">${results.metrics.success ? 'Success' : 'Failed'}</p>
                    </div>
                </div>
            </div>
        `;
    }

    resultsContent.innerHTML = html;
}

// Show error
function showError(message) {
    progressSection.classList.add('hidden');
    resultsSection.classList.remove('hidden');

    resultsContent.innerHTML = `
        <div class="bg-red-50 border-l-4 border-red-600 p-6 rounded-lg">
            <h3 class="text-lg font-semibold text-red-900 mb-2">Error</h3>
            <p class="text-red-700">${message}</p>
        </div>
    `;
}

// Reset UI
function resetUI() {
    inputSection.classList.remove('hidden');
    progressSection.classList.add('hidden');
    resultsSection.classList.add('hidden');

    submitBtn.disabled = false;
    submitBtn.textContent = 'Start Research Analysis';

    progressBar.style.width = '0%';
    progressPercent.textContent = '0%';
    progressPhase.textContent = 'Initializing...';

    resultsContent.innerHTML = '';

    if (eventSource) {
        eventSource.close();
        eventSource = null;
    }

    currentSessionId = null;
}

// Check system health on load
window.addEventListener('load', async () => {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();

        if (data.status === 'healthy') {
            document.getElementById('systemStatus').textContent = 'Ready';
            document.getElementById('systemStatus').className = 'ml-2 px-3 py-1 bg-green-100 text-green-800 rounded-full';
        }
    } catch (error) {
        console.error('Health check failed:', error);
        document.getElementById('systemStatus').textContent = 'Offline';
        document.getElementById('systemStatus').className = 'ml-2 px-3 py-1 bg-red-100 text-red-800 rounded-full';
    }
});
