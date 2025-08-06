// Matches page functionality
import { MatchAPI } from './services/matchAPI.js';
import { PlayerAPI } from './services/playerAPI.js';
import { PointByPointSimulator } from './PointByPointSimulator.js';

export class MatchManager {
    constructor() {
        this.players = [];
        this.matches = [];
        this.filteredMatches = [];
        this.pointByPointSimulator = null;

        this.initializeElements();
        this.setupEventListeners();
        this.loadData();
    }

    initializeElements() {
        // Tab elements
        this.tabBtns = document.querySelectorAll('.tab-btn');
        this.tabContents = document.querySelectorAll('.tab-content');

        // Traditional form elements
        this.matchForm = document.getElementById('matchForm');
        this.player1Select = document.getElementById('player1Select');
        this.player2Select = document.getElementById('player2Select');
        this.bestOfInputs = document.querySelectorAll('input[name="bestOf"]');
        this.simulateBtn = document.getElementById('simulateBtn');

        // Error elements
        this.player1Error = document.getElementById('player1Error');
        this.player2Error = document.getElementById('player2Error');
        this.bestOfError = document.getElementById('bestOfError');
        this.matchSuccessMessage = document.getElementById('matchSuccessMessage');

        // Filter elements
        this.playerFilter = document.getElementById('playerFilter');
        this.formatFilter = document.getElementById('formatFilter');
        this.resultFilter = document.getElementById('resultFilter');

        // Display elements
        this.matchesList = document.getElementById('matchesList');
        this.gameBreakdown = document.getElementById('gameBreakdown');
        this.gameBreakdownContent = document.getElementById('gameBreakdownContent');
    }

    setupEventListeners() {
        // Tab switching
        this.tabBtns.forEach(btn => {
            btn.addEventListener('click', () => this.switchTab(btn.dataset.tab));
        });

        // Traditional form events
        this.matchForm.addEventListener('submit', (e) => this.handleMatchSubmit(e));
        this.player1Select.addEventListener('change', () => this.updatePlayer2Options());

        // Filter events
        this.playerFilter.addEventListener('change', () => this.filterMatches());
        this.formatFilter.addEventListener('change', () => this.filterMatches());
        this.resultFilter.addEventListener('change', () => this.filterMatches());

        // Handle URL hash for direct navigation to simulate section
        if (window.location.hash === '#simulate') {
            setTimeout(() => {
                document.getElementById('simulateSection').scrollIntoView({ behavior: 'smooth' });
            }, 100);
        }
    }

    switchTab(tabName) {
        // Update tab buttons
        this.tabBtns.forEach(btn => {
            btn.classList.toggle('active', btn.dataset.tab === tabName);
        });

        // Update tab content - remove inline styles and use CSS classes
        this.tabContents.forEach(content => {
            if (content.id === `${tabName}Tab`) {
                content.classList.add('active');
                content.style.display = 'block'; // Override any inline display: none
            } else {
                content.classList.remove('active');
                content.style.display = 'none';
            }
        });

        // Initialize point-by-point simulator when switching to either simulation tab
        if ((tabName === 'pointByPoint' || tabName === 'resume') && !this.pointByPointSimulator) {
            this.pointByPointSimulator = new PointByPointSimulator();
        }

        // Load in-progress matches when switching to resume tab
        if (tabName === 'resume') {
            // Ensure we have the simulator and then activate resume functionality
            if (this.pointByPointSimulator) {
                this.pointByPointSimulator.onResumeTabActivated();
            }
        }

        // Load match history when switching to history tab
        if (tabName === 'history') {
            this.filterMatches();
        }
    }

    async loadData() {
        try {
            const [players, matches] = await Promise.all([
                PlayerAPI.getPlayers(),
                MatchAPI.getMatches()
            ]);

            this.players = players;
            this.matches = matches;

            this.populatePlayerSelects();
            this.populateFilters();
            this.filterMatches();

            // Initialize point-by-point simulator if tab is active
            if (document.getElementById('pointByPointTab').classList.contains('active')) {
                this.pointByPointSimulator = new PointByPointSimulator();
            }

        } catch (error) {
            console.error('Error loading data:', error);
            this.showError('Failed to load data');
        }
    }

