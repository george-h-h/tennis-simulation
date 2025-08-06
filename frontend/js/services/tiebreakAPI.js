// API service for tiebreak operations
class TiebreakAPI {
    constructor(baseURL = '/api') {
        this.baseURL = baseURL;
    }

    async getTiebreak(tiebreakId) {
        try {
            const response = await fetch(`${this.baseURL}/tiebreaks/${tiebreakId}`);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || `HTTP error! status: ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('Error fetching tiebreak:', error);
            throw error;
        }
    }

    async getTiebreaksForSet(setId) {
        try {
            const response = await fetch(`${this.baseURL}/sets/${setId}/tiebreaks`);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || `HTTP error! status: ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('Error fetching tiebreaks for set:', error);
            throw error;
        }
    }

    async createTiebreak(setId, player1Id, player2Id) {
        try {
            const response = await fetch(`${this.baseURL}/tiebreaks`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    set_id: setId,
                    player1_id: player1Id,
                    player2_id: player2Id
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || `HTTP error! status: ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error('Error creating tiebreak:', error);
            throw error;
        }
    }
}

// Export for use in other files
window.TiebreakAPI = TiebreakAPI;
