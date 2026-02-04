/**
 * Item API Functions
 * Handles item scanning and retrieval
 */
import apiClient from './apiClient';

export interface ItemScanRequest {
  item_uuid: string;
}

export interface ItemResponse {
  item_uuid: string;
  name: string;
  price: number;
  size?: string;
  status: string;
  description?: string;
  category?: string;
  image_url?: string;
  store_uuid: string;
  barcode?: string;
}

/**
 * API 1: Scan Item
 * Scan product QR code and get details
 */
export const scanItem = async (itemUuid: string): Promise<ItemResponse> => {
  const response = await apiClient.post<ItemResponse>('/api/items/scan', {
    item_uuid: itemUuid,
  });
  return response.data;
};

/**
 * Get item details by UUID
 */
export const getItem = async (itemUuid: string): Promise<ItemResponse> => {
  const response = await apiClient.get<ItemResponse>(`/api/items/${itemUuid}`);
  return response.data;
};