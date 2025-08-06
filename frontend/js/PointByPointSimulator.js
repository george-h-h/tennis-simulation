// Point-by-point match simulation component
import { MatchAPI } from './services/matchAPI.js';
import { PlayerAPI } from './services/playerAPI.js';

export class PointByPointSimulator {
    constructor() {
        this.players = [];
        this.currentMatch = null;
        this.isSimulating = false;
        this.autoSimulation = false;

        this.initializeElements();
        this.setupEventListeners();
        this.loadPlayers();
    }

    initializeElements() {
        // Setup form elements
        this.setupForm = document.getElementById('pointSimulationSetup');
        this.player1Select = document.getElementById('pointPlayer1Select');
        this.player2Select = document.getElementById('pointPlayer2Select');
        this.bestOfInputs = document.querySelectorAll('input[name="pointBestOf"]');
        this.createMatchBtn = document.getElementById('createPointMatchBtn');

        // Simulation controls
        this.simulationControls = document.getElementById('simulationControls');
        this.nextPointBtn = document.getElementById('nextPointBtn');
        this.autoSimulateBtn = document.getElementById('autoSimulateBtn');
        this.simulateToEndBtn = document.getElementById('simulateToEndBtn');
        this.resetMatchBtn = document.getElementById('resetMatchBtn');

        // Score display
        this.scoreDisplay = document.getElementById('scoreDisplay');
        this.matchStatus = document.getElementById('matchStatus');
        this.setScores = document.getElementById('setScores');
        this.gameScores = document.getElementById('gameScores');
        this.pointScores = document.getElementById('pointScores');
        this.lastPoint = document.getElementById('lastPoint');

        // Server display
        this.currentServerDisplay = document.getElementById('currentServerDisplay');
        this.currentServerName = document.getElementById('currentServerName');

        // Match info
        this.matchInfo = document.getElementById('matchInfo');
        this.player1Name = document.getElementById('player1Name');
        this.player2Name = document.getElementById('player2Name');

        // Resume match elements
        this.resumeMatchList = document.getElementById('resumeMatchList');
        this.selectedMatchInfo = document.getElementById('selectedMatchInfo');
        this.resumePlayer1Name = document.getElementById('resumePlayer1Name');
        this.resumePlayer2Name = document.getElementById('resumePlayer2Name');
        this.resumeMatchFormat = document.getElementById('resumeMatchFormat');
        this.resumeMatchScore = document.getElementById('resumeMatchScore');
        this.resumeMatchBtn = document.getElementById('resumeMatchBtn');

        // Error display
        this.errorMessage = document.getElementById('pointSimulationError');

        // State for resume functionality
        this.selectedResumeMatch = null;
    }

    setupEventListeners() {
        this.setupForm.addEventListener('submit', (e) => this.handleCreateMatch(e));
        this.nextPointBtn.addEventListener('click', () => this.simulateNextPoint());
        this.autoSimulateBtn.addEventListener('click', () => this.toggleAutoSimulation());
        this.simulateToEndBtn.addEventListener('click', () => this.simulateToEnd());
        this.resetMatchBtn.addEventListener('click', () => this.resetMatch());

        // Resume match event listener
        this.resumeMatchBtn.addEventListener('click', () => this.handleResumeMatch());

        // Player selection validation
        this.player1Select.addEventListener('change', () => this.updatePlayer2Options());
    }

