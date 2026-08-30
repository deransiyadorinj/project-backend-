/**
 * Tamil Ji Holidays - Frontend API Integration
 * Connects frontend forms to Flask backend
 */

// API Configuration
const API_CONFIG = {
    BASE_URL: 'http://127.0.0.1:5000/api',
    TIMEOUT: 30000
};

// API Helper Class
class TamilJiAPI {
    constructor(baseUrl = API_CONFIG.BASE_URL) {
        this.baseUrl = baseUrl;
        this.token = localStorage.getItem('access_token');
    }

    // Set authentication token
    setToken(token) {
        this.token = token;
        localStorage.setItem('access_token', token);
    }

    // Clear authentication
    clearAuth() {
        this.token = null;
        localStorage.removeItem('access_token');
        localStorage.removeItem('user_data');
    }

    // Make API request
    async request(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers
        };

        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }

        const config = {
            ...options,
            headers
        };

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok) {
                throw new APIError(data.message || 'Request failed', response.status, data);
            }

            return data;
        } catch (error) {
            if (error instanceof APIError) {
                throw error;
            }
            throw new APIError(error.message || 'Network error', 0, {});
        }
    }

    // ==================== AUTH ENDPOINTS ====================

    // Register new user
    async register(userData) {
        const response = await this.request('/auth/register', {
            method: 'POST',
            body: JSON.stringify({
                full_name: userData.full_name,
                email: userData.email,
                phone: userData.phone,
                password: userData.password
            })
        });

        if (response.success && response.data.access_token) {
            this.setToken(response.data.access_token);
            localStorage.setItem('user_data', JSON.stringify(response.data.user));
        }

        return response;
    }

    // User login
    async login(credentials) {
        const response = await this.request('/auth/login', {
            method: 'POST',
            body: JSON.stringify({
                email: credentials.email,
                phone: credentials.phone,
                password: credentials.password
            })
        });

        if (response.success && response.data.access_token) {
            this.setToken(response.data.access_token);
            localStorage.setItem('user_data', JSON.stringify(response.data.user));
        }

        return response;
    }

    // Admin login
    async adminLogin(credentials) {
        const response = await this.request('/auth/admin/login', {
            method: 'POST',
            body: JSON.stringify({
                email: credentials.email,
                password: credentials.password
            })
        });

        if (response.success && response.data.access_token) {
            this.setToken(response.data.access_token);
            localStorage.setItem('admin_data', JSON.stringify(response.data.admin));
        }

        return response;
    }

    // Logout
    async logout() {
        try {
            await this.request('/auth/logout', { method: 'POST' });
        } finally {
            this.clearAuth();
        }
    }

    // Get user profile
    async getProfile() {
        return this.request('/auth/profile');
    }

    // Update profile
    async updateProfile(userData) {
        return this.request('/auth/profile', {
            method: 'PUT',
            body: JSON.stringify(userData)
        });
    }

    // Change password
    async changePassword(currentPassword, newPassword) {
        return this.request('/auth/change-password', {
            method: 'POST',
            body: JSON.stringify({
                current_password: currentPassword,
                new_password: newPassword
            })
        });
    }

    // ==================== TOUR BOOKING ENDPOINTS ====================

    // Create tour booking
    async createTourBooking(bookingData) {
        return this.request('/tour-bookings', {
            method: 'POST',
            body: JSON.stringify({
                full_name: bookingData.full_name,
                phone: bookingData.phone,
                email: bookingData.email,
                trip_type: bookingData.trip_type,
                from_location: bookingData.from_location,
                destination: bookingData.destination,
                travel_date: bookingData.travel_date,
                return_date: bookingData.return_date,
                passenger_count: parseInt(bookingData.passenger_count),
                vehicle_preference: bookingData.vehicle_preference || 'any',
                special_requirements: bookingData.special_requirements,
                tour_package_id: bookingData.tour_package_id
            })
        });
    }

    // Get tour bookings
    async getTourBookings(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/tour-bookings${query ? '?' + query : ''}`);
    }

    // Get single tour booking
    async getTourBooking(bookingId) {
        return this.request(`/tour-bookings/${bookingId}`);
    }

    // Cancel tour booking
    async cancelTourBooking(bookingId) {
        return this.request(`/tour-bookings/${bookingId}/cancel`, {
            method: 'POST'
        });
    }

    // ==================== VEHICLE BOOKING ENDPOINTS ====================

    // Create vehicle booking
    async createVehicleBooking(bookingData) {
        return this.request('/vehicle-bookings', {
            method: 'POST',
            body: JSON.stringify({
                full_name: bookingData.full_name,
                phone: bookingData.phone,
                email: bookingData.email,
                vehicle_type: bookingData.vehicle_type,
                rental_type: bookingData.rental_type,
                pickup_location: bookingData.pickup_location,
                drop_location: bookingData.drop_location,
                pickup_date: bookingData.pickup_date,
                pickup_time: bookingData.pickup_time,
                passenger_count: parseInt(bookingData.passenger_count) || 1,
                estimated_km: parseFloat(bookingData.estimated_km),
                additional_notes: bookingData.additional_notes
            })
        });
    }

    // Get vehicle bookings
    async getVehicleBookings(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/vehicle-bookings${query ? '?' + query : ''}`);
    }

    // Get single vehicle booking
    async getVehicleBooking(bookingId) {
        return this.request(`/vehicle-bookings/${bookingId}`);
    }

    // Cancel vehicle booking
    async cancelVehicleBooking(bookingId) {
        return this.request(`/vehicle-bookings/${bookingId}/cancel`, {
            method: 'POST'
        });
    }

    // ==================== QUOTE ENDPOINTS ====================

    // Submit quote request
    async submitQuote(quoteData) {
        return this.request('/quotes', {
            method: 'POST',
            body: JSON.stringify({
                name: quoteData.name,
                phone: quoteData.phone,
                email: quoteData.email,
                destination: quoteData.destination,
                group_size: parseInt(quoteData.group_size),
                travel_date: quoteData.travel_date,
                description: quoteData.description,
                estimated_budget: parseFloat(quoteData.estimated_budget)
            })
        });
    }

    // Get quote requests
    async getQuotes(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/quotes${query ? '?' + query : ''}`);
    }

    // Get user's quotes
    async getMyQuotes() {
        return this.request('/my-quotes');
    }

    // ==================== CONTACT ENDPOINTS ====================

    // Submit contact form
    async submitContact(contactData) {
        return this.request('/contact', {
            method: 'POST',
            body: JSON.stringify({
                name: contactData.name,
                phone: contactData.phone,
                email: contactData.email,
                subject: contactData.subject,
                message: contactData.message
            })
        });
    }

    // Get contact messages
    async getContacts(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/contact${query ? '?' + query : ''}`);
    }

    // ==================== PACKAGE ENDPOINTS ====================

    // Get all packages
    async getPackages(params = {}) {
        const query = new URLSearchParams(params).toString();
        return this.request(`/packages${query ? '?' + query : ''}`);
    }

    // Get featured packages
    async getFeaturedPackages() {
        return this.request('/packages/featured');
    }

    // Get single package
    async getPackage(packageId) {
        return this.request(`/packages/${packageId}`);
    }

    // Get package categories
    async getCategories() {
        return this.request('/packages/categories');
    }

    // ==================== USER BOOKINGS ====================

    // Get all user bookings
    async getMyBookings() {
        return this.request('/my-bookings');
    }

    // Check if user is logged in
    isLoggedIn() {
        return !!this.token;
    }

    // Get stored user data
    getUserData() {
        const userData = localStorage.getItem('user_data');
        return userData ? JSON.parse(userData) : null;
    }
}