    async handleMatchSubmit(e) {
        e.preventDefault();

        // Clear previous errors
        this.hideMatchError('player1');
        this.hideMatchError('player2');
        this.hideMatchError('bestOf');

        const player1Id = parseInt(this.player1Select.value);
        const player2Id = parseInt(this.player2Select.value);
        const bestOf = parseInt(this.getSelectedBestOf());

        // Validation
        let hasErrors = false;

        if (!player1Id) {
            this.showMatchError('player1', 'Please select Player 1');
            hasErrors = true;
        }

        if (!player2Id) {
            this.showMatchError('player2', 'Please select Player 2');
            hasErrors = true;
        }

        if (!bestOf || (bestOf !== 3 && bestOf !== 5)) {
            this.showMatchError('bestOf', 'Please select match format');
            hasErrors = true;
        }

        if (player1Id && player2Id && player1Id === player2Id) {
            this.showMatchError('player2', 'Players must be different');
            hasErrors = true;
        }

        if (hasErrors) return;

        try {
            this.simulateBtn.disabled = true;
            this.simulateBtn.textContent = 'Simulating...';

            const result = await MatchAPI.createMatch(player1Id, player2Id, bestOf);

            this.showMatchSuccess('Match simulated successfully!');
            this.displayGameBreakdown(result.data);
            this.resetMatchForm();
            this.loadData(); // Reload to show new match

        } catch (error) {
            console.error('Error creating match:', error);
            this.showMatchError('player1', 'Failed to create match. Please try again.');
        } finally {
            this.simulateBtn.disabled = false;
            this.simulateBtn.textContent = '🎾 Simulate Match';
        }
    }

    populatePlayerSelects() {
        // Clear existing options
        this.player1Select.innerHTML = '<option value="">Select Player 1...</option>';
        this.player2Select.innerHTML = '<option value="">Select Player 2...</option>';

        // Add players to both selects
        this.players.forEach(player => {
            const option1 = document.createElement('option');
            option1.value = player.id;
            option1.textContent = `${player.name} (${player.country})`;
            this.player1Select.appendChild(option1);

            const option2 = document.createElement('option');
            option2.value = player.id;
            option2.textContent = `${player.name} (${player.country})`;
            this.player2Select.appendChild(option2);
        });
    }

    updatePlayer2Options() {
        const selectedPlayer1Id = parseInt(this.player1Select.value);

        // Reset player 2 select
        this.player2Select.innerHTML = '<option value="">Select Player 2...</option>';

        // Add all players except the selected player 1
        this.players.forEach(player => {
            if (player.id !== selectedPlayer1Id) {
                const option = document.createElement('option');
                option.value = player.id;
                option.textContent = `${player.name} (${player.country})`;
                this.player2Select.appendChild(option);
            }
        });
    }

    populateFilters() {
        // Populate player filter with all unique players from matches
        const playersInMatches = new Set();
        this.matches.forEach(match => {
            playersInMatches.add(JSON.stringify({ id: match.player1.id, name: match.player1.name }));
            playersInMatches.add(JSON.stringify({ id: match.player2.id, name: match.player2.name }));
        });

        this.playerFilter.innerHTML = '<option value="">All Players</option>';
        Array.from(playersInMatches)
            .map(p => JSON.parse(p))
            .sort((a, b) => a.name.localeCompare(b.name))
            .forEach(player => {
                const option = document.createElement('option');
                option.value = player.id;
                option.textContent = player.name;
                this.playerFilter.appendChild(option);
            });
    }

    filterMatches() {
        const playerFilter = this.playerFilter.value;
        const formatFilter = this.formatFilter.value;
        const resultFilter = this.resultFilter.value;

        this.filteredMatches = this.matches.filter(match => {
            const matchesPlayer = !playerFilter ||
                match.player1.id.toString() === playerFilter ||
                match.player2.id.toString() === playerFilter;

            const matchesFormat = !formatFilter || match.best_of.toString() === formatFilter;

            const matchesResult = !resultFilter || this.matchesResultFilter(match, resultFilter);

            return matchesPlayer && matchesFormat && matchesResult;
        });

        this.renderMatches();
    }