    async loadPlayers() {
        try {
            this.players = await PlayerAPI.getPlayers();
            this.populatePlayerSelects();
        } catch (error) {
            console.error('Error loading players:', error);
            this.showError('Failed to load players');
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
        const player1Id = parseInt(this.player1Select.value);

        // Reset player 2 if same as player 1
        if (parseInt(this.player2Select.value) === player1Id) {
            this.player2Select.value = '';
        }

        // Disable/enable options in player 2 select
        Array.from(this.player2Select.options).forEach(option => {
            if (option.value && parseInt(option.value) === player1Id) {
                option.disabled = true;
            } else {
                option.disabled = false;
            }
        });
    }

    async handleCreateMatch(e) {
        e.preventDefault();

        const player1Id = parseInt(this.player1Select.value);
        const player2Id = parseInt(this.player2Select.value);
        const bestOf = parseInt(this.getSelectedBestOf());

        // Validation
        if (!player1Id || !player2Id || !bestOf) {
            this.showError('Please select both players and match format');
            return;
        }

        if (player1Id === player2Id) {
            this.showError('Players must be different');
            return;
        }

        try {
            this.createMatchBtn.disabled = true;
            this.createMatchBtn.textContent = 'Creating Match...';

            const result = await MatchAPI.createMatchForSimulation(player1Id, player2Id, bestOf);
            this.currentMatch = result.match;

            // Get initial state
            const state = await MatchAPI.getMatchState(this.currentMatch.id);
            this.updateDisplay(state);

            // Show simulation controls
            this.setupForm.style.display = 'none';
            this.simulationControls.style.display = 'block';
            this.scoreDisplay.style.display = 'block';
            this.matchInfo.style.display = 'block';

            this.hideError();

        } catch (error) {
            console.error('Error creating match:', error);
            this.showError('Failed to create match: ' + error.message);
        } finally {
            this.createMatchBtn.disabled = false;
            this.createMatchBtn.textContent = '🎾 Create Match';
        }
    }

    async simulateNextPoint() {
        if (!this.currentMatch || this.isSimulating) return;

        try {
            this.isSimulating = true;

            // Determine which tab we're in and update the appropriate button
            const isResumeTab = document.getElementById('resumeTab').classList.contains('active');

            if (isResumeTab) {
                const resumeNextBtn = document.getElementById('resumeNextPointBtn');
                if (resumeNextBtn) {
                    resumeNextBtn.disabled = true;
                    resumeNextBtn.textContent = 'Simulating...';
                }
            } else {
                this.nextPointBtn.disabled = true;
                this.nextPointBtn.textContent = 'Simulating...';
            }

            const result = await MatchAPI.simulateNextPoint(this.currentMatch.id);

            // DEBUG: Log the API response to see what we're getting
            console.log('API Response:', JSON.stringify(result, null, 2));
            console.log('Point scores in response:', result.current_score?.points);

            // Update the appropriate display based on which tab we're in
            if (isResumeTab) {
                this.updateResumeDisplay(result);
            } else {
                this.updateDisplay(result);
            }

            // Show last point winner with animation in the appropriate tab
            if (result.point_winner) {
                if (isResumeTab) {
                    this.showResumeLastPoint(result.point_winner);
                } else {
                    this.showLastPoint(result.point_winner);
                }
            }

            // If match is complete, disable controls
            if (result.match_complete) {
                this.onMatchComplete();
            }

        } catch (error) {
            console.error('Error simulating point:', error);
            this.showError('Failed to simulate point: ' + error.message);
        } finally {
            this.isSimulating = false;

            // Reset the appropriate button
            const isResumeTab = document.getElementById('resumeTab').classList.contains('active');

            if (isResumeTab) {
                const resumeNextBtn = document.getElementById('resumeNextPointBtn');
                if (resumeNextBtn) {
                    resumeNextBtn.disabled = false;
                    resumeNextBtn.textContent = '🎾 Next Point';
                }
            } else {
                this.nextPointBtn.disabled = false;
                this.nextPointBtn.textContent = '🎾 Next Point';
            }
        }
    }

    async toggleAutoSimulation() {
        this.autoSimulation = !this.autoSimulation;

        if (this.autoSimulation) {
            this.autoSimulateBtn.textContent = '⏸️ Pause Auto';
            this.autoSimulateBtn.classList.add('btn-warning');
            this.autoSimulateBtn.classList.remove('btn-secondary');
            this.nextPointBtn.disabled = true;
            this.simulateToEndBtn.disabled = true;

            this.runAutoSimulation();
        } else {
            this.autoSimulateBtn.textContent = '⚡ Auto Simulate';
            this.autoSimulateBtn.classList.remove('btn-warning');
            this.autoSimulateBtn.classList.add('btn-secondary');
            this.nextPointBtn.disabled = false;
            this.simulateToEndBtn.disabled = false;
        }
    }

    async runAutoSimulation() {
        while (this.autoSimulation && this.currentMatch) {
            try {
                const result = await MatchAPI.simulateNextPoint(this.currentMatch.id);
                this.updateDisplay(result);

                if (result.point_winner) {
                    this.showLastPoint(result.point_winner);
                }

                if (result.match_complete) {
                    this.autoSimulation = false;
                    this.onMatchComplete();
                    break;
                }

                // Wait 1 second between points
                await new Promise(resolve => setTimeout(resolve, 1000));

            } catch (error) {
                console.error('Error in auto simulation:', error);
                this.autoSimulation = false;
                this.showError('Auto simulation failed: ' + error.message);
                break;
            }
        }

        // Reset button state
        this.autoSimulateBtn.textContent = '⚡ Auto Simulate';
        this.autoSimulateBtn.classList.remove('btn-warning');
        this.autoSimulateBtn.classList.add('btn-secondary');
        this.nextPointBtn.disabled = false;
        this.simulateToEndBtn.disabled = false;
    }

    async simulateToEnd() {
        if (!this.currentMatch) return;

        try {
            this.simulateToEndBtn.disabled = true;
            this.simulateToEndBtn.textContent = 'Simulating to End...';

            const result = await MatchAPI.simulateToEnd(this.currentMatch.id);
            this.updateDisplay(result.final_state);
            this.onMatchComplete();

        } catch (error) {
            console.error('Error simulating to end:', error);
            this.showError('Failed to simulate to end: ' + error.message);
        } finally {
            this.simulateToEndBtn.disabled = false;
            this.simulateToEndBtn.textContent = '⏭️ Simulate to End';
        }
    }

    updateDisplay(state) {
        // Update match status
        this.matchStatus.textContent = state.status || state.message || 'Match in progress';

        // Update player names
        if (state.player1 && state.player2) {
            this.player1Name.textContent = state.player1.name;
            this.player2Name.textContent = state.player2.name;
        }

        // Update scores
        if (state.current_score) {
            this.updateSetScores(state.current_score.sets);
            this.updateGameScores(state.current_score.games);
            this.updatePointScores(state.current_score.points, state.current_score.tiebreak_points);
        }

        // Extract and update server display from message
        this.updateServerDisplay(state.message);
    }

    updateServerDisplay(message) {
        if (message) {
            // Extract server name from message like "Game in progress (Server: Francisco Cerundolo)"
            const serverMatch = message.match(/\(Server:\s*([^)]+)\)/);
            if (serverMatch && serverMatch[1]) {
                this.currentServerDisplay.style.display = 'block';
                this.currentServerName.textContent = serverMatch[1];
            } else {
                this.currentServerDisplay.style.display = 'none';
            }
        } else {
            this.currentServerDisplay.style.display = 'none';
        }
    }

