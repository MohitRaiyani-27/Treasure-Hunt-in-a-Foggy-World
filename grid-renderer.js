// grid-renderer.js
/**
 * Canvas-based grid renderer with smooth animations and visual effects
 */

class GridRenderer {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.gridSize = 6;
        this.cellSize = 0;
        this.agentPos = [0, 0];
        this.targetPos = null;
        this.animationProgress = 0;
        this.particles = [];

        // Colors
        this.colors = {
            empty: '#1e293b',
            fog: '#334155',
            obstacle: '#0f172a',
            treasure: '#fbbf24',
            fake: '#f87171',
            agent: '#6366f1',
            path: '#14b8a6',
            visited: '#475569'
        };

        this.resize();
        window.addEventListener('resize', () => this.resize());
    }

    resize() {
        const container = this.canvas.parentElement;
        this.canvas.width = container.clientWidth;
        this.canvas.height = 600;
        this.cellSize = Math.min(
            this.canvas.width / this.gridSize,
            this.canvas.height / this.gridSize
        );
    }

    render(state) {
        if (!state) return;

        this.gridSize = state.grid_size || 6;
        this.resize();

        // Clear canvas
        this.ctx.fillStyle = '#0f172a';
        this.ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

        // Draw grid
        this.drawGrid(state.grid, state.fog);

        // Draw path if exists
        if (state.path && state.path.length > 0) {
            this.drawPath(state.path);
        }

        // Draw agent with animation
        this.drawAgent(state.agent_pos);

        // Draw particles
        this.updateParticles();
    }

    drawGrid(grid, fog) {
        for (let i = 0; i < this.gridSize; i++) {
            for (let j = 0; j < this.gridSize; j++) {
                const x = j * this.cellSize;
                const y = i * this.cellSize;

                // Draw cell background
                if (fog[i][j] === 1) {
                    // Fogged cell
                    this.ctx.fillStyle = this.colors.fog;
                    this.ctx.fillRect(x, y, this.cellSize, this.cellSize);

                    // Add fog pattern
                    this.ctx.fillStyle = 'rgba(255, 255, 255, 0.05)';
                    for (let k = 0; k < 3; k++) {
                        this.ctx.fillRect(
                            x + Math.random() * this.cellSize,
                            y + Math.random() * this.cellSize,
                            5, 5
                        );
                    }
                } else {
                    // Visible cell
                    const cellValue = grid[i][j];

                    if (cellValue === -1) {
                        // Obstacle
                        this.ctx.fillStyle = this.colors.obstacle;
                        this.ctx.fillRect(x, y, this.cellSize, this.cellSize);

                        // Add texture
                        this.ctx.strokeStyle = '#1e293b';
                        this.ctx.lineWidth = 2;
                        this.ctx.strokeRect(x + 5, y + 5, this.cellSize - 10, this.cellSize - 10);
                    } else if (cellValue === 2) {
                        // Treasure
                        this.drawTreasure(x, y);
                    } else if (cellValue === 3) {
                        // Fake treasure
                        this.drawFakeTreasure(x, y);
                    } else {
                        // Empty explored cell
                        this.ctx.fillStyle = this.colors.empty;
                        this.ctx.fillRect(x, y, this.cellSize, this.cellSize);
                    }
                }

                // Draw grid lines
                this.ctx.strokeStyle = 'rgba(255, 255, 255, 0.1)';
                this.ctx.lineWidth = 1;
                this.ctx.strokeRect(x, y, this.cellSize, this.cellSize);
            }
        }
    }

    drawTreasure(x, y) {
        const centerX = x + this.cellSize / 2;
        const centerY = y + this.cellSize / 2;
        const size = this.cellSize * 0.6;

        // Glow effect
        const gradient = this.ctx.createRadialGradient(
            centerX, centerY, 0,
            centerX, centerY, size / 2
        );
        gradient.addColorStop(0, '#fbbf24');
        gradient.addColorStop(0.7, '#f59e0b');
        gradient.addColorStop(1, '#d97706');

        this.ctx.fillStyle = gradient;
        this.ctx.beginPath();
        this.ctx.arc(centerX, centerY, size / 2, 0, Math.PI * 2);
        this.ctx.fill();

        // Sparkle
        this.ctx.fillStyle = '#fff';
        this.ctx.beginPath();
        this.ctx.arc(centerX - size / 6, centerY - size / 6, size / 10, 0, Math.PI * 2);
        this.ctx.fill();
    }

    drawFakeTreasure(x, y) {
        const centerX = x + this.cellSize / 2;
        const centerY = y + this.cellSize / 2;
        const size = this.cellSize * 0.6;

        // Red gradient
        const gradient = this.ctx.createRadialGradient(
            centerX, centerY, 0,
            centerX, centerY, size / 2
        );
        gradient.addColorStop(0, '#f87171');
        gradient.addColorStop(0.7, '#ef4444');
        gradient.addColorStop(1, '#dc2626');

        this.ctx.fillStyle = gradient;
        this.ctx.beginPath();
        this.ctx.arc(centerX, centerY, size / 2, 0, Math.PI * 2);
        this.ctx.fill();

        // X mark
        this.ctx.strokeStyle = '#fff';
        this.ctx.lineWidth = 3;
        this.ctx.beginPath();
        this.ctx.moveTo(centerX - size / 4, centerY - size / 4);
        this.ctx.lineTo(centerX + size / 4, centerY + size / 4);
        this.ctx.moveTo(centerX + size / 4, centerY - size / 4);
        this.ctx.lineTo(centerX - size / 4, centerY + size / 4);
        this.ctx.stroke();
    }

    drawAgent(pos) {
        const [row, col] = pos;
        const centerX = col * this.cellSize + this.cellSize / 2;
        const centerY = row * this.cellSize + this.cellSize / 2;
        const radius = this.cellSize * 0.35;

        // Glow effect
        const glowGradient = this.ctx.createRadialGradient(
            centerX, centerY, 0,
            centerX, centerY, radius * 1.5
        );
        glowGradient.addColorStop(0, 'rgba(99, 102, 241, 0.6)');
        glowGradient.addColorStop(1, 'rgba(99, 102, 241, 0)');

        this.ctx.fillStyle = glowGradient;
        this.ctx.beginPath();
        this.ctx.arc(centerX, centerY, radius * 1.5, 0, Math.PI * 2);
        this.ctx.fill();

        // Agent body
        const gradient = this.ctx.createRadialGradient(
            centerX, centerY, 0,
            centerX, centerY, radius
        );
        gradient.addColorStop(0, '#818cf8');
        gradient.addColorStop(1, '#6366f1');

        this.ctx.fillStyle = gradient;
        this.ctx.beginPath();
        this.ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
        this.ctx.fill();

        // Highlight
        this.ctx.fillStyle = 'rgba(255, 255, 255, 0.4)';
        this.ctx.beginPath();
        this.ctx.arc(centerX - radius / 3, centerY - radius / 3, radius / 3, 0, Math.PI * 2);
        this.ctx.fill();
    }

    drawPath(path) {
        if (path.length === 0) return;

        this.ctx.strokeStyle = this.colors.path;
        this.ctx.lineWidth = 3;
        this.ctx.setLineDash([5, 5]);

        this.ctx.beginPath();
        for (let i = 0; i < path.length; i++) {
            const [row, col] = path[i];
            const x = col * this.cellSize + this.cellSize / 2;
            const y = row * this.cellSize + this.cellSize / 2;

            if (i === 0) {
                this.ctx.moveTo(x, y);
            } else {
                this.ctx.lineTo(x, y);
            }
        }
        this.ctx.stroke();
        this.ctx.setLineDash([]);
    }

    createTreasureParticles(pos) {
        const [row, col] = pos;
        const centerX = col * this.cellSize + this.cellSize / 2;
        const centerY = row * this.cellSize + this.cellSize / 2;

        for (let i = 0; i < 20; i++) {
            this.particles.push({
                x: centerX,
                y: centerY,
                vx: (Math.random() - 0.5) * 5,
                vy: (Math.random() - 0.5) * 5,
                life: 1.0,
                color: '#fbbf24'
            });
        }
    }

    updateParticles() {
        this.particles = this.particles.filter(p => p.life > 0);

        for (let particle of this.particles) {
            particle.x += particle.vx;
            particle.y += particle.vy;
            particle.vy += 0.2; // gravity
            particle.life -= 0.02;

            this.ctx.fillStyle = `rgba(251, 191, 36, ${particle.life})`;
            this.ctx.beginPath();
            this.ctx.arc(particle.x, particle.y, 3, 0, Math.PI * 2);
            this.ctx.fill();
        }
    }
}
