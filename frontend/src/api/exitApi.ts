/**
 * Exit API Functions
 * Handles exit verification at gate
 */
import apiClient from './apiClient';

export interface ExitVerifyRequest {
  exit_token: string;
  gate_id?: string;
}

export interface ExitVerifyResponse {
  success: boolean;
  message: string;
  allow_exit: boolean;
  item_details?: {
    name: string;
    price: number;
  };
  payment_details?: {
    amount: number;
    upi_txn_id?: string;
  };
  verification_timestamp: string;
  ai_verified: boolean;
  ai_confidence?: string;
}

export interface ExitTokenStatus {
  exit_token_uuid: string;
  used: boolean;
  expired: boolean;
  valid: boolean;
  expires_at: string;
  used_at?: string;
}

/**
 * API 5: Verify Exit
 * Verify exit token at gate
 */
export const verifyExit = async (
  request: ExitVerifyRequest
): Promise<ExitVerifyResponse> => {
  const response = await apiClient.post<ExitVerifyResponse>(
    '/api/exit/verify',
    request
  );
  return response.data;
};

/**
 * Get exit token status
 */
export const getExitTokenStatus = async (
  exitTokenUuid: string
): Promise<ExitTokenStatus> => {
  const response = await apiClient.get<ExitTokenStatus>(
    `/api/exit/token/${exitTokenUuid}`
  );
  return response.data;
};