    updateSetScores(setScores) {
        if (!setScores) return;

        const player1Id = this.currentMatch.player1.id;
        const player2Id = this.currentMatch.player2.id;

        this.setScores.innerHTML = `
            <div class="score-line">
                <span class="score-label">Sets:</span>
                <span class="score-value">${setScores[player1Id] || 0} - ${setScores[player2Id] || 0}</span>
            </div>
        `;
    }

    updateGameScores(gameScores) {
        if (!gameScores) return;

        const player1Id = this.currentMatch.player1.id;
        const player2Id = this.currentMatch.player2.id;

        this.gameScores.innerHTML = `
            <div class="score-line">
                <span class="score-label">Games:</span>
                <span class="score-value">${gameScores[player1Id] || 0} - ${gameScores[player2Id] || 0}</span>
            </div>
        `;
    }

    updatePointScores(pointScores, tiebreakScores) {
        const player1Id = this.currentMatch.player1.id;
        const player2Id = this.currentMatch.player2.id;

        let scoreHtml = '';

        if (tiebreakScores) {
            // Tiebreak scoring
            scoreHtml = `
                <div class="score-line tiebreak">
                    <span class="score-label">Tiebreak:</span>
                    <span class="score-value">${tiebreakScores[player1Id] || 0} - ${tiebreakScores[player2Id] || 0}</span>
                </div>
            `;
        } else if (pointScores) {
            // Regular game scoring
            scoreHtml = `
                <div class="score-line">
                    <span class="score-label">Points:</span>
                    <span class="score-value">${pointScores[player1Id] || '0'} - ${pointScores[player2Id] || '0'}</span>
                </div>
            `;
        }

        this.pointScores.innerHTML = scoreHtml;
    }

    showLastPoint(winner) {
        this.lastPoint.innerHTML = `
            <div class="last-point-winner animate__animated animate__fadeInUp">
                🎾 Point won by <strong>${winner}</strong>
            </div>
        `;

        // Clear after 3 seconds
        setTimeout(() => {
            this.lastPoint.innerHTML = '';
        }, 3000);
    }