    matchesResultFilter(match, filter) {
        switch (filter) {
            case 'tiebreak':
                return match.sets && match.sets.some(set => set.tiebreak);
            case 'straight':
                return match.sets && match.sets.every(set => !set.tiebreak);
            default:
                return true;
        }
    }

    renderMatches() {
        if (this.filteredMatches.length === 0) {
            this.matchesList.innerHTML = '<div class="no-matches">No matches found matching your criteria.</div>';
            return;
        }

        this.matchesList.innerHTML = this.filteredMatches.map(match => {
            const setsWon = match.sets_won || {};
            const scoreDisplay = match.winner ?
                `${setsWon[match.winner.id] || 0}-${setsWon[match.player1.id === match.winner.id ? match.player2.id : match.player1.id] || 0}` :
                'No result';

            // Create detailed set-by-set breakdown
            const setBreakdown = match.sets && match.sets.length > 0 ?
                match.sets.map((set, index) => {
                    const setNumber = index + 1;
                    const setWinner = set.winner ? set.winner.name : 'Unknown';
                    const gamesWon = set.games_won || {};
                    const player1Games = gamesWon[match.player1.id] || 0;
                    const player2Games = gamesWon[match.player2.id] || 0;

                    // Show tiebreak score if applicable
                    let gameScore = `${player1Games}-${player2Games}`;
                    if (set.tiebreak && set.winner) {
                        const tiebreakPoints = set.tiebreak.points_won || {};
                        const winnerPoints = tiebreakPoints[set.winner.id] || 0;
                        const loserPoints = tiebreakPoints[set.winner.id === match.player1.id ? match.player2.id : match.player1.id] || 0;

                        if (set.winner.id === match.player1.id) {
                            gameScore = `7-6(${loserPoints})`;
                        } else {
                            gameScore = `6-7(${loserPoints})`;
                        }
                    }

                    return `Set ${setNumber}: ${gameScore}${set.tiebreak ? ' 🏆' : ''}`;
                }).join(' • ') : 'Sets not available';

            return `
                <div class="match-card">
                    <div class="match-info">
                        <div class="match-players">
                            <span class="${match.winner && match.winner.id === match.player1.id ? 'winner-highlight' : ''}">${this.escapeHtml(match.player1.name)}</span>
                            <span class="vs-text">vs</span>
                            <span class="${match.winner && match.winner.id === match.player2.id ? 'winner-highlight' : ''}">${this.escapeHtml(match.player2.name)}</span>
                        </div>
                        <div class="match-result">🏆 Winner: ${match.winner ? this.escapeHtml(match.winner.name) : 'Unknown'} (${scoreDisplay}) - Best of ${match.best_of}</div>
                        <div class="match-sets">${setBreakdown}</div>
                        <div class="match-details">
                            ${this.escapeHtml(match.player1.country)} vs ${this.escapeHtml(match.player2.country)} • 
                            ${this.getHandednessIcon(match.player1.handedness)} vs ${this.getHandednessIcon(match.player2.handedness)} • 
                            ${this.getBackhandIcon(match.player1.backhand)} vs ${this.getBackhandIcon(match.player2.backhand)}
                        </div>
                    </div>
                    <div class="match-actions">
                        <button class="view-btn" onclick="matchManager.viewMatchDetails(${match.id})">View Details</button>
                        <button class="delete-btn" onclick="matchManager.deleteMatch(${match.id})">Delete</button>
                    </div>
                </div>
            `;
        }).join('');
    }

    async viewMatchDetails(matchId) {
        try {
            const match = this.matches.find(m => m.id === matchId);
            if (match) {
                this.displayGameBreakdown(match);
            }
        } catch (error) {
            console.error('Error viewing match details:', error);
            this.showError('Failed to load match details');
        }
    }

    async deleteMatch(id) {
        if (!confirm('Are you sure you want to delete this match?')) {
            return;
        }

        try {
            await MatchAPI.deleteMatch(id);
            this.showMatchSuccess('Match deleted successfully!');
            this.loadData();
        } catch (error) {
            console.error('Error deleting match:', error);
            alert('Failed to delete match. Please try again.');
        }
    }

