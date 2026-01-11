const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:3000';

class APIClient {
  private baseUrl: string;

  constructor(baseUrl: string) {
    this.baseUrl = baseUrl;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;
    
    const config: RequestInit = {
      ...options,
      credentials: 'include', // Include cookies for session
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    };

    try {
      const response = await fetch(url, config);

      if (!response.ok) {
        throw new Error(`API Error: ${response.status} ${response.statusText}`);
      }

      return await response.json();
    } catch (error) {
      console.error(`API request failed: ${endpoint}`, error);
      throw error;
    }
  }

  // Authentication endpoints
  async checkSession() {
    return this.request('/api/session/check');
  }

  async getMe() {
    return this.request('/api/me', {
      headers: {
        'Cache-Control': 'no-cache, no-store, must-revalidate',
        'Pragma': 'no-cache',
      }
    });
  }

  async logout() {
    window.location.href = `${this.baseUrl}/auth/logout`;
  }

  // Chat endpoints
  async sendMessage(message: string) {
    return this.request('/api/query', {
      method: 'POST',
      body: JSON.stringify({ text: message }),
    });
  }

  // Admin endpoints
  async getAdminStats() {
    return this.request('/api/admin/stats');
  }

  async uploadFile(file: File) {
    const formData = new FormData();
    formData.append('file', file);

    return fetch(`${this.baseUrl}/api/admin/upload`, {
      method: 'POST',
      credentials: 'include',
      body: formData,
    }).then((res) => {
      if (!res.ok) throw new Error('Upload failed');
      return res.json();
    });
  }

  async getUploadStatus(jobId: string) {
    return this.request(`/api/admin/upload/status/${jobId}`);
  }

  async getFiles() {
    return this.request('/api/admin/files');
  }

  async deleteFile(fileId: string) {
    return this.request(`/api/admin/files/${fileId}`, {
      method: 'DELETE',
    });
  }
}

export const apiClient = new APIClient(API_URL);
