// API service for player operations
export class PlayerAPI {
    static async createPlayer(firstName, lastName, country, handedness, backhand) {
        const response = await fetch('/api/players', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ firstName, lastName, country, handedness, backhand })
        });

        const result = await response.json();

        if (!result.success) {
            throw new Error(result.error);
        }

        return result;
    }

    static async updatePlayer(id, firstName, lastName, country, handedness, backhand) {
        const response = await fetch(`/api/players/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ firstName, lastName, country, handedness, backhand })
        });

        const result = await response.json();

        if (!result.success) {
            throw new Error(result.error);
        }

        return result;
    }

    static async deletePlayer(id) {
        const response = await fetch(`/api/players/${id}`, {
            method: 'DELETE'
        });

        const result = await response.json();

        if (!result.success) {
            throw new Error(result.error);
        }

        return result;
    }

    static async getPlayers() {
        const response = await fetch('/api/players');
        const result = await response.json();

        if (!result.success) {
            throw new Error(result.error);
        }

        return result.data;
    }
}
