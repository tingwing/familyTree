import axios, { AxiosInstance, AxiosError } from "axios";
import { useConfig } from "../contexts/ConfigContext";

class ApiClient {
  private client: AxiosInstance;

  constructor() {
    const config = useConfig();

    this.client = axios.create({
      baseURL: config.apiUrl,
      timeout: 10000,
      headers: {
        "Content-Type": "application/json",
      },
    });

    // Request interceptor
    this.client.interceptors.request.use(
      (config) => {
        // Add auth token if available
        const token = localStorage.getItem("accessToken");
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        // Handle 401 unauthorized
        if (error.response?.status === 401) {
          // Clear token and redirect to login
          localStorage.removeItem("accessToken");
          localStorage.removeItem("refreshToken");
          window.location.href = "/login";
        }

        // Handle other errors
        const errorMessage =
          error.response?.data?.detail ||
          error.response?.data?.message ||
          error.message ||
          "An error occurred";

        return Promise.reject(new Error(errorMessage));
      }
    );
  }

  get<T>(url: string, config?: object) {
    return this.client.get<T>(url, config);
  }

  post<T>(url: string, data?: any, config?: object) {
    return this.client.post<T>(url, data, config);
  }

  put<T>(url: string, data?: any, config?: object) {
    return this.client.put<T>(url, data, config);
  }

  delete<T>(url: string, config?: object) {
    return this.client.delete<T>(url, config);
  }

  patch<T>(url: string, data?: any, config?: object) {
    return this.client.patch<T>(url, data, config);
  }
}

// Export singleton instance
export const apiClient = new ApiClient();

// Export axios instance for direct use if needed
export default apiClient.client;
