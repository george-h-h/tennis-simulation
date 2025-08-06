// Main player management class
import { PlayerAPI } from './services/playerAPI.js';
import { MatchAPI } from './services/matchAPI.js';
import { CountryDropdown } from './components/CountryDropdown.js';
import { countries } from './data/countries.js';

export class PlayerManager {
    constructor() {
        this.players = [];
        this.matches = [];
        this.currentEditingId = null;

        this.initializeElements();
        this.initializeCountryDropdown();
        this.setupEventListeners();
        this.loadPlayers();
        this.loadMatches();
    }

    initializeElements() {
        this.form = document.getElementById('playerForm');
        this.nameInput = document.getElementById('playerName');
        this.countryInput = document.getElementById('playerCountry');
        this.countryDropdownElement = document.getElementById('countryDropdown');
        this.handednessInputs = document.querySelectorAll('input[name="handedness"]');
        this.backhandInputs = document.querySelectorAll('input[name="backhand"]');

        // Match form elements
        this.matchForm = document.getElementById('matchForm');
        this.player1Select = document.getElementById('player1Select');
        this.player2Select = document.getElementById('player2Select');
        this.bestOfSelect = document.getElementById('bestOfSelect');
        this.simulateBtn = document.getElementById('simulateBtn');

        // Error and success elements
        this.nameError = document.getElementById('nameError');
        this.countryError = document.getElementById('countryError');
        this.handednessError = document.getElementById('handednessError');
        this.backhandError = document.getElementById('backhandError');
        this.player1Error = document.getElementById('player1Error');
        this.player2Error = document.getElementById('player2Error');
        this.bestOfError = document.getElementById('bestOfError');
        this.successMessage = document.getElementById('successMessage');
        this.matchSuccessMessage = document.getElementById('matchSuccessMessage');

        // Lists
        this.playersList = document.getElementById('playersList');
        this.matchesList = document.getElementById('matchesList');

        // Buttons
        this.submitBtn = document.getElementById('submitBtn');
        this.cancelBtn = document.getElementById('cancelBtn');
        this.dropdownButton = document.getElementById('dropdownButton');
    }

    initializeCountryDropdown() {
        this.countryDropdown = new CountryDropdown(
            this.countryInput,
            this.countryDropdownElement,
            this.dropdownButton,
            countries
        );

        // Listen for country selection to clear validation errors
        this.countryInput.addEventListener('countrySelected', () => {
            this.hideError('country');
        });
    }

    setupEventListeners() {
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        this.cancelBtn.addEventListener('click', () => this.resetForm());

        // Match form event listeners
        this.matchForm.addEventListener('submit', (e) => this.handleMatchSubmit(e));
        this.player1Select.addEventListener('change', () => this.updatePlayer2Options());
    }

    async handleSubmit(e) {
        e.preventDefault();

        // Prevent double-submission
        if (this.submitBtn.disabled) return;

        // Clear previous errors
        this.hideError('name');
        this.hideError('country');
        this.hideError('handedness');
        this.hideError('backhand');

        const name = this.nameInput.value.trim();
        const country = this.countryDropdown.getValue();
        const handedness = this.getSelectedHandedness();
        const backhand = this.getSelectedBackhand();

        // Validation
        let hasErrors = false;

        if (!name) {
            this.showError('name', 'Player name is required');
            hasErrors = true;
        }

        if (!country) {
            this.showError('country', 'Country is required');
            hasErrors = true;
        } else if (!this.countryDropdown.isValid()) {
            this.showError('country', 'Invalid country');
            hasErrors = true;
        }

        if (!handedness) {
            this.showError('handedness', 'Please select handedness');
            hasErrors = true;
        }

        if (!backhand) {
            this.showError('backhand', 'Please select backhand style');
            hasErrors = true;
        }

        if (hasErrors) return;

        try {
            this.submitBtn.disabled = true;
            this.submitBtn.textContent = this.currentEditingId ? 'Updating...' : 'Adding...';

            let result;
            if (this.currentEditingId) {
                result = await PlayerAPI.updatePlayer(this.currentEditingId, name, country, handedness, backhand);
                this.showSuccess('Player updated successfully!');

                // Optimize: Update existing player in local array instead of full reload
                const playerIndex = this.players.findIndex(p => p.id === this.currentEditingId);
                if (playerIndex !== -1 && result.data) {
                    this.players[playerIndex] = result.data;
                    this.renderPlayers();
                    this.populatePlayerSelects();
                } else {
                    this.loadPlayers(); // Fallback
                }
            } else {
                result = await PlayerAPI.createPlayer(name, country, handedness, backhand);
                this.showSuccess('Player added successfully!');

                // Optimize: Add new player to local array instead of full reload
                if (result.data) {
                    this.players.push(result.data);
                    this.renderPlayers();
                    this.populatePlayerSelects();
                } else {
                    this.loadPlayers(); // Fallback
                }
            }

            this.resetForm();

        } catch (error) {
            console.error('Error:', error);
            this.showError('name', 'Failed to save player. Please try again.');
        } finally {
            this.submitBtn.disabled = false;
            this.submitBtn.textContent = this.currentEditingId ? 'Update Player' : 'Add Player';
        }
    }

