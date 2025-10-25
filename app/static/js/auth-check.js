// auth-check.js
class AuthCheck {
    constructor() {
        this.baseURL = 'http://127.0.0.1:5000';
        this.init();
    }

    init() {
        // Check authentication state on page load
        this.checkAuthOnLoad();
    }

    async checkAuthOnLoad() {
        // Get current path info
        const currentPath = window.location.pathname;
        const isAuthPage = currentPath.includes('/login') || currentPath.includes('/signup');

        // Check for the just logged in flag first
        const justLoggedIn = sessionStorage.getItem('justLoggedIn');
        if (justLoggedIn === 'true') {
            // Clear the flag and allow the page to load
            sessionStorage.removeItem('justLoggedIn');
            // If we're on an auth page after login, redirect to home
            if (isAuthPage) {
                window.location.href = '/';
            }
            return;
        }

        const token = localStorage.getItem('codequest_token');
        const user = localStorage.getItem('codequest_user');
        
        // If no token or user, handle auth pages specially
        if (!token || !user) {
            // Auth temporarily disabled: don't redirect to login
            return;
        }

        try {
            console.log('Verifying token...');
            const response = await fetch(`${this.baseURL}/auth/verify`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                }
            });

            let data = { valid: false };
            try {
                data = await response.json();
            } catch (e) {
                console.warn('Verify response not JSON, treating as invalid');
            }
            console.log('Auth check response:', data);

            if (!response.ok || !data.valid) {
                // Token is invalid, clear storage and redirect to login
                console.log('Token validation failed, clearing auth data');
                localStorage.clear();
                
                // Auth temporarily disabled: don't redirect to login
            } else if (isAuthPage) {
                // User is authenticated but on login/signup page, redirect to dashboard
                window.location.href = '/';
            }
        } catch (error) {
            console.error('Auth check failed:', error);
            // Network errors should not instantly log users out to avoid loops
            // Show a gentle message and retry once shortly
            setTimeout(() => this.checkAuthOnLoad(), 800);
        }
    }
}

// Initialize auth check when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new AuthCheck();
});