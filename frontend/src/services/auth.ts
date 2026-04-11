import apiClient from "./api";

interface LoginResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user?: {
    id: string;
    email: string;
    username: string;
    role: string;
  };
}

interface RegisterData {
  email: string;
  username: string;
  password: string;
  first_name: string;
  last_name: string;
}

export async function login(email: string, password: string): Promise<LoginResponse> {
  const response = await apiClient.post<LoginResponse>("/api/v1/auth/login", {
    email,
    password,
  });
  return response.data;
}

export async function register(data: RegisterData): Promise<void> {
  const response = await apiClient.post<void>("/api/v1/auth/register", data);
  return response.data;
}

export async function logout(): Promise<void> {
  const response = await apiClient.post<void>("/api/v1/auth/logout", {});
  return response.data;
}

export async function refreshToken(): Promise<LoginResponse> {
  const token = localStorage.getItem("refresh_token");
  if (!token) {
    throw new Error("No refresh token available");
  }

  const response = await apiClient.post<LoginResponse>("/api/v1/auth/refresh", {
    refresh_token: token,
  });
  return response.data;
}

export async function getCurrentUser(): Promise<any> {
  const response = await apiClient.get<any>("/api/v1/auth/me");
  return response.data;
}
