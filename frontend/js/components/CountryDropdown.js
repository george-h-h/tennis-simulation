// Country dropdown component
export class CountryDropdown {
    constructor(inputElement, dropdownElement, buttonElement, countries) {
        this.input = inputElement;
        this.dropdown = dropdownElement;
        this.button = buttonElement;
        this.countries = countries;
        this.filteredCountries = [];
        this.selectedIndex = -1;
        this.selectedCountry = '';

        this.setupEventListeners();
    }

    setupEventListeners() {
        this.input.addEventListener('input', (e) => this.handleInput(e));
        this.input.addEventListener('focus', () => this.show());
        this.input.addEventListener('blur', () => {
            // Delay hiding to allow for option selection
            setTimeout(() => this.hide(), 150);
        });
        this.input.addEventListener('keydown', (e) => this.handleKeyDown(e));
        this.button.addEventListener('click', () => this.toggle());

        document.addEventListener('click', (e) => {
            if (!e.target.closest('.country-dropdown')) {
                this.hide();
            }
        });
    }

    handleInput(e) {
        const value = e.target.value.toLowerCase();
        this.selectedCountry = '';
        this.selectedIndex = -1;

        this.filteredCountries = this.countries.filter(country =>
            country.toLowerCase().includes(value)
        );

        this.updateDropdown();
        this.show();
    }

    handleKeyDown(e) {
        if (!this.filteredCountries.length) return;

        switch(e.key) {
            case 'ArrowDown':
                e.preventDefault();
                this.selectedIndex = Math.min(this.selectedIndex + 1, this.filteredCountries.length - 1);
                this.updateSelection();
                break;
            case 'ArrowUp':
                e.preventDefault();
                this.selectedIndex = Math.max(this.selectedIndex - 1, -1);
                this.updateSelection();
                break;
            case 'Enter':
                e.preventDefault();
                if (this.selectedIndex >= 0) {
                    this.selectCountry(this.filteredCountries[this.selectedIndex]);
                }
                break;
            case 'Escape':
                this.hide();
                break;
        }
    }

    updateDropdown() {
        this.dropdown.innerHTML = '';

        if (this.filteredCountries.length === 0) {
            this.dropdown.innerHTML = '<div class="country-option">No countries found</div>';
        } else {
            this.filteredCountries.forEach((country, index) => {
                const option = document.createElement('div');
                option.className = 'country-option';
                option.textContent = country;
                option.addEventListener('click', () => this.selectCountry(country));
                this.dropdown.appendChild(option);
            });
        }
    }

    updateSelection() {
        const options = this.dropdown.querySelectorAll('.country-option');
        options.forEach((option, index) => {
            option.classList.toggle('selected', index === this.selectedIndex);
        });

        if (this.selectedIndex >= 0) {
            options[this.selectedIndex].scrollIntoView({ block: 'nearest' });
        }
    }

    selectCountry(country) {
        this.input.value = country;
        this.selectedCountry = country;
        this.hide();

        // Dispatch custom event for form validation
        this.input.dispatchEvent(new CustomEvent('countrySelected', {
            detail: { country }
        }));
    }

    show() {
        // If no filtered countries exist yet, show all countries
        if (this.filteredCountries.length === 0 && !this.input.value) {
            this.filteredCountries = [...this.countries];
            this.updateDropdown();
        }

        if (this.filteredCountries.length > 0) {
            this.dropdown.style.display = 'block';
        }
    }

    hide() {
        this.dropdown.style.display = 'none';
        this.selectedIndex = -1;
    }

    toggle() {
        if (this.dropdown.style.display === 'block') {
            this.hide();
        } else {
            this.show();
        }
    }

    getValue() {
        return this.input.value.trim();
    }

    setValue(value) {
        this.input.value = value;
        this.selectedCountry = value;
    }

    isValid() {
        return this.countries.includes(this.getValue());
    }

    reset() {
        this.input.value = '';
        this.selectedCountry = '';
        this.hide();
    }
}