    displayGameBreakdown(matchData) {
        // ...existing code from PlayerManager.js displayGameBreakdown method...
        if (!matchData || !matchData.sets) {
            this.gameBreakdown.style.display = 'none';
            return;
        }

        let html = '';

        matchData.sets.forEach((set, setIndex) => {
            const setNumber = setIndex + 1;
            const games = set.games || [];
            const gamesWon = set.games_won || {};
            const player1Games = gamesWon[matchData.player1.id] || 0;
            const player2Games = gamesWon[matchData.player2.id] || 0;
            const setWinner = set.winner ? set.winner.name : 'No winner';

            // Calculate proper set score display (accounting for tiebreaks)
            let displayScore;
            let isValidScore = true;

            if (set.tiebreak && set.winner) {
                if (set.winner.id === matchData.player1.id) {
                    displayScore = "7-6";
                } else {
                    displayScore = "6-7";
                }

                if (set.tiebreak.points_won) {
                    const tiebreakPoints = set.tiebreak.points_won;
                    const loserPoints = tiebreakPoints[set.winner.id === matchData.player1.id ? matchData.player2.id : matchData.player1.id] || 0;
                    displayScore = set.winner.id === matchData.player1.id
                        ? `7-6(${loserPoints})`
                        : `6-7(${loserPoints})`;
                }
            } else {
                displayScore = `${player1Games}-${player2Games}`;
                const maxGames = Math.max(player1Games, player2Games);
                const minGames = Math.min(player1Games, player2Games);
                isValidScore = this.isValidTennisScore(maxGames, minGames);
            }

            html += `
                <div class="set-breakdown">
                    <div class="set-header">
                        Set ${setNumber}: ${displayScore} (Winner: ${setWinner})
                        ${!isValidScore ? ' ⚠️ INVALID TENNIS SCORE' : ' ✅'}
                        ${set.tiebreak ? ' 🏆 TIEBREAK' : ''}
                    </div>
                    
                    <div class="games-list">
            `;

            // Group games by game number
            const gamesByNumber = {};
            games.forEach(game => {
                const num = game.game_number;
                if (!gamesByNumber[num]) {
                    gamesByNumber[num] = [];
                }
                gamesByNumber[num].push(game);
            });

            // Display games in order
            const gameNumbers = Object.keys(gamesByNumber).map(n => parseInt(n)).sort((a, b) => a - b);
            gameNumbers.forEach(gameNum => {
                const gamesAtThisNumber = gamesByNumber[gameNum];

                if (gamesAtThisNumber.length > 1) {
                    gamesAtThisNumber.forEach((game, dupIndex) => {
                        html += `
                            <div class="game-item duplicate">
                                ${game.winner.display_name || game.winner.last_name || game.winner.name} ⚠️
                            </div>
                        `;
                    });
                } else {
                    const game = gamesAtThisNumber[0];
                    const pointsWon = game.points_won || {};
                    const p1Points = pointsWon[matchData.player1.id] || 0;
                    const p2Points = pointsWon[matchData.player2.id] || 0;

                    // Safe access to winner properties with null checks
                    const winnerDisplayName = game.winner ?
                        (game.winner.display_name || game.winner.last_name || game.winner.name || 'Unknown') :
                        'No Winner';

                    // Determine if this is a hold or break based on server
                    let gameResult = '';
                    let gameResultPosition = 'center'; // Default position

                    if (game.server && game.winner) {
                        const serverName = game.server.last_name || game.server.display_name || game.server.name || 'Unknown';
                        const winnerName = game.winner.last_name || game.winner.display_name || game.winner.name || 'Unknown';

                        if (game.server.id === game.winner.id) {
                            // Server won their own game - it's a hold
                            gameResult = `${winnerName} holds`;
                        } else {
                            // Returner won the game - it's a break
                            gameResult = `${winnerName} breaks`;
                        }

                        // Determine positioning based on which player won
                        if (game.winner.id === matchData.player1.id) {
                            gameResultPosition = 'left';
                        } else if (game.winner.id === matchData.player2.id) {
                            gameResultPosition = 'right';
                        }
                    } else if (game.winner) {
                        // Fallback if server info isn't available but winner exists
                        gameResult = winnerDisplayName;

                        // Determine positioning for fallback case
                        if (game.winner.id === matchData.player1.id) {
                            gameResultPosition = 'left';
                        } else if (game.winner.id === matchData.player2.id) {
                            gameResultPosition = 'right';
                        }
                    } else {
                        // No winner information available
                        gameResult = 'Game in progress';
                        gameResultPosition = 'center';
                    }

                    // Generate points list HTML
                    let pointsListHtml = '';
                    if (game.points && game.points.length > 0) {
                        pointsListHtml = '<div class="points-list">';

                        // Sort points by point number to ensure correct order
                        const sortedPoints = [...game.points].sort((a, b) => a.point_number - b.point_number);

                        sortedPoints.forEach(point => {
                            const isPlayer1Winner = point.winner_id === matchData.player1.id;
                            const pointClass = isPlayer1Winner ? 'point-p1' : 'point-p2';
                            const icon = '🎾'; // Tennis ball icon for each point

                            pointsListHtml += `
                                <div class="point-item ${pointClass}">
                                    ${isPlayer1Winner ? `<span class="point-icon left">${icon}</span>` : ''}
                                    <span class="point-number">${point.point_number}</span>
                                    ${!isPlayer1Winner ? `<span class="point-icon right">${icon}</span>` : ''}
                                </div>
                            `;
                        });

                        pointsListHtml += '</div>';
                    }

                    html += `
                        <div class="game-item">
                            <div class="game-number">Game ${gameNum}</div>
                            <div class="game-header">
                                <div class="game-winner ${gameResultPosition}">${gameResult}</div>
                            </div>
                            ${pointsListHtml}
                        </div>
                    `;
                }
            });

            html += `</div></div>`;
        });

        this.gameBreakdownContent.innerHTML = html;
        this.gameBreakdown.style.display = 'block';
        this.gameBreakdown.scrollIntoView({ behavior: 'smooth' });
    }