    async handleMatchSubmit(e) {
        e.preventDefault();

        // Prevent double-submission
        if (this.simulateBtn.disabled) return;

        // Clear previous errors
        this.hideMatchError('player1');
        this.hideMatchError('player2');
        this.hideMatchError('bestOf');

        const player1Id = parseInt(this.player1Select.value);
        const player2Id = parseInt(this.player2Select.value);
        const bestOf = parseInt(this.bestOfSelect.value);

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

            this.showMatchSuccess(result.message);
            this.displayGameBreakdown(result.data);
            this.resetMatchForm();

            // Optimize: Add new match to existing array instead of full reload
            if (result.data) {
                this.matches.unshift(result.data); // Add to beginning of array
                this.renderMatches(); // Re-render with updated data
            } else {
                this.loadMatches(); // Fallback to full reload only if needed
            }

        } catch (error) {
            console.error('Error creating match:', error);
            this.showMatchError('player1', 'Failed to create match. Please try again.');
        } finally {
            this.simulateBtn.disabled = false;
            this.simulateBtn.textContent = 'Simulate Match';
        }
    }

    updatePlayer2Options() {
        const selectedPlayer1Id = parseInt(this.player1Select.value);

        // Build HTML string for better performance
        let player2Options = '<option value="">Select Player 2...</option>';

        // Add all players except the selected player 1
        this.players.forEach(player => {
            if (player.id !== selectedPlayer1Id) {
                player2Options += `<option value="${player.id}">${this.escapeHtml(player.name)} (${this.escapeHtml(player.country)})</option>`;
            }
        });

        // Single DOM update - much faster
        this.player2Select.innerHTML = player2Options;
    }

    populatePlayerSelects() {
        // Build HTML strings for better performance
        let player1Options = '<option value="">Select Player 1...</option>';
        let player2Options = '<option value="">Select Player 2...</option>';

        // Create all options as strings first
        this.players.forEach(player => {
            const optionHtml = `<option value="${player.id}">${this.escapeHtml(player.name)} (${this.escapeHtml(player.country)})</option>`;
            player1Options += optionHtml;
            player2Options += optionHtml;
        });

        // Single DOM update for each select - much faster
        this.player1Select.innerHTML = player1Options;
        this.player2Select.innerHTML = player2Options;
    }

    resetMatchForm() {
        this.matchForm.reset();
        this.bestOfSelect.value = '3'; // Reset to best of 3
        this.hideMatchError('player1');
        this.hideMatchError('player2');
        this.hideMatchError('bestOf');
    }

    async loadMatches() {
        try {
            this.matches = await MatchAPI.getMatches();
            this.renderMatches();
        } catch (error) {
            console.error('Error loading matches:', error);
            this.matchesList.innerHTML = '<div class="error">Failed to load matches</div>';
        }
    }

    renderMatches() {
        if (this.matches.length === 0) {
            this.matchesList.innerHTML = '<div class="no-matches">No matches yet. Create a match to get started!</div>';
            return;
        }

        this.matchesList.innerHTML = this.matches.map(match => {
            const setsWon = match.sets_won || {};
            const scoreDisplay = match.winner ?
                `${setsWon[match.winner.id] || 0}-${setsWon[match.player1.id === match.winner.id ? match.player2.id : match.player1.id] || 0}` :
                'No result';

            // Create detailed set-by-set breakdown with game scores
            const setBreakdown = match.sets && match.sets.length > 0 ?
                match.sets.map((set, index) => {
                    const setNumber = index + 1;
                    const setWinner = set.winner ? set.winner.name : 'Unknown';

                    // Calculate game scores for this set
                    const gamesWon = set.games_won || {};
                    const player1Games = gamesWon[match.player1.id] || 0;
                    const player2Games = gamesWon[match.player2.id] || 0;
                    const gameScore = `${player1Games}-${player2Games}`;

                    return `Set ${setNumber}: ${gameScore} (${setWinner})`;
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
                        <button class="delete-btn" onclick="playerManager.deleteMatch(${match.id})">Delete</button>
                    </div>
                </div>
            `;
        }).join('');
    }

    async deleteMatch(id) {
        if (!confirm('Are you sure you want to delete this match?')) {
            return;
        }

        try {
            await MatchAPI.deleteMatch(id);

            // Optimize: Remove match from local array instead of full reload
            this.matches = this.matches.filter(match => match.id !== id);
            this.renderMatches();

            this.showMatchSuccess('Match deleted successfully!');
        } catch (error) {
            console.error('Error deleting match:', error);
            alert('Failed to delete match. Please try again.');
        }
    }

    showError(field, message) {
        let errorElement;
        switch(field) {
            case 'name':
                errorElement = this.nameError;
                break;
            case 'country':
                errorElement = this.countryError;
                break;
            case 'handedness':
                errorElement = this.handednessError;
                break;
            case 'backhand':
                errorElement = this.backhandError;
                break;
            default:
                return;
        }
        errorElement.textContent = message;
        errorElement.style.display = 'block';
    }

    hideError(field) {
        let errorElement;
        switch(field) {
            case 'name':
                errorElement = this.nameError;
                break;
            case 'country':
                errorElement = this.countryError;
                break;
            case 'handedness':
                errorElement = this.handednessError;
                break;
            case 'backhand':
                errorElement = this.backhandError;
                break;
            default:
                return;
        }
        errorElement.style.display = 'none';
    }

    showMatchError(field, message) {
        let errorElement;
        switch(field) {
            case 'player1':
                errorElement = this.player1Error;
                break;
            case 'player2':
                errorElement = this.player2Error;
                break;
            case 'bestOf':
                errorElement = this.bestOfError;
                break;
            default:
                return;
        }
        errorElement.textContent = message;
        errorElement.style.display = 'block';
    }

    hideMatchError(field) {
        let errorElement;
        switch(field) {
            case 'player1':
                errorElement = this.player1Error;
                break;
            case 'player2':
                errorElement = this.player2Error;
                break;
            case 'bestOf':
                errorElement = this.bestOfError;
                break;
            default:
                return;
        }
        errorElement.style.display = 'none';
    }

    showSuccess(message) {
        this.successMessage.textContent = message;
        this.successMessage.style.display = 'block';
        setTimeout(() => {
            this.successMessage.style.display = 'none';
        }, 3000);
    }

    showMatchSuccess(message) {
        this.matchSuccessMessage.textContent = message;
        this.matchSuccessMessage.style.display = 'block';
        setTimeout(() => {
            this.matchSuccessMessage.style.display = 'none';
        }, 4000);
    }

    getSelectedHandedness() {
        const selectedRadio = document.querySelector('input[name="handedness"]:checked');
        return selectedRadio ? selectedRadio.value : null;
    }

    setHandedness(handedness) {
        this.handednessInputs.forEach(input => {
            input.checked = input.value === handedness;
        });
    }

    getSelectedBackhand() {
        const selectedRadio = document.querySelector('input[name="backhand"]:checked');
        return selectedRadio ? selectedRadio.value : null;
    }

    setBackhand(backhand) {
        this.backhandInputs.forEach(input => {
            input.checked = input.value === backhand;
        });
    }

    async deletePlayer(id) {
        if (!confirm('Are you sure you want to delete this player?')) {
            return;
        }

        try {
            await PlayerAPI.deletePlayer(id);

            // Optimize: Remove player from local array instead of full reload
            this.players = this.players.filter(player => player.id !== id);
            this.renderPlayers();
            this.populatePlayerSelects();

            this.showSuccess('Player deleted successfully!');
        } catch (error) {
            console.error('Error deleting player:', error);
            alert('Failed to delete player. Please try again.');
        }
    }

    editPlayer(player) {
        this.currentEditingId = player.id;
        this.nameInput.value = player.name;
        this.countryDropdown.setValue(player.country);
        this.setHandedness(player.handedness);
        this.setBackhand(player.backhand);
        this.submitBtn.textContent = 'Update Player';
        this.nameInput.focus();
    }

    resetForm() {
        this.form.reset();
        this.currentEditingId = null;
        this.countryDropdown.reset();
        // Set default values
        this.setHandedness('RIGHT');
        this.setBackhand('TWO_HANDED');
        this.hideError('name');
        this.hideError('country');
        this.hideError('handedness');
        this.hideError('backhand');
        this.submitBtn.textContent = 'Add Player';
    }

    async loadPlayers() {
        try {
            this.players = await PlayerAPI.getPlayers();
            this.renderPlayers();
            this.populatePlayerSelects();
        } catch (error) {
            console.error('Error loading players:', error);
            this.playersList.innerHTML = '<div class="error">Failed to load players</div>';
        }
    }

    renderPlayers() {
        if (this.players.length === 0) {
            this.playersList.innerHTML = '<div class="no-players">No players found. Add some players to get started!</div>';
            return;
        }

        this.playersList.innerHTML = this.players.map(player => `
            <div class="player-card">
                <div class="player-info">
                    <div class="player-name">${this.escapeHtml(player.name)}</div>
                    <div class="player-country">🌍 ${this.escapeHtml(player.country)}</div>
                    <div class="player-handedness">${this.getHandednessIcon(player.handedness)} ${player.handedness === 'LEFT' ? 'Left-handed' : 'Right-handed'}</div>
                    <div class="player-backhand">${this.getBackhandIcon(player.backhand)} ${player.backhand === 'ONE_HANDED' ? 'One-handed backhand' : 'Two-handed backhand'}</div>
                </div>
                <div class="player-actions">
                    <button class="edit-btn" onclick="playerManager.editPlayer(${JSON.stringify(player).replace(/"/g, '&quot;')})">Edit</button>
                    <button class="delete-btn" onclick="playerManager.deletePlayer(${player.id})">Delete</button>
                </div>
            </div>
        `).join('');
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

    displayGameBreakdown(matchData) {
        const gameBreakdown = document.getElementById('gameBreakdown');
        const gameBreakdownContent = document.getElementById('gameBreakdownContent');

        if (!matchData || !matchData.sets) {
            gameBreakdown.style.display = 'none';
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
                // This set went to tiebreak - winner gets 7, loser gets 6
                if (set.winner.id === matchData.player1.id) {
                    displayScore = "7-6";
                } else {
                    displayScore = "6-7";
                }

                // Add tiebreak score if available
                if (set.tiebreak.points_won) {
                    const tiebreakPoints = set.tiebreak.points_won;
                    const loserPoints = tiebreakPoints[set.winner.id === matchData.player1.id ? matchData.player2.id : matchData.player1.id] || 0;
                    displayScore = set.winner.id === matchData.player1.id
                        ? `7-6(${loserPoints})`
                        : `6-7(${loserPoints})`;
                }
            } else {
                // Regular set - use games won
                displayScore = `${player1Games}-${player2Games}`;

                // Check if this is a valid tennis score for non-tiebreak sets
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

            // Group games by game number to detect duplicates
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
                    // Multiple games with same number - show all
                    gamesAtThisNumber.forEach((game, dupIndex) => {
                        html += `
                            <div class="game-item duplicate">
                                Game ${gameNum} (${dupIndex + 1}/${gamesAtThisNumber.length}): ${game.winner.name} ⚠️ DUPLICATE
                            </div>
                        `;
                    });
                } else {
                    // Single game - normal display with point breakdown
                    const game = gamesAtThisNumber[0];
                    const pointsWon = game.points_won || {};
                    const p1Points = pointsWon[matchData.player1.id] || 0;
                    const p2Points = pointsWon[matchData.player2.id] || 0;
                    const pointsDisplay = game.points && game.points.length > 0 ? ` (${p1Points}-${p2Points})` : '';

                    // Use display_name (last name) for compact display
                    const winnerDisplayName = game.winner.display_name || game.winner.last_name || game.winner.name;

                    // Determine positioning based on which player won the game
                    let gameResultPosition = 'center';
                    if (game.winner.id === matchData.player1.id) {
                        gameResultPosition = 'left';  // Player 1 wins
                    } else if (game.winner.id === matchData.player2.id) {
                        gameResultPosition = 'right'; // Player 2 wins
                    }

                    html += `
                        <div class="game-item">
                            <div class="game-header">
                                <div class="game-number">Game ${gameNum}</div>
                            </div>
                            <div class="game-winner ${gameResultPosition}">${winnerDisplayName}</div>
                            ${pointsDisplay ? `<div class="game-score">${pointsDisplay}</div>` : ''}
                        </div>
                    `;
                }
            });

            html += `
                    </div>
                </div>
            `;
        });

        gameBreakdownContent.innerHTML = html;
        gameBreakdown.style.display = 'block';

        // Scroll to the breakdown section
        gameBreakdown.scrollIntoView({ behavior: 'smooth' });
    }

    isValidTennisScore(maxGames, minGames) {
        // Valid tennis set scores:
        // 6-0, 6-1, 6-2, 6-3, 6-4 (winner has 6, opponent has ≤4)
        // 7-5 (winner has 7, opponent has 5)
        // 8-6, 9-7, 10-8, etc. (winner leads by exactly 2 after both reach 6)

        if (maxGames === 6 && minGames <= 4) {
            return true; // 6-0, 6-1, 6-2, 6-3, 6-4
        }

        if (maxGames >= 7 && maxGames - minGames === 2) {
            return true; // 7-5, 8-6, 9-7, etc.
        }

        return false;
    }
}
