import { apiClient } from "./client";

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export const login = (email: string, password: string) =>
  apiClient.post<TokenResponse>("/auth/login", { email, password }).then((r) => r.data);

export const register = (email: string, password: string, full_name?: string) =>
  apiClient.post<TokenResponse>("/auth/register", { email, password, full_name }).then((r) => r.data);