    showResumeLastPoint(winner) {
        const resumeLastPoint = document.getElementById('resumeLastPoint');
        if (resumeLastPoint) {
            resumeLastPoint.innerHTML = `
                <div class="last-point-winner animate__animated animate__fadeInUp">
                    🎾 Point won by <strong>${winner}</strong>
                </div>
            `;

            // Clear after 3 seconds
            setTimeout(() => {
                resumeLastPoint.innerHTML = '';
            }, 3000);
        }
    }

    onMatchComplete() {
        this.nextPointBtn.disabled = true;
        this.autoSimulateBtn.disabled = true;
        this.simulateToEndBtn.disabled = true;

        this.matchStatus.innerHTML = '<span class="text-success">🏆 Match Complete!</span>';

        // Show celebration
        this.lastPoint.innerHTML = `
            <div class="match-complete animate__animated animate__bounceIn">
                🏆 Match Complete! 🏆
            </div>
        `;
    }

    resetMatch() {
        this.currentMatch = null;
        this.autoSimulation = false;

        // Reset form
        this.player1Select.value = '';
        this.player2Select.value = '';
        this.bestOfInputs.forEach(input => input.checked = false);

        // Hide simulation UI
        this.simulationControls.style.display = 'none';
        this.scoreDisplay.style.display = 'none';
        this.matchInfo.style.display = 'none';
        this.setupForm.style.display = 'block';

        // Reset button states
        this.nextPointBtn.disabled = false;
        this.autoSimulateBtn.disabled = false;
        this.simulateToEndBtn.disabled = false;
        this.autoSimulateBtn.textContent = '⚡ Auto Simulate';
        this.autoSimulateBtn.classList.remove('btn-warning');
        this.autoSimulateBtn.classList.add('btn-secondary');

        // Clear displays
        this.lastPoint.innerHTML = '';
        this.hideError();
    }

    getSelectedBestOf() {
        const selectedInput = Array.from(this.bestOfInputs).find(input => input.checked);
        return selectedInput ? parseInt(selectedInput.value) : null;
    }

    showError(message) {
        this.errorMessage.textContent = message;
        this.errorMessage.style.display = 'block';
    }

    hideError() {
        this.errorMessage.style.display = 'none';
    }

    async loadInProgressMatches() {
        try {
            console.log('Loading in-progress matches...');
            this.resumeMatchList.innerHTML = '<div class="loading">Loading resumable matches...</div>';

            const matches = await MatchAPI.getInProgressMatches();
            console.log('Loaded matches:', matches);
            console.log('Number of matches:', matches.length);

            if (matches.length === 0) {
                this.resumeMatchList.innerHTML = `
                    <div class="no-resumable-matches">
                        <div class="icon">🎾</div>
                        <p>No matches in progress</p>
                        <small>Start a new point-by-point simulation to see matches here</small>
                    </div>
                `;
                return;
            }

            // Display resumable matches
            console.log('Clearing resumeMatchList and adding matches...');
            this.resumeMatchList.innerHTML = '';

            matches.forEach((match, index) => {
                console.log(`Creating element for match ${index + 1}:`, match.player1.name, 'vs', match.player2.name);
                const matchElement = this.createResumableMatchElement(match);
                console.log('Created match element:', matchElement);
                this.resumeMatchList.appendChild(matchElement);
                console.log(`Match ${index + 1} added to DOM`);
            });

            console.log('Final resumeMatchList content:', this.resumeMatchList.innerHTML);

        } catch (error) {
            console.error('Error loading in-progress matches:', error);
            this.resumeMatchList.innerHTML = `
                <div class="error">
                    Failed to load resumable matches: ${error.message}
                </div>
            `;
        }
    }

    createResumableMatchElement(match) {
        const matchDiv = document.createElement('div');
        matchDiv.className = 'resumable-match';
        matchDiv.dataset.matchId = match.id;

        // Format score display
        let scoreDisplay = 'Starting...';
        if (match.current_score) {
            const sets = match.current_score.sets || {};
            const games = match.current_score.games || {};
            const points = match.current_score.points || {};

            const p1Sets = sets[match.player1.id] || 0;
            const p2Sets = sets[match.player2.id] || 0;
            const p1Games = games[match.player1.id] || 0;
            const p2Games = games[match.player2.id] || 0;
            const p1Points = points[match.player1.id] || '0';
            const p2Points = points[match.player2.id] || '0';

            scoreDisplay = `${p1Sets}-${p2Sets}, ${p1Games}-${p2Games}, ${p1Points}-${p2Points}`;
        }

        matchDiv.innerHTML = `
            <div class="resumable-match-header">
                <div class="resumable-match-players">
                    ${match.player1.name} vs ${match.player2.name}
                </div>
                <div class="resumable-match-status">
                    Best of ${match.best_of}
                </div>
            </div>
            <div class="resumable-match-score">
                <div class="score-category">
                    <div class="score-category-label">Current Score</div>
                    <div class="score-category-value">${scoreDisplay}</div>
                </div>
                <div class="score-category">
                    <div class="score-category-label">Status</div>
                    <div class="score-category-value">${match.status || 'In Progress'}</div>
                </div>
            </div>
        `;

        // Add click handler
        matchDiv.addEventListener('click', () => this.selectResumeMatch(match, matchDiv));

        return matchDiv;
    }