// Custom API Error class
class APIError extends Error {
    constructor(message, status, data) {
        super(message);
        this.status = status;
        this.data = data;
        this.name = 'APIError';
    }
}

// Create global API instance
const api = new TamilJiAPI();

// ==================== FORM HANDLERS ====================

/**
 * Initialize API form handlers
 * Call this function after DOM is loaded
 */
function initAPIHandlers() {
    // Tour Booking Form
    const tourBookingForm = document.querySelector('#booking .tour-booking-form');
    if (tourBookingForm) {
        tourBookingForm.addEventListener('submit', handleTourBookingSubmit);
    }

    // Vehicle Booking Form
    const vehicleForm = document.querySelector('#booking .vehicle-booking-form');
    if (vehicleForm) {
        vehicleForm.addEventListener('submit', handleVehicleBookingSubmit);
    }

    // Quick Quote Form
    const quoteForm = document.querySelector('#booking .quick-quote-form');
    if (quoteForm) {
        quoteForm.addEventListener('submit', handleQuoteSubmit);
    }

    // Contact Form
    const contactForm = document.querySelector('#contact form');
    if (contactForm) {
        contactForm.addEventListener('submit', handleContactSubmit);
    }

    // Login Form
    const loginForm = document.querySelector('.login-modal form');
    if (loginForm) {
        loginForm.addEventListener('submit', handleLoginSubmit);
    }

    // Register Form
    const registerForm = document.querySelector('.register-modal form');
    if (registerForm) {
        registerForm.addEventListener('submit', handleRegisterSubmit);
    }

    // Update UI based on auth state
    updateAuthUI();
}

