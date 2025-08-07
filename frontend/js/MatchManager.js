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
        this.matchBreakdown = document.getElementById('matchBreakdown');
        this.pointByPointContent = document.getElementById('pointByPointDisplay');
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
            this.displayMatchBreakdown(result.data);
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
        console.log('viewMatchDetails called with matchId:', matchId);
        try {
            // First try to find the match in the already loaded data
            let match = this.matches.find(m => m.id === matchId);
            console.log('Found match in local data:', match);
            
            // If the match doesn't have detailed game/set data, fetch it from the API
            if (match && (!match.sets || match.sets.length === 0)) {
                console.log('Match lacks detailed data, fetching from API...');
                try {
                    const response = await fetch(`/api/matches/${matchId}`);
                    const result = await response.json();
                    if (result.success && result.data) {
                        match = result.data;
                        console.log('Fetched detailed match data:', match);
                    }
                } catch (apiError) {
                    console.warn('Failed to fetch detailed match data:', apiError);
                    // Continue with existing data
                }
            }
            
            if (match) {
                console.log('About to call displayMatchBreakdown with match:', match);
                // Add a small delay to ensure DOM elements are available
                setTimeout(() => {
                    this.displayMatchBreakdown(match);
                }, 100);
            } else {
                console.error('Match not found:', matchId);
                this.showError('Match not found');
            }
        } catch (error) {
            console.error('Error viewing match details:', error);
            this.showError('Failed to load match details');
        }
    }

    // Legacy method name for backwards compatibility (in case there are cached references)
    displayGameBreakdown(matchData) {
        console.warn('displayGameBreakdown called - redirecting to displayMatchBreakdown');
        this.displayMatchBreakdown(matchData);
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

    displayMatchBreakdown(matchData) {
        console.log('displayMatchBreakdown v2025080601 called with:', matchData);
        
        // Store match data for set switching
        this.currentMatchData = matchData;
        
        if (!matchData || !matchData.sets) {
            if (this.matchBreakdown) {
                this.matchBreakdown.style.display = 'none';
            }
            return;
        }

        // Update player information - with null checks
        const player1Name = matchData.player1?.last_name || matchData.player1?.name || 'Player 1';
        const player2Name = matchData.player2?.last_name || matchData.player2?.name || 'Player 2';
        
        const player1NameElement = document.getElementById('breakdownPlayer1Name');
        const player2NameElement = document.getElementById('breakdownPlayer2Name');
        const player1RankingElement = document.getElementById('breakdownPlayer1Ranking');
        const player2RankingElement = document.getElementById('breakdownPlayer2Ranking');
        const finalScoreElement = document.getElementById('finalScore');
        
        if (player1NameElement) player1NameElement.textContent = player1Name;
        if (player2NameElement) player2NameElement.textContent = player2Name;
        
        // Remove ATP rankings since they're not available in our data
        if (player1RankingElement) player1RankingElement.style.display = 'none';
        if (player2RankingElement) player2RankingElement.style.display = 'none';

        // Calculate final score
        const finalScore = this.calculateFinalScore(matchData);
        if (finalScoreElement) finalScoreElement.textContent = finalScore;

        // Update set navigation tabs
        this.updateSetNavigation(matchData.sets.length);

        // Generate point-by-point content for the first set
        this.generatePointByPointContent(matchData);

        // Set up event listeners for tabs
        this.setupTabEventListeners();

        // Show the point-by-point tab by default (instead of summary)
        this.showTabContent('pointByPoint');

        // Show the breakdown
        if (this.matchBreakdown) {
            this.matchBreakdown.style.display = 'block';
            this.matchBreakdown.scrollIntoView({ behavior: 'smooth' });
        }
        
        console.log('displayMatchBreakdown completed successfully');
    }

    generatePointByPointContentForSet(matchData, setData, setNumber) {
        console.log(`generatePointByPointContentForSet called for set ${setNumber}:`, setData);
        
        if (!this.pointByPointContent) {
            console.warn('pointByPointContent element not found');
            return;
        }
        
        if (!setData || !setData.games) {
            console.warn(`No games data for set ${setNumber}:`, setData);
            this.pointByPointContent.innerHTML = `<div class="no-data">No point data available for Set ${setNumber}</div>`;
            return;
        }

        let html = '';
        const games = setData.games.sort((a, b) => a.game_number - b.game_number);
        
        // Track running game score throughout the set
        let player1Games = 0;
        let player2Games = 0;

        games.forEach(game => {
            // Update game score based on who won this game
            if (game.winner) {
                if (game.winner.id === matchData.player1.id) {
                    player1Games++;
                } else if (game.winner.id === matchData.player2.id) {
                    player2Games++;
                }

                // Determine if this was a service break
                const isServeLoss = game.server && game.server.id !== game.winner.id;
                const serverName = game.server ? (game.server.last_name || game.server.name) : 'Unknown';
                const winnerName = game.winner.last_name || game.winner.name;
                
                // Create point progression for this game
                const points = game.points ? game.points.sort((a, b) => a.point_number - b.point_number) : [];
                let pointScoreProgression = '';
                
                if (points.length > 0) {
                    // Generate tennis score progression (0, 15, 30, 40, game)
                    const scoreMap = ['0', '15', '30', '40'];
                    let p1Score = 0, p2Score = 0;
                    const progressionScores = [];
                    
                    points.forEach(point => {
                        if (point.winner_id === matchData.player1.id) {
                            p1Score++;
                        } else {
                            p2Score++;
                        }
                        
                        // Handle deuce scenarios and advantage
                        let displayScore;
                        if (p1Score >= 3 && p2Score >= 3) {
                            if (p1Score === p2Score) {
                                displayScore = 'Deuce';
                            } else if (p1Score > p2Score) {
                                displayScore = `Adv ${matchData.player1.last_name || matchData.player1.name}`;
                            } else {
                                displayScore = `Adv ${matchData.player2.last_name || matchData.player2.name}`;
                            }
                        } else {
                            const score1 = p1Score >= 4 ? 'Game' : (scoreMap[p1Score] || p1Score.toString());
                            const score2 = p2Score >= 4 ? 'Game' : (scoreMap[p2Score] || p2Score.toString());
                            displayScore = `${score1} - ${score2}`;
                        }
                        
                        progressionScores.push(displayScore);
                    });
                    
                    pointScoreProgression = progressionScores.join(', ');
                } else {
                    // Fallback if no point data
                    pointScoreProgression = 'Game completed';
                }

                // Add the game result
                html += `
                    <div class="point-breakdown">
                        <div class="point-score-line ${isServeLoss ? 'lost-serve' : ''}">
                            ${isServeLoss ? '<span class="serve-indicator">LOST SERVE</span>' : ''}
                            <div class="point-number">${player1Games} - ${player2Games}</div>
                            ${isServeLoss ? '<span class="serve-loss-badge">BP</span>' : ''}
                        </div>
                        <div class="point-time">${pointScoreProgression}</div>
                        <div class="game-info">Game ${game.game_number}: ${winnerName} ${isServeLoss ? 'breaks' : 'holds'} (Server: ${serverName})</div>
                    </div>
                `;
            }
        });

        // Add tiebreak information if it exists
        if (setData.tiebreak) {
            const tiebreak = setData.tiebreak;
            const tiebreakWinner = tiebreak.winner;
            const tiebreakPoints = tiebreak.points_won || {};
            
            // Add tiebreak header
            html += `
                <div class="tiebreak-header">
                    <div class="tiebreak-title">TIEBREAK</div>
                    <div class="tiebreak-final-score">${tiebreak.score || 'Score N/A'}</div>
                </div>
            `;

            // Show point-by-point tiebreak progression if points exist
            if (tiebreak.points && tiebreak.points.length > 0) {
                const points = tiebreak.points.sort((a, b) => a.point_number - b.point_number);
                let p1TbPoints = 0, p2TbPoints = 0;
                
                points.forEach(point => {
                    // Update tiebreak score based on point winner
                    if (point.winner_id === matchData.player1.id) {
                        p1TbPoints++;
                    } else if (point.winner_id === matchData.player2.id) {
                        p2TbPoints++;
                    }
                    
                    const serverName = point.server ? (point.server.last_name || point.server.name) : 'Unknown';
                    const winnerName = point.winner ? (point.winner.last_name || point.winner.name) : 'Unknown';
                    const serveType = point.serve_number === 1 ? '1st' : '2nd';
                    
                    html += `
                        <div class="point-breakdown tiebreak-point">
                            <div class="point-score-line">
                                <div class="point-number">${p1TbPoints} - ${p2TbPoints}</div>
                                <span class="serve-indicator">TB</span>
                            </div>
                            <div class="point-time">Point ${point.point_number}</div>
                            <div class="game-info">${winnerName} wins point (${serverName} ${serveType} serve)</div>
                        </div>
                    `;
                });
            } else {
                // Fallback if no detailed point data
                const finalScore = tiebreak.score || `${tiebreakPoints[matchData.player1.id] || 0}-${tiebreakPoints[matchData.player2.id] || 0}`;
                html += `
                    <div class="point-breakdown tiebreak-summary">
                        <div class="point-score-line">
                            <div class="point-number">FINAL</div>
                        </div>
                        <div class="point-time">Final Score: ${finalScore}</div>
                        <div class="game-info">Winner: ${tiebreakWinner?.last_name || tiebreakWinner?.name || 'Unknown'}</div>
                    </div>
                `;
            }
        }

        try {
            const finalHtml = html || `<div class="no-data">No games available for Set ${setNumber}</div>`;
            console.log(`Setting point-by-point content for set ${setNumber}:`, finalHtml.substring(0, 200) + '...');
            this.pointByPointContent.innerHTML = finalHtml;
        } catch (error) {
            console.error('Error setting innerHTML for pointByPointContent:', error);
        }
    }

    calculateFinalScore(matchData) {
        let player1Sets = 0;
        let player2Sets = 0;

        matchData.sets.forEach(set => {
            if (set.winner) {
                if (set.winner.id === matchData.player1.id) {
                    player1Sets++;
                } else if (set.winner.id === matchData.player2.id) {
                    player2Sets++;
                }
            }
        });

        return `${player1Sets} - ${player2Sets}`;
    }

    updateSetNavigation(numSets) {
        const setNavTabs = document.getElementById('setNavTabs');
        if (!setNavTabs) return;
        
        let tabsHtml = '';
        
        for (let i = 1; i <= numSets; i++) {
            const activeClass = i === 1 ? 'active' : '';
            tabsHtml += `<button class="set-tab ${activeClass}" data-set="${i}">SET ${i}</button>`;
        }
        
        setNavTabs.innerHTML = tabsHtml;
    }

    generatePointByPointContent(matchData) {
        console.log('generatePointByPointContent called with:', matchData);
        
        if (!matchData || !matchData.sets || matchData.sets.length === 0) {
            console.warn('No match data or sets available');
            if (this.pointByPointContent) {
                this.pointByPointContent.innerHTML = '<div class="no-data">No match data available</div>';
            }
            return;
        }
        
        // Generate content for the first set by default
        const firstSet = matchData.sets[0];
        console.log('Generating content for first set:', firstSet);
        this.generatePointByPointContentForSet(matchData, firstSet, 1);
    }

    generateRealisticPointTimes(pointCount) {
        if (pointCount <= 4) {
            return "0:15, 0:30, 0:40";
        } else if (pointCount <= 6) {
            return "15:0, 15:15, 15:30, 15:40, 30:40, 40:40";
        } else {
            return "15:0, 15:15, 15:30, 15:40, 30:40, 40:40, 40:A";
        }
    }

    formatPointScore(point, matchData) {
        // This is a simplified score format - you might want to enhance this
        // to show actual tennis scoring (0, 15, 30, 40, etc.)
        const isPlayer1Winner = point.winner_id === matchData.player1.id;
        return isPlayer1Winner ? '1 - 0' : '0 - 1';
    }

    isServeLoss(point, game, matchData) {
        // Determine if this point resulted in a service break
        if (!game.server || !point.winner_id) return false;
        
        // If the server lost the point and it's a game-ending point, it's a break
        return game.server.id !== point.winner_id && point.point_number === (game.points?.length || 1);
    }

    formatPointTime(pointNumber) {
        // Generate realistic point times
        const minutes = Math.floor(pointNumber / 4);
        const seconds = (pointNumber * 15) % 60;
        return `0:${minutes.toString().padStart(2, '0')}, 0:${seconds.toString().padStart(2, '0')}`;
    }

    setupTabEventListeners() {
        // Set tab event listeners
        const setTabs = document.querySelectorAll('.set-tab');
        setTabs.forEach(tab => {
            tab.addEventListener('click', (e) => {
                // Remove active class from all tabs
                setTabs.forEach(t => t.classList.remove('active'));
                // Add active class to clicked tab
                e.target.classList.add('active');
                
                // Update set title
                const setNumber = e.target.dataset.set;
                const currentSetTitle = document.getElementById('currentSetTitle');
                if (currentSetTitle) {
                    currentSetTitle.textContent = `POINT BY POINT • SET ${setNumber}`;
                }
                
                // Generate content for the selected set
                if (this.currentMatchData && this.currentMatchData.sets) {
                    const selectedSet = this.currentMatchData.sets[setNumber - 1];
                    if (selectedSet) {
                        this.generatePointByPointContentForSet(this.currentMatchData, selectedSet, setNumber);
                    }
                }
            });
        });

        // Match tab event listeners
        const matchTabs = document.querySelectorAll('.match-tab');
        matchTabs.forEach(tab => {
            tab.addEventListener('click', (e) => {
                // Remove active class from all tabs
                matchTabs.forEach(t => t.classList.remove('active'));
                // Add active class to clicked tab
                e.target.classList.add('active');
                
                // Show/hide tab content
                this.showTabContent(e.target.dataset.tab);
            });
        });
    }

    showTabContent(tabName) {
        // Hide all tab content
        const tabContents = document.querySelectorAll('.tab-content');
        tabContents.forEach(content => {
            content.style.display = 'none';
        });

        // Show selected tab content
        switch(tabName) {
            case 'summary':
                const summaryContent = document.getElementById('summaryContent');
                if (summaryContent) summaryContent.style.display = 'block';
                break;
            case 'stats':
                const statsContent = document.getElementById('statsContent');
                if (statsContent) {
                    statsContent.style.display = 'block';
                    this.calculateAndDisplayStats();
                }
                break;
            case 'pointByPoint':
                const pointByPointContent = document.getElementById('pointByPointContent');
                if (pointByPointContent) {
                    pointByPointContent.style.display = 'block';
                    // Regenerate point-by-point content when tab is clicked
                    if (this.currentMatchData) {
                        this.generatePointByPointContent(this.currentMatchData);
                    }
                }
                break;
        }
    }

    calculateAndDisplayStats() {
        if (!this.currentMatchData) return;

        const player1Stats = this.calculatePlayerServeStats(this.currentMatchData, this.currentMatchData.player1.id);
        const player2Stats = this.calculatePlayerServeStats(this.currentMatchData, this.currentMatchData.player2.id);

        // Update player names
        const statsPlayer1Name = document.getElementById('statsPlayer1Name');
        const statsPlayer2Name = document.getElementById('statsPlayer2Name');
        if (statsPlayer1Name) statsPlayer1Name.textContent = this.currentMatchData.player1.last_name || this.currentMatchData.player1.name;
        if (statsPlayer2Name) statsPlayer2Name.textContent = this.currentMatchData.player2.last_name || this.currentMatchData.player2.name;

        // Update player 1 stats
        this.updatePlayerStats(1, player1Stats);
        // Update player 2 stats
        this.updatePlayerStats(2, player2Stats);
    }

    calculatePlayerServeStats(matchData, playerId) {
        let totalServePoints = 0;
        let firstServes = 0;
        let firstServesWon = 0;
        let secondServes = 0;
        let secondServesWon = 0;

        // Calculate from all games and tiebreaks
        matchData.sets.forEach(set => {
            // Regular games
            if (set.games) {
                set.games.forEach(game => {
                    if (game.server && game.server.id === playerId && game.points) {
                        game.points.forEach(point => {
                            if (point.server && point.server.id === playerId) {
                                totalServePoints++;
                                if (point.serve_number === 1) {
                                    firstServes++;
                                    if (point.winner && point.winner.id === playerId) {
                                        firstServesWon++;
                                    }
                                } else if (point.serve_number === 2) {
                                    secondServes++;
                                    if (point.winner && point.winner.id === playerId) {
                                        secondServesWon++;
                                    }
                                }
                            }
                        });
                    }
                });
            }

            // Tiebreaks
            if (set.tiebreak && set.tiebreak.points) {
                set.tiebreak.points.forEach(point => {
                    if (point.server && point.server.id === playerId) {
                        totalServePoints++;
                        if (point.serve_number === 1) {
                            firstServes++;
                            if (point.winner && point.winner.id === playerId) {
                                firstServesWon++;
                            }
                        } else if (point.serve_number === 2) {
                            secondServes++;
                            if (point.winner && point.winner.id === playerId) {
                                secondServesWon++;
                            }
                        }
                    }
                });
            }
        });

        return {
            firstServePercentage: totalServePoints > 0 ? Math.round((firstServes / totalServePoints) * 100) : 0,
            firstServeWonPercentage: firstServes > 0 ? Math.round((firstServesWon / firstServes) * 100) : 0,
            secondServeWonPercentage: secondServes > 0 ? Math.round((secondServesWon / secondServes) * 100) : 0
        };
    }

    updatePlayerStats(playerNumber, stats) {
        // First serve percentage
        const firstServeValue = document.getElementById(`player${playerNumber}FirstServeValue`);
        const firstServeFill = document.getElementById(`player${playerNumber}FirstServeFill`);
        if (firstServeValue) firstServeValue.textContent = `${stats.firstServePercentage}%`;
        if (firstServeFill) firstServeFill.style.width = `${stats.firstServePercentage}%`;

        // First serve won percentage  
        const firstServeWonValue = document.getElementById(`player${playerNumber}FirstServeWonValue`);
        const firstServeWonFill = document.getElementById(`player${playerNumber}FirstServeWonFill`);
        if (firstServeWonValue) firstServeWonValue.textContent = `${stats.firstServeWonPercentage}%`;
        if (firstServeWonFill) firstServeWonFill.style.width = `${stats.firstServeWonPercentage}%`;

        // Second serve won percentage
        const secondServeWonValue = document.getElementById(`player${playerNumber}SecondServeWonValue`);
        const secondServeWonFill = document.getElementById(`player${playerNumber}SecondServeWonFill`);
        if (secondServeWonValue) secondServeWonValue.textContent = `${stats.secondServeWonPercentage}%`;
        if (secondServeWonFill) secondServeWonFill.style.width = `${stats.secondServeWonPercentage}%`;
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
