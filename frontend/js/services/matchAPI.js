// API service for match operations
export class MatchAPI {
    static async createMatch(player1Id, player2Id, bestOf = 3) {
        const response = await fetch('/api/matches', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                player1_id: player1Id,
                player2_id: player2Id,
                best_of: bestOf
            })
        });

        const result = await response.json();

        if (!result.success) {
            throw new Error(result.error);
        }

        return result;
    }

    static async getMatches() {
        const response = await fetch('/api/matches');
        const result = await response.json();

        if (!result.success) {
            throw new Error(result.error);
        }

        return result.data;
    }

    static async deleteMatch(id) {
        const response = await fetch(`/api/matches/${id}`, {
            method: 'DELETE'
        });

        const result = await response.json();

        if (!result.success) {
            throw new Error(result.error);
        }

        return result;
    }

    static async getPlayerMatches(playerId) {
        const response = await fetch(`/api/players/${playerId}/matches`);
        const result = await response.json();

        if (!result.success) {
            throw new Error(result.error);
        }

        return result.data;
    }

    static async createMatchForSimulation(player1Id, player2Id, bestOf = 3) {
        const response = await fetch('/api/matches/simulate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                player1_id: player1Id,
                player2_id: player2Id,
                best_of: bestOf
            })
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || 'Failed to create match for simulation');
        }

        return result;
    }

    static async simulateNextPoint(matchId) {
        const response = await fetch(`/api/matches/${matchId}/next-point`, {
            method: 'POST'
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || 'Failed to simulate next point');
        }

        return result;
    }

    static async getMatchState(matchId) {
        const response = await fetch(`/api/matches/${matchId}/state`);

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || 'Failed to get match state');
        }

        return result;
    }

    static async simulateToEnd(matchId) {
        const response = await fetch(`/api/matches/${matchId}/simulate-to-end`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to simulate match to end');
        }

        return await response.json();
    }

    static async getInProgressMatches() {
        const response = await fetch('/api/matches/in-progress');

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to get in-progress matches');
        }

        const data = await response.json();
        return data.matches;
    }

    static async resumeMatch(matchId) {
        const response = await fetch(`/api/matches/${matchId}/resume`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'Failed to resume match');
        }

        return await response.json();
    }
}