    selectResumeMatch(match, element) {
        // Clear previous selection
        document.querySelectorAll('.resumable-match').forEach(el => {
            el.classList.remove('selected');
        });

        // Mark this match as selected
        element.classList.add('selected');
        this.selectedResumeMatch = match;

        // Update selected match info
        this.resumePlayer1Name.textContent = match.player1.name;
        this.resumePlayer2Name.textContent = match.player2.name;
        this.resumeMatchFormat.textContent = `Best of ${match.best_of} Sets`;

        // Format score for display
        let scoreText = 'Starting...';
        if (match.current_score) {
            const sets = match.current_score.sets || {};
            const games = match.current_score.games || {};
            const points = match.current_score.points || {};

            const p1Sets = sets[match.player1.id] || 0;
            const p2Sets = sets[match.player2.id] || 0;
            const p1Games = games[match.player1.id] || 0;
            const p2Games = games[match.player2.id] || 0;
            const p1Points = points[match.player1.id] || '0';
            const p2Points = points[match.player2.id] || '0';

            scoreText = `Sets: ${p1Sets}-${p2Sets}, Games: ${p1Games}-${p2Games}, Points: ${p1Points}-${p2Points}`;
        }
        this.resumeMatchScore.textContent = scoreText;

        // Show selected match info
        this.selectedMatchInfo.style.display = 'block';
    }

    async handleResumeMatch() {
        console.log('Resume match button clicked!');
        console.log('Selected resume match:', this.selectedResumeMatch);

        if (!this.selectedResumeMatch) {
            console.log('No match selected, showing error');
            this.showError('Please select a match to resume');
            return;
        }

        try {
            console.log('Starting resume process for match ID:', this.selectedResumeMatch.id);
            this.resumeMatchBtn.disabled = true;
            this.resumeMatchBtn.textContent = 'Resuming Match...';

            const result = await MatchAPI.resumeMatch(this.selectedResumeMatch.id);
            console.log('Resume API result:', result);

            this.currentMatch = result.match;
            console.log('Current match set to:', this.currentMatch);

            // Update display with current state using RESUME-specific elements
            console.log('Updating display with state:', result.current_state);
            this.updateResumeDisplay(result.current_state);

            // Hide the resume match selection interface
            console.log('Hiding match selection and showing simulation controls');
            document.getElementById('resumeMatchList').style.display = 'none';
            document.getElementById('selectedMatchInfo').style.display = 'none';

            // Show resume-specific simulation controls and match info
            document.getElementById('resumeMatchInfo').style.display = 'block';
            document.getElementById('resumeSimulationControls').style.display = 'block';
            document.getElementById('resumeScoreDisplay').style.display = 'block';

            // Set up event listeners for resume controls
            this.setupResumeControls();

            this.hideError();
            console.log('Resume match completed successfully');

        } catch (error) {
            console.error('Error resuming match:', error);
            this.showError('Failed to resume match: ' + error.message);
        } finally {
            this.resumeMatchBtn.disabled = false;
            this.resumeMatchBtn.textContent = '▶️ Resume Match';
        }
    }

    updateResumeDisplay(state) {
        // Update match status
        document.getElementById('resumeMatchStatus').textContent = state.status || state.message || 'Match in progress';

        // Update player names
        if (state.player1 && state.player2) {
            document.getElementById('resumeCurrentPlayer1Name').textContent = state.player1.name;
            document.getElementById('resumeCurrentPlayer2Name').textContent = state.player2.name;
        }

        // Update scores
        if (state.current_score) {
            this.updateResumeSetScores(state.current_score.sets);
            this.updateResumeGameScores(state.current_score.games);
            this.updateResumePointScores(state.current_score.points, state.current_score.tiebreak_points);
        }

        // Extract and update server display from message
        this.updateResumeServerDisplay(state.message || state.status);
    }

