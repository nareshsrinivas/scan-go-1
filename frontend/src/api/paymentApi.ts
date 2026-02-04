/**
 * Payment API Functions
 * Handles payment creation and status checking
 */
import apiClient from './apiClient';

export interface PaymentCreateRequest {
  item_uuid: string;
  customer_phone?: string;
  customer_email?: string;
  customer_name?: string;
}

export interface PaymentResponse {
  payment_uuid: string;
  item_uuid: string;
  amount: number;
  status: string;
  upi_link: string;
  created_at: string;
}

export interface PaymentStatusResponse {
  payment_uuid: string;
  status: string;
  amount: number;
  upi_txn_id?: string;
  callback_received_at?: string;
}

/**
 * API 2: Create Payment
 * Create payment intent and get UPI link
 */
export const createPayment = async (
  request: PaymentCreateRequest
): Promise<PaymentResponse> => {
  const response = await apiClient.post<PaymentResponse>(
    '/api/payments/create',
    request
  );
  return response.data;
};

/**
 * Get payment status
 */
export const getPaymentStatus = async (
  paymentUuid: string
): Promise<PaymentStatusResponse> => {
  const response = await apiClient.get<PaymentStatusResponse>(
    `/api/payments/${paymentUuid}/status`
  );
  return response.data;
};

/**
 * Simulate payment callback (for testing)
 * In production, this comes from UPI gateway
 */
export const simulatePaymentCallback = async (
  paymentUuid: string,
  status: 'SUCCESS' | 'FAILED',
  upiTxnId: string
) => {
  const response = await apiClient.post('/api/payments/callback', {
    payment_uuid: paymentUuid,
    status: status,
    upi_txn_id: upiTxnId,
  });
  return response.data;
};