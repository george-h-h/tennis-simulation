// Players page functionality
import { PlayerAPI } from './services/playerAPI.js';
import { CountryDropdown } from './components/CountryDropdown.js';
import { countries } from './data/countries.js';

export class PlayersManager {
    constructor() {
        this.players = [];
        this.filteredPlayers = [];
        this.currentEditingId = null;

        this.initializeElements();
        this.initializeCountryDropdown();
        this.setupEventListeners();
        this.loadPlayers();
    }

    initializeElements() {
        // Form elements
        this.form = document.getElementById('playerForm');
        this.firstNameInput = document.getElementById('firstName');
        this.lastNameInput = document.getElementById('lastName');
        this.countryInput = document.getElementById('playerCountry');
        this.countryDropdownElement = document.getElementById('countryDropdown');
        this.handednessInputs = document.querySelectorAll('input[name="handedness"]');
        this.backhandInputs = document.querySelectorAll('input[name="backhand"]');

        // Error elements
        this.firstNameError = document.getElementById('firstNameError');
        this.lastNameError = document.getElementById('lastNameError');
        this.countryError = document.getElementById('countryError');
        this.handednessError = document.getElementById('handednessError');
        this.backhandError = document.getElementById('backhandError');
        this.successMessage = document.getElementById('successMessage');

        // Search and filter elements
        this.playerSearch = document.getElementById('playerSearch');
        this.countryFilter = document.getElementById('countryFilter');
        this.handednessFilter = document.getElementById('handednessFilter');
        this.backhandFilter = document.getElementById('backhandFilter');
        this.sortFilter = document.getElementById('sortFilter');

        // Display elements
        this.playersList = document.getElementById('playersList');
        this.playerCount = document.getElementById('playerCount');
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

        this.countryInput.addEventListener('countrySelected', () => {
            this.hideError('country');
        });
    }

    setupEventListeners() {
        // Form events
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        this.cancelBtn.addEventListener('click', () => this.resetForm());

        // Search and filter events
        this.playerSearch.addEventListener('input', () => this.filterPlayers());
        this.countryFilter.addEventListener('change', () => this.filterPlayers());
        this.handednessFilter.addEventListener('change', () => this.filterPlayers());
        this.backhandFilter.addEventListener('change', () => this.filterPlayers());
        this.sortFilter.addEventListener('change', () => this.filterPlayers());
    }

    async handleSubmit(e) {
        e.preventDefault();

        // Clear previous errors
        this.hideError('firstName');
        this.hideError('lastName');
        this.hideError('country');
        this.hideError('handedness');
        this.hideError('backhand');

        const firstName = this.firstNameInput.value.trim();
        const lastName = this.lastNameInput.value.trim();
        const country = this.countryDropdown.getValue();
        const handedness = this.getSelectedHandedness();
        const backhand = this.getSelectedBackhand();

        // Validation
        let hasErrors = false;

        if (!firstName) {
            this.showError('firstName', 'First name is required');
            hasErrors = true;
        }

        if (!lastName) {
            this.showError('lastName', 'Last name is required');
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

            if (this.currentEditingId) {
                await PlayerAPI.updatePlayer(this.currentEditingId, firstName, lastName, country, handedness, backhand);
                this.showSuccess('Player updated successfully!');
            } else {
                await PlayerAPI.createPlayer(firstName, lastName, country, handedness, backhand);
                this.showSuccess('Player added successfully!');
            }

            this.resetForm();
            this.loadPlayers();

        } catch (error) {
            console.error('Error:', error);
            this.showError('firstName', 'Failed to save player. Please try again.');
        } finally {
            this.submitBtn.disabled = false;
            this.submitBtn.textContent = this.currentEditingId ? 'Update Player' : 'Add Player';
        }
    }

    async loadPlayers() {
        try {
            this.players = await PlayerAPI.getPlayers();
            this.populateFilters();
            this.filterPlayers();
        } catch (error) {
            console.error('Error loading players:', error);
            this.playersList.innerHTML = '<div class="error">Failed to load players</div>';
        }
    }

    populateFilters() {
        // Populate country filter
        const countries = [...new Set(this.players.map(player => player.country))].sort();
        this.countryFilter.innerHTML = '<option value="">All Countries</option>';
        countries.forEach(country => {
            const option = document.createElement('option');
            option.value = country;
            option.textContent = country;
            this.countryFilter.appendChild(option);
        });
    }

    filterPlayers() {
        const searchTerm = this.playerSearch.value.toLowerCase();
        const countryFilter = this.countryFilter.value;
        const handednessFilter = this.handednessFilter.value;
        const backhandFilter = this.backhandFilter.value;
        const sortOption = this.sortFilter.value;

        // First, filter the players
        this.filteredPlayers = this.players.filter(player => {
            const matchesSearch = !searchTerm ||
                player.name.toLowerCase().includes(searchTerm) ||
                player.first_name.toLowerCase().includes(searchTerm) ||
                player.last_name.toLowerCase().includes(searchTerm);

            const matchesCountry = !countryFilter || player.country === countryFilter;
            const matchesHandedness = !handednessFilter || player.handedness === handednessFilter;
            const matchesBackhand = !backhandFilter || player.backhand === backhandFilter;

            return matchesSearch && matchesCountry && matchesHandedness && matchesBackhand;
        });

        // Then, sort the filtered players
        if (sortOption) {
            this.filteredPlayers.sort((a, b) => {
                switch (sortOption) {
                    case 'name':
                        return a.name.localeCompare(b.name);
                    case 'name-desc':
                        return b.name.localeCompare(a.name);
                    case 'country':
                        return a.country.localeCompare(b.country);
                    case 'rating':
                        return this.calculateOverallRating(b) - this.calculateOverallRating(a);
                    case 'rating-desc':
                        return this.calculateOverallRating(a) - this.calculateOverallRating(b);
                    default:
                        return 0;
                }
            });
        }

        this.renderPlayers();
    }