    updateResumeServerDisplay(message) {
        const serverDisplay = document.getElementById('resumeCurrentServerDisplay');
        const serverName = document.getElementById('resumeCurrentServerName');

        if (message) {
            // Extract server name from message like "Game in progress (Server: Francisco Cerundolo)"
            const serverMatch = message.match(/\(Server:\s*([^)]+)\)/);
            if (serverMatch && serverMatch[1]) {
                serverDisplay.style.display = 'block';
                serverName.textContent = serverMatch[1];
            } else {
                serverDisplay.style.display = 'none';
            }
        } else {
            serverDisplay.style.display = 'none';
        }
    }

    updateResumeSetScores(setScores) {
        if (!setScores || !this.currentMatch) return;

        const player1Id = this.currentMatch.player1.id;
        const player2Id = this.currentMatch.player2.id;

        document.getElementById('resumeSetScores').innerHTML = `
            <div class="score-line">
                <span class="score-label">Sets:</span>
                <span class="score-value">${setScores[player1Id] || 0} - ${setScores[player2Id] || 0}</span>
            </div>
        `;
    }

    updateResumeGameScores(gameScores) {
        if (!gameScores || !this.currentMatch) return;

        const player1Id = this.currentMatch.player1.id;
        const player2Id = this.currentMatch.player2.id;

        document.getElementById('resumeGameScores').innerHTML = `
            <div class="score-line">
                <span class="score-label">Games:</span>
                <span class="score-value">${gameScores[player1Id] || 0} - ${gameScores[player2Id] || 0}</span>
            </div>
        `;
    }

    updateResumePointScores(pointScores, tiebreakScores) {
        if (!this.currentMatch) return;

        const player1Id = this.currentMatch.player1.id;
        const player2Id = this.currentMatch.player2.id;

        let scoreHtml = '';

        if (tiebreakScores) {
            // Tiebreak scoring
            scoreHtml = `
                <div class="score-line tiebreak">
                    <span class="score-label">Tiebreak:</span>
                    <span class="score-value">${tiebreakScores[player1Id] || 0} - ${tiebreakScores[player2Id] || 0}</span>
                </div>
            `;
        } else if (pointScores) {
            // Regular game scoring
            scoreHtml = `
                <div class="score-line">
                    <span class="score-label">Points:</span>
                    <span class="score-value">${pointScores[player1Id] || '0'} - ${pointScores[player2Id] || '0'}</span>
                </div>
            `;
        }

        document.getElementById('resumePointScores').innerHTML = scoreHtml;
    }

    setupResumeControls() {
        // Set up event listeners for resume-specific controls
        document.getElementById('resumeNextPointBtn').onclick = () => this.simulateNextPoint();
        document.getElementById('resumeAutoSimulateBtn').onclick = () => this.toggleAutoSimulation();
        document.getElementById('resumeSimulateToEndBtn').onclick = () => this.simulateToEnd();
        document.getElementById('resumeResetMatchBtn').onclick = () => this.resetResumeMatch();
    }

    resetResumeMatch() {
        this.currentMatch = null;
        this.autoSimulation = false;

        // Hide resume simulation UI
        document.getElementById('resumeMatchInfo').style.display = 'none';
        document.getElementById('resumeSimulationControls').style.display = 'none';
        document.getElementById('resumeScoreDisplay').style.display = 'none';

        // Show match selection again
        document.getElementById('resumeMatchList').style.display = 'block';

        // Reset selection
        this.selectedResumeMatch = null;
        document.getElementById('selectedMatchInfo').style.display = 'none';

        // Clear displays
        document.getElementById('resumeLastPoint').innerHTML = '';
        this.hideError();

        // Reload the matches list
        this.loadInProgressMatches();
    }

    // Method to be called when resume tab is activated
    onResumeTabActivated() {
        console.log('Resume tab activated - loading in-progress matches');
        console.log('resumeMatchList element:', this.resumeMatchList);
        console.log('resumeMatchList computed styles:', window.getComputedStyle(this.resumeMatchList));
        console.log('resumeMatchList parent:', this.resumeMatchList?.parentElement);

        this.loadInProgressMatches();

        // Reset selection
        this.selectedResumeMatch = null;
        if (document.getElementById('selectedMatchInfo')) {
            document.getElementById('selectedMatchInfo').style.display = 'none';
        }
    }
}
