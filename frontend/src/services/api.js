/**
 * API Service - Updated to match actual backend endpoints
 * Your backend uses POST requests, not GET!
 */

import axios from 'axios';
import apiConfig from './apiConfig';

const API_BASE_URL = apiConfig.getApiBaseUrl();

console.log('🚀 API Service initialized with base URL:', API_BASE_URL);

const apiService = {
  /**
   * Upload a single file
   */
  uploadFile: async (file, inputType) => {
    const formData = new FormData();
    formData.append('file', file);
    formData.append('input_type', inputType);
    
    const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  },

  /**
   * Upload multiple files
   */
  uploadMultipleFiles: async (files) => {
    const formData = new FormData();
    files.forEach(file => {
      formData.append('files', file);
    });
    
    const response = await axios.post(`${API_BASE_URL}/upload-multiple`, formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data;
  },

  /**
   * Generate test cases
   */
  generateTestCases: async (data) => {
    const response = await axios.post(`${API_BASE_URL}/generate`, data);
    return response.data;
  },

  /**
   * Get job status
   */
  getJobStatus: async (jobId) => {
    const response = await axios.get(`${API_BASE_URL}/job/${jobId}`);
    return response.data;
  },

  /**
   * Export test cases as Excel or CSV
   * FIXED: Your backend uses POST /api/v1/export (not GET)
   */
  exportTestCases: async (sessionId, format, includeMetadata = true) => {
    try {
      console.log(`📊 Exporting ${format} for session ${sessionId}`);
      
      // Your backend expects POST with body
      const response = await axios.post(`${API_BASE_URL}/export`, {
        session_id: sessionId,
        format: format,
        include_metadata: includeMetadata
      });
      
      console.log('Export response:', response.data);
      
      // Fix download URL before returning
      if (response.data.download_url) {
        response.data.download_url = apiConfig.fixDownloadUrl(response.data.download_url);
        console.log('Fixed download URL:', response.data.download_url);
      }
      
      return response.data;
    } catch (error) {
      console.error('Export failed:', error.response?.data || error.message);
      throw error;
    }
  },

  /**
   * Export BDD/Gherkin features
   * FIXED: Your backend uses POST /api/v1/export/bdd (not GET)
   */
  exportBDDFeatures: async (sessionId) => {
    try {
      console.log(`🥒 Exporting BDD features for session ${sessionId}`);
      
      // Your backend expects POST with body
      const response = await axios.post(`${API_BASE_URL}/export/bdd`, {
        session_id: sessionId
      });
      
      console.log('BDD export response:', response.data);
      
      // Fix download URL before returning
      if (response.data.download_url) {
        response.data.download_url = apiConfig.fixDownloadUrl(response.data.download_url);
        console.log('Fixed download URL:', response.data.download_url);
      }
      
      return response.data;
    } catch (error) {
      console.error('BDD export failed:', error.response?.data || error.message);
      throw error;
    }
  },

  /**
   * Export Java step definitions
   * FIXED: Your backend uses POST /api/v1/export/step-definitions (not GET)
   */
  exportStepDefinitions: async (sessionId) => {
    try {
      console.log(`☕ Exporting step definitions for session ${sessionId}`);
      
      // Your backend expects POST with body
      const response = await axios.post(`${API_BASE_URL}/export/step-definitions`, {
        session_id: sessionId
      });
      
      console.log('Step definitions export response:', response.data);
      
      // Fix download URL before returning
      if (response.data.download_url) {
        response.data.download_url = apiConfig.fixDownloadUrl(response.data.download_url);
        console.log('Fixed download URL:', response.data.download_url);
      }
      
      return response.data;
    } catch (error) {
      console.error('Step definitions export failed:', error.response?.data || error.message);
      throw error;
    }
  },

  /**
   * Download file using fixed URL
   */
  downloadFile: (url) => {
    apiConfig.downloadFile(url);
  }
};

export default apiService;