// Tour Booking Handler
async function handleTourBookingSubmit(e) {
    e.preventDefault();

    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;

    try {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Submitting...';

        const formData = {
            full_name: form.querySelector('[name="full_name"]')?.value,
            phone: form.querySelector('[name="phone"]')?.value,
            email: form.querySelector('[name="email"]')?.value,
            trip_type: form.querySelector('[name="trip_type"]')?.value,
            from_location: form.querySelector('[name="from_location"]')?.value,
            destination: form.querySelector('[name="destination"]')?.value,
            travel_date: form.querySelector('[name="travel_date"]')?.value,
            return_date: form.querySelector('[name="return_date"]')?.value,
            passenger_count: form.querySelector('[name="passenger_count"]')?.value,
            vehicle_preference: form.querySelector('[name="vehicle_preference"]')?.value,
            special_requirements: form.querySelector('[name="special_requirements"]')?.value
        };

        const response = await api.createTourBooking(formData);

        showSuccessMessage('Tour Booking Submitted!', `Reference: ${response.data.booking.booking_reference}`);
        form.reset();

    } catch (error) {
        showErrorMessage(error.message || 'Failed to submit booking');
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
    }
}

// Vehicle Booking Handler
async function handleVehicleBookingSubmit(e) {
    e.preventDefault();

    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;

    try {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Requesting...';

        const formData = {
            full_name: form.querySelector('[name="full_name"]')?.value,
            phone: form.querySelector('[name="phone"]')?.value,
            email: form.querySelector('[name="email"]')?.value,
            vehicle_type: form.querySelector('[name="vehicle_type"]')?.value,
            rental_type: form.querySelector('[name="rental_type"]')?.value,
            pickup_location: form.querySelector('[name="pickup_location"]')?.value,
            drop_location: form.querySelector('[name="drop_location"]')?.value,
            pickup_date: form.querySelector('[name="pickup_date"]')?.value,
            pickup_time: form.querySelector('[name="pickup_time"]')?.value,
            passenger_count: form.querySelector('[name="passenger_count"]')?.value,
            estimated_km: form.querySelector('[name="estimated_km"]')?.value,
            additional_notes: form.querySelector('[name="additional_notes"]')?.value
        };

        const response = await api.createVehicleBooking(formData);

        showSuccessMessage('Vehicle Booking Submitted!', `Reference: ${response.data.booking.booking_reference}`);
        form.reset();

    } catch (error) {
        showErrorMessage(error.message || 'Failed to submit vehicle booking');
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
    }
}

// Quote Handler
async function handleQuoteSubmit(e) {
    e.preventDefault();

    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;

    try {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Getting Quote...';

        const formData = {
            name: form.querySelector('[name="name"]')?.value,
            phone: form.querySelector('[name="phone"]')?.value,
            email: form.querySelector('[name="email"]')?.value,
            destination: form.querySelector('[name="destination"]')?.value,
            group_size: form.querySelector('[name="group_size"]')?.value,
            travel_date: form.querySelector('[name="travel_date"]')?.value,
            description: form.querySelector('[name="description"]')?.value,
            estimated_budget: form.querySelector('[name="estimated_budget"]')?.value
        };

        const response = await api.submitQuote(formData);

        showSuccessMessage('Quote Submitted!', 'Our team will contact you within 2 hours');
        form.reset();

    } catch (error) {
        showErrorMessage(error.message || 'Failed to submit quote');
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
    }
}

