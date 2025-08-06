// Dashboard functionality
import { MatchAPI } from './services/matchAPI.js';

export class Dashboard {
    constructor() {
        this.matches = [];

        this.initializeElements();
        this.loadData();
    }

    initializeElements() {
        // Preview elements only (removed stat elements)
        this.recentMatchesEl = document.getElementById('recentMatchesList');
    }

    async loadData() {
        try {
            // Load only matches
            const matches = await MatchAPI.getMatches();

            this.matches = matches;

            // Only render recent matches (removed updateStats call)
            this.renderRecentMatches();

        } catch (error) {
            console.error('Error loading dashboard data:', error);
            this.showError('Failed to load dashboard data');
        }
    }

    renderRecentMatches() {
        if (this.matches.length === 0) {
            this.recentMatchesEl.innerHTML = '<div class="no-data">No matches yet</div>';
            return;
        }

        // Show most recent 5 matches
        const recentMatches = this.matches
            .sort((a, b) => b.id - a.id) // Assuming higher ID means more recent
            .slice(0, 5);

        this.recentMatchesEl.innerHTML = recentMatches.map(match => {
            const setsWon = match.sets_won || {};
            const scoreDisplay = match.winner ?
                `${setsWon[match.winner.id] || 0}-${setsWon[match.player1.id === match.winner.id ? match.player2.id : match.player1.id] || 0}` :
                'No result';

            return `
                <div class="match-preview-card">
                    <div class="match-preview-players">
                        <span class="${match.winner && match.winner.id === match.player1.id ? 'winner' : ''}">${this.escapeHtml(match.player1.name)}</span>
                        <span class="vs">vs</span>
                        <span class="${match.winner && match.winner.id === match.player2.id ? 'winner' : ''}">${this.escapeHtml(match.player2.name)}</span>
                    </div>
                    <div class="match-preview-result">
                        ${match.winner ? `🏆 ${this.escapeHtml(match.winner.name)} (${scoreDisplay})` : 'In progress'}
                    </div>
                    <div class="match-preview-format">Best of ${match.best_of}</div>
                </div>
            `;
        }).join('');
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    showError(message) {
        console.error(message);
        // Could add a toast notification or error display here
    }
}

// Initialize dashboard when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.dashboard = new Dashboard();
});
