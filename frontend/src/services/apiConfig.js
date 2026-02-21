/**
 * API Configuration Utility
 * FIXED: Handles RELATIVE URLs from backend (e.g., /api/v1/download/...)
 */

class ApiConfig {
    constructor() {
      // Get base API URL from environment variable
      this.apiBaseUrl = process.env.REACT_APP_API_URL || 'http://localhost:8000/api/v1';
      
      // Extract base domain (without /api/v1)
      this.baseDomain = this.apiBaseUrl.replace('/api/v1', '');
      
      // Extract backend port from API URL (usually 8000)
      const urlMatch = this.apiBaseUrl.match(/:(\d+)/);
      this.backendPort = urlMatch ? urlMatch[1] : '8000';
      
      console.log('🌐 API Configuration:');
      console.log('   API Base URL:', this.apiBaseUrl);
      console.log('   Base Domain:', this.baseDomain);
      console.log('   Backend Port:', this.backendPort);
    }
  
    /**
     * Get the full API base URL
     */
    getApiBaseUrl() {
      return this.apiBaseUrl;
    }
  
    /**
     * Get the base domain (without /api/v1)
     */
    getBaseDomain() {
      return this.baseDomain;
    }
  
    /**
     * Fix download URLs - handles relative AND absolute URLs
     * 
     * Fixes:
     * 1. Relative URLs (e.g., /api/v1/download/...) → Absolute URLs
     * 2. localhost → configured domain
     * 3. Wrong port (3000) → Correct port (8000)
     * 
     * @param {string} url - The URL to fix
     * @returns {string} - Fixed URL
     */
    fixDownloadUrl(url) {
      if (!url) return url;
  
      let fixedUrl = url;
  
      // Fix 1: Convert RELATIVE URL to ABSOLUTE URL
      if (url.startsWith('/')) {
        // URL is relative like /api/v1/download/file.xlsx
        // Prepend base domain to make it absolute
        fixedUrl = this.baseDomain + url;
        console.log('🔧 Fixed relative URL:', { 
          original: url, 
          fixed: fixedUrl 
        });
        return fixedUrl;
      }
  
      // Fix 2: Replace localhost with configured domain
      const localhostPattern = /http:\/\/localhost:\d+/g;
      if (localhostPattern.test(fixedUrl)) {
        fixedUrl = fixedUrl.replace(localhostPattern, this.baseDomain);
        console.log('🔧 Fixed localhost:', { 
          original: url, 
          fixed: fixedUrl 
        });
        return fixedUrl;
      }
  
      // Fix 3: Replace wrong port with backend port
      const portPattern = /http:\/\/([^:]+):(\d+)/;
      const match = fixedUrl.match(portPattern);
      
      if (match) {
        const currentPort = match[2];
        
        // If port is not backend port (e.g., 3000 instead of 8000), fix it
        if (currentPort !== this.backendPort) {
          const host = match[1];
          fixedUrl = fixedUrl.replace(
            `http://${host}:${currentPort}`,
            `http://${host}:${this.backendPort}`
          );
          console.log('🔧 Fixed port:', { 
            original: url, 
            wrongPort: currentPort, 
            correctPort: this.backendPort,
            fixed: fixedUrl 
          });
          return fixedUrl;
        }
      }
  
      // URL is already correct
      return fixedUrl;
    }
  
    /**
     * Fix download URL from API response
     * Handles both string URLs and response objects
     * 
     * @param {string|Object} response - API response containing download URL
     * @returns {string} - Fixed download URL
     */
    getDownloadUrl(response) {
      // Handle different response formats
      let url;
      
      if (typeof response === 'string') {
        url = response;
      } else if (response && response.download_url) {
        url = response.download_url;
      } else if (response && response.url) {
        url = response.url;
      } else {
        console.error('Invalid response format:', response);
        return null;
      }
  
      return this.fixDownloadUrl(url);
    }
  
    /**
     * Open download in new tab with fixed URL
     * 
     * @param {string} url - Download URL
     */
    downloadFile(url) {
      const fixedUrl = this.fixDownloadUrl(url);
      
      if (!fixedUrl) {
        console.error('Cannot download: Invalid URL');
        alert('Download failed: Invalid URL');
        return;
      }
  
      console.log('📥 Opening download:', fixedUrl);
      window.open(fixedUrl, '_blank');
    }
  
    /**
     * Download file from API response
     * 
     * @param {Object} response - API response
     */
    downloadFromResponse(response) {
      const url = this.getDownloadUrl(response);
      
      if (url) {
        this.downloadFile(url);
      } else {
        console.error('Cannot extract download URL from response:', response);
        alert('Download failed: No URL in response');
      }
    }
  }
  
  // Create singleton instance
  const apiConfig = new ApiConfig();
  
  // Export singleton instance
  export default apiConfig;
  
  // Also export the class for testing
  export { ApiConfig };