// Contact Handler
async function handleContactSubmit(e) {
    e.preventDefault();

    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');
    const originalText = submitBtn.textContent;

    try {
        submitBtn.disabled = true;
        submitBtn.textContent = 'Sending...';

        const formData = {
            name: form.querySelector('[name="name"]')?.value,
            phone: form.querySelector('[name="phone"]')?.value,
            email: form.querySelector('[name="email"]')?.value,
            subject: form.querySelector('[name="subject"]')?.value,
            message: form.querySelector('[name="message"]')?.value
        };

        const response = await api.submitContact(formData);

        showSuccessMessage('Message Sent!', 'Thank you for contacting us');
        form.reset();

    } catch (error) {
        showErrorMessage(error.message || 'Failed to send message');
    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = originalText;
    }
}

// Login Handler
async function handleLoginSubmit(e) {
    e.preventDefault();

    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');

    try {
        submitBtn.disabled = true;

        const email = form.querySelector('[name="email"]')?.value;
        const password = form.querySelector('[name="password"]')?.value;

        const response = await api.login({ email, password });

        closeModal('login-modal');
        updateAuthUI();
        showSuccessMessage('Welcome back!', `Logged in as ${response.data.user.full_name}`);

    } catch (error) {
        showErrorMessage(error.message || 'Login failed');
    } finally {
        submitBtn.disabled = false;
    }
}

// Register Handler
async function handleRegisterSubmit(e) {
    e.preventDefault();

    const form = e.target;
    const submitBtn = form.querySelector('button[type="submit"]');

    try {
        submitBtn.disabled = true;

        const formData = {
            full_name: form.querySelector('[name="full_name"]')?.value,
            email: form.querySelector('[name="email"]')?.value,
            phone: form.querySelector('[name="phone"]')?.value,
            password: form.querySelector('[name="password"]')?.value
        };

        const response = await api.register(formData);

        closeModal('register-modal');
        updateAuthUI();
        showSuccessMessage('Account Created!', `Welcome, ${response.data.user.full_name}`);

    } catch (error) {
        showErrorMessage(error.message || 'Registration failed');
    } finally {
        submitBtn.disabled = false;
    }
}

// Logout Handler
async function handleLogout() {
    try {
        await api.logout();
        updateAuthUI();
        showSuccessMessage('Logged Out', 'See you again!');
    } catch (error) {
        console.error('Logout error:', error);
    }
}

// Update UI based on auth state
function updateAuthUI() {
    const isLoggedIn = api.isLoggedIn();
    const userData = api.getUserData();

    // Update navigation
    const signInLink = document.querySelector('a[href="#"].sign-in');
    const signOutLink = document.querySelector('a[href="#"].sign-out');
    const userDropdown = document.querySelector('.user-dropdown');

    if (isLoggedIn && userData) {
        if (signInLink) signInLink.style.display = 'none';
        if (signOutLink) signOutLink.style.display = 'block';
        if (userDropdown) {
            userDropdown.style.display = 'block';
            const avatar = userDropdown.querySelector('.avatar');
            const userName = userDropdown.querySelector('.user-name');
            if (avatar) avatar.textContent = userData.full_name.charAt(0);
            if (userName) userName.textContent = userData.full_name;
        }
    } else {
        if (signInLink) signInLink.style.display = 'block';
        if (signOutLink) signOutLink.style.display = 'none';
        if (userDropdown) userDropdown.style.display = 'none';
    }
}

// Helper: Show success message
function showSuccessMessage(title, message) {
    // Use existing modal or create notification
    const successModal = document.getElementById('success-modal');
    if (successModal) {
        successModal.querySelector('h3').textContent = title;
        successModal.querySelector('p').textContent = message;
        successModal.classList.add('show');
    } else {
        alert(`${title}\n${message}`);
    }
}

// Helper: Show error message
function showErrorMessage(message) {
    alert(`Error: ${message}`);
}

// Helper: Close modal
function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.classList.remove('show');
    }
}

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', initAPIHandlers);

// Export for use in other scripts
window.TamilJiAPI = TamilJiAPI;
window.api = api;
