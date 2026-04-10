import apiClient from "./api";

interface LoginRequest {
  email: string;
  password: string;
}

interface RegisterRequest {
  email: string;
  username: string;
  password: string;
  firstName: string;
  lastName: string;
}

interface LoginResponse {
  accessToken: string;
  refreshToken: string;
  user: {
    id: string;
    email: string;
    username: string;
    role: string;
  };
}

export async function login(credentials: LoginRequest): Promise<LoginResponse> {
  const response = await apiClient.post<LoginResponse>("/api/v1/auth/login", credentials);
  return response.data;
}

export async function register(data: RegisterRequest): Promise<void> {
  const response = await apiClient.post<void>("/api/v1/auth/register", data);
  return response.data;
}

export async function logout(): Promise<void> {
  const response = await apiClient.post<void>("/api/v1/auth/logout", {});
  return response.data;
}

export async function refreshToken(): Promise<LoginResponse> {
  const refreshToken = localStorage.getItem("refreshToken");
  if (!refreshToken) {
    throw new Error("No refresh token available");
  }

  const response = await apiClient.post<LoginResponse>(
    "/api/v1/auth/refresh",
    { refreshToken }
  );
  return response.data;
}

export async function getCurrentUser(): Promise<any> {
  const response = await apiClient.get<any>("/api/v1/auth/me");
  return response.data;
}
