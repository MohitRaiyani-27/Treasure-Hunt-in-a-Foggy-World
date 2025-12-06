// metrics-dashboard.js
/**
 * Real-time metrics visualization with Chart.js
 */

class MetricsDashboard {
    constructor() {
        this.rewardChart = null;
        this.initChart();
    }

    initChart() {
        const ctx = document.getElementById('rewardChart').getContext('2d');

        this.rewardChart = new Chart(ctx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Episode Reward',
                    data: [],
                    borderColor: '#6366f1',
                    backgroundColor: 'rgba(99, 102, 241, 0.1)',
                    borderWidth: 2,
                    fill: true,
                    tension: 0.4,
                    pointRadius: 3,
                    pointHoverRadius: 6,
                    pointBackgroundColor: '#6366f1',
                    pointBorderColor: '#fff',
                    pointBorderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    },
                    tooltip: {
                        backgroundColor: 'rgba(15, 23, 42, 0.9)',
                        titleColor: '#f1f5f9',
                        bodyColor: '#cbd5e1',
                        borderColor: '#6366f1',
                        borderWidth: 1,
                        padding: 12,
                        displayColors: false,
                        callbacks: {
                            title: (items) => `Episode ${items[0].label}`,
                            label: (item) => `Reward: ${item.parsed.y.toFixed(2)}`
                        }
                    }
                },
                scales: {
                    x: {
                        grid: {
                            color: 'rgba(255, 255, 255, 0.05)',
                            drawBorder: false
                        },
                        ticks: {
                            color: '#94a3b8',
                            maxTicksLimit: 10
                        }
                    },
                    y: {
                        grid: {
                            color: 'rgba(255, 255, 255, 0.05)',
                            drawBorder: false
                        },
                        ticks: {
                            color: '#94a3b8'
                        }
                    }
                },
                interaction: {
                    intersect: false,
                    mode: 'index'
                }
            }
        });
    }

    updateChart(rewardHistory) {
        const labels = rewardHistory.map((_, i) => i + 1);

        this.rewardChart.data.labels = labels;
        this.rewardChart.data.datasets[0].data = rewardHistory;
        this.rewardChart.update('none'); // Update without animation for smooth real-time updates
    }

    updateStats(state) {
        document.getElementById('episodeCount').textContent = state.episode;
        document.getElementById('totalReward').textContent = state.total_reward.toFixed(2);
        document.getElementById('stepCount').textContent = state.step_count;
        document.getElementById('epsilonValue').textContent = state.hyperparameters.epsilon.toFixed(3);
    }

    animateStatChange(elementId, newValue) {
        const element = document.getElementById(elementId);
        element.style.transform = 'scale(1.1)';
        element.style.color = '#14b8a6';

        setTimeout(() => {
            element.style.transform = 'scale(1)';
            element.style.color = '';
        }, 300);
    }
}