    isValidTennisScore(maxGames, minGames) {
        if (maxGames === 6 && minGames <= 4) {
            return true;
        }
        if (maxGames >= 7 && maxGames - minGames === 2) {
            return true;
        }
        return false;
    }

    resetMatchForm() {
        this.matchForm.reset();
        this.setBestOf('3');
        this.hideMatchError('player1');
        this.hideMatchError('player2');
        this.hideMatchError('bestOf');
    }

    getSelectedBestOf() {
        const selectedRadio = document.querySelector('input[name="bestOf"]:checked');
        return selectedRadio ? selectedRadio.value : null;
    }

    setBestOf(value) {
        this.bestOfInputs.forEach(input => {
            input.checked = input.value === value;
        });
    }

    showMatchError(field, message) {
        const errorMap = {
            'player1': this.player1Error,
            'player2': this.player2Error,
            'bestOf': this.bestOfError
        };

        const errorElement = errorMap[field];
        if (errorElement) {
            errorElement.textContent = message;
            errorElement.style.display = 'block';
        }
    }

    hideMatchError(field) {
        const errorMap = {
            'player1': this.player1Error,
            'player2': this.player2Error,
            'bestOf': this.bestOfError
        };

        const errorElement = errorMap[field];
        if (errorElement) {
            errorElement.style.display = 'none';
        }
    }

    showMatchSuccess(message) {
        this.matchSuccessMessage.textContent = message;
        this.matchSuccessMessage.style.display = 'block';
        setTimeout(() => {
            this.matchSuccessMessage.style.display = 'none';
        }, 4000);
    }

    showError(message) {
        console.error(message);
        // Could add toast notification
    }

    getHandednessIcon(handedness) {
        return handedness === 'LEFT' ? '👈' : '👉';
    }

    getBackhandIcon(backhand) {
        return backhand === 'ONE_HANDED' ? '🎾' : '🏸';
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', () => {
    window.matchManager = new MatchManager();
});
