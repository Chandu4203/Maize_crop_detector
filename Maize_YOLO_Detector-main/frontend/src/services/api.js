/**
 * API Service for Maize Vision
 * Handles all backend communication
 */

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

/**
 * API service object with all endpoints
 */
export const api = {
  /**
   * Upload image for disease detection
   * @param {File} file - Image file to upload
   * @returns {Promise} - Detection results
   */
  async uploadImage(file) {
    try {
      const formData = new FormData();
      formData.append('file', file);
      
      const response = await fetch(`${API_BASE_URL}/api/detect/upload`, {
        method: 'POST',
        body: formData,
      });
      
      if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || 'Upload failed');
      }
      
      return await response.json();
    } catch (error) {
      console.error('Upload error:', error);
      throw error;
    }
  },

  /**
   * Get detection history
   * @param {number} skip - Number of records to skip
   * @param {number} limit - Maximum number of records to return
   * @returns {Promise} - List of detections
   */
  async getHistory(skip = 0, limit = 100) {
    try {
      const response = await fetch(
        `${API_BASE_URL}/api/history?skip=${skip}&limit=${limit}`
      );
      
      if (!response.ok) {
        throw new Error('Failed to fetch history');
      }
      
      return await response.json();
    } catch (error) {
      console.error('History fetch error:', error);
      throw error;
    }
  },

  /**
   * Get specific detection by ID
   * @param {number} id - Detection ID
   * @returns {Promise} - Detection details
   */
  async getDetection(id) {
    try {
      const response = await fetch(`${API_BASE_URL}/api/history/${id}`);
      
      if (!response.ok) {
        throw new Error('Failed to fetch detection');
      }
      
      return await response.json();
    } catch (error) {
      console.error('Detection fetch error:', error);
      throw error;
    }
  },

  /**
   * Get annotated result image URL
   * @param {number} id - Detection ID
   * @returns {string} - Image URL
   */
  getResultImageUrl(id) {
    return `${API_BASE_URL}/api/detect/${id}/result-image`;
  },

  /**
   * Get original uploaded image URL
   * @param {number} id - Detection ID
   * @returns {string} - Image URL
   */
  getOriginalImageUrl(id) {
    return `${API_BASE_URL}/api/detect/${id}/original-image`;
  },

  /**
   * Health check endpoint
   * @returns {Promise} - Health status
   */
  async checkHealth() {
    try {
      const response = await fetch(`${API_BASE_URL}/health`);
      return await response.json();
    } catch (error) {
      console.error('Health check error:', error);
      throw error;
    }
  },

  /**
   * Get statistics
   * @returns {Promise} - Statistics data
   */
  async getStatistics() {
    try {
      const response = await fetch(`${API_BASE_URL}/api/history/stats`);
      
      if (!response.ok) {
        throw new Error('Failed to fetch statistics');
      }
      
      return await response.json();
    } catch (error) {
      console.error('Statistics fetch error:', error);
      throw error;
    }
  }
};

export default api;