    renderPlayers() {
        this.playerCount.textContent = this.filteredPlayers.length;

        if (this.filteredPlayers.length === 0) {
            this.playersList.innerHTML = '<div class="no-players">No players found matching your criteria.</div>';
            return;
        }

        this.playersList.innerHTML = this.filteredPlayers.map(player => {
            const overallRating = this.calculateOverallRating(player);
            return `
            <div class="player-card">
                <div class="player-info">
                    <div class="player-header">
                        <div class="player-name">${this.escapeHtml(player.name)}</div>
                        <div class="overall-rating" data-rating="${overallRating}">
                            <span class="rating-label">Overall</span>
                            <span class="rating-value">${overallRating}</span>
                        </div>
                    </div>
                    <div class="player-country">🌍 ${this.escapeHtml(player.country)}</div>
                    <div class="player-handedness">${this.getHandednessIcon(player.handedness)} ${player.handedness === 'LEFT' ? 'Left-handed' : 'Right-handed'}</div>
                    <div class="player-backhand">${this.getBackhandIcon(player.backhand)} ${player.backhand === 'ONE_HANDED' ? 'One-handed backhand' : 'Two-handed backhand'}</div>
                </div>
                <div class="player-actions">
                    <button class="edit-btn" onclick="playersManager.editPlayer(${JSON.stringify(player).replace(/"/g, '&quot;')})">Edit</button>
                    <button class="delete-btn" onclick="playersManager.deletePlayer(${player.id})">Delete</button>
                </div>
            </div>
        `;
        }).join('');
    }

    calculateOverallRating(player) {
        // Calculate average of the 8 main skill ratings (excluding serve_rating)
        const ratings = [
            player.return_rating || 50,
            player.forehand_rating || 50,
            player.backhand_rating || 50,
            player.volley_rating || 50,
            player.power_rating || 50,
            player.feel_rating || 50,
            player.speed_rating || 50,
            player.clutch_rating || 50
        ];

        const sum = ratings.reduce((total, rating) => total + rating, 0);
        const average = sum / ratings.length;

        return Math.round(average);
    }

    editPlayer(player) {
        this.currentEditingId = player.id;
        this.firstNameInput.value = player.first_name || '';
        this.lastNameInput.value = player.last_name || '';
        this.countryDropdown.setValue(player.country);
        this.setHandedness(player.handedness);
        this.setBackhand(player.backhand);
        this.submitBtn.textContent = 'Update Player';
        this.cancelBtn.style.display = 'inline-block';
        this.firstNameInput.focus();

        // Scroll to form
        document.getElementById('addPlayerSection').scrollIntoView({ behavior: 'smooth' });
    }

    async deletePlayer(id) {
        if (!confirm('Are you sure you want to delete this player?')) {
            return;
        }

        try {
            await PlayerAPI.deletePlayer(id);
            this.showSuccess('Player deleted successfully!');
            this.loadPlayers();
        } catch (error) {
            console.error('Error deleting player:', error);
            alert('Failed to delete player. Please try again.');
        }
    }

    resetForm() {
        this.form.reset();
        this.currentEditingId = null;
        this.countryDropdown.reset();
        this.setHandedness('RIGHT');
        this.setBackhand('TWO_HANDED');
        this.hideError('firstName');
        this.hideError('lastName');
        this.hideError('country');
        this.hideError('handedness');
        this.hideError('backhand');
        this.submitBtn.textContent = 'Add Player';
        this.cancelBtn.style.display = 'none';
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

    showError(field, message) {
        const errorMap = {
            'firstName': this.firstNameError,
            'lastName': this.lastNameError,
            'country': this.countryError,
            'handedness': this.handednessError,
            'backhand': this.backhandError
        };

        const errorElement = errorMap[field];
        if (errorElement) {
            errorElement.textContent = message;
            errorElement.style.display = 'block';
        }
    }

    hideError(field) {
        const errorMap = {
            'firstName': this.firstNameError,
            'lastName': this.lastNameError,
            'country': this.countryError,
            'handedness': this.handednessError,
            'backhand': this.backhandError
        };

        const errorElement = errorMap[field];
        if (errorElement) {
            errorElement.style.display = 'none';
        }
    }

    showSuccess(message) {
        this.successMessage.textContent = message;
        this.successMessage.style.display = 'block';
        setTimeout(() => {
            this.successMessage.style.display = 'none';
        }, 3000);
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
    window.playersManager = new PlayersManager();
});
