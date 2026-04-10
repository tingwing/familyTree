import { AxiosError } from "axios";

export interface ApiError {
  message: string;
  statusCode?: number;
  details?: any;
}

export function handleApiError(error: unknown): ApiError {
  // Handle Axios errors
  if (error instanceof AxiosError) {
    const apiError: ApiError = {
      message: error.response?.data?.detail || error.response?.data?.message || error.message || "An error occurred",
      statusCode: error.response?.status,
      details: error.response?.data,
    };

    return apiError;
  }

  // Handle generic errors
  if (error instanceof Error) {
    return {
      message: error.message || "An error occurred",
    };
  }

  // Handle unknown errors
  return {
    message: "An unknown error occurred",
  };
}

export function isNetworkError(error: ApiError): boolean {
  return !error.statusCode || error.statusCode === 0;
}

export function isAuthError(error: ApiError): boolean {
  return error.statusCode === 401;
}

export function isPermissionError(error: ApiError): boolean {
  return error.statusCode === 403;
}

export function isNotFoundError(error: ApiError): boolean {
  return error.statusCode === 404;
}

export function isValidationError(error: ApiError): boolean {
  return error.statusCode === 422;
}

export function isServerError(error: ApiError): boolean {
  return error.statusCode !== undefined && error.statusCode >= 500;
}

export function getErrorMessage(error: ApiError): string {
  if (isNetworkError(error)) {
    return "Network error. Please check your connection.";
  }

  if (isAuthError(error)) {
    return "Authentication required. Please login.";
  }

  if (isPermissionError(error)) {
    return "You don't have permission to perform this action.";
  }

  if (isValidationError(error)) {
    return error.details?.detail || "Invalid input data.";
  }

  if (isServerError(error)) {
    return "Server error. Please try again later.";
  }

  return error.message;
}
