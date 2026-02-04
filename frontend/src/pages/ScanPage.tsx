/**
 * Scan Page - Product QR Scanning
 * 
 * This is the main customer-facing page where they:
 * 1. Scan product QR codes
 * 2. View product details
 * 3. Add items to cart
 * 4. Proceed to payment
 */
import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import QRScanner from '../components/QRScanner';
import ProductCard from '../components/ProductCard';
import { scanItem, ItemResponse } from '../api/itemApi';

const ScanPage: React.FC = () => {
  const [scannedItem, setScannedItem] = useState<ItemResponse | null>(null);
  const [cart, setCart] = useState<ItemResponse[]>([]);
  const [error, setError] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const handleScan = async (itemUuid: string) => {
    try {
      setLoading(true);
      setError('');

      const item = await scanItem(itemUuid);
      setScannedItem(item);

      // Auto-add to cart
      setCart(prev => [...prev, item]);

    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to scan item');
    } finally {
      setLoading(false);
    }
  };

  const handleProceedToPayment = () => {
    if (cart.length === 0) {
      setError('Please scan at least one item');
      return;
    }

    // Navigate to payment page with cart data
    navigate('/payment', { state: { items: cart } });
  };

  const totalAmount = cart.reduce((sum, item) => sum + item.price, 0);

  return (
    <div className="min-h-screen bg-gray-50 p-2 sm:p-4 md:p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header - Responsive */}
        <header className="bg-white rounded-xl shadow-sm p-4 sm:p-6 mb-4 sm:mb-6">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2">
            <div>
              <h1 className="text-xl sm:text-2xl font-bold text-gray-900">Scan & Pay</h1>
              <p className="text-xs sm:text-sm text-gray-500 mt-1">Scan product QR codes to add to cart</p>
            </div>
            <div className="text-left sm:text-right">
              <p className="text-xs text-gray-500 uppercase">Store Location</p>
              <p className="text-sm font-medium">Main Street Plaza</p>
            </div>
          </div>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4 sm:gap-6">
          {/* Left Column - Scanner */}
          <div className="lg:col-span-2 order-1">
            <div className="bg-white rounded-xl shadow-sm p-4 sm:p-6">
              <h2 className="text-lg sm:text-xl font-bold mb-3 sm:mb-4">Scan Product</h2>
              <p className="text-xs sm:text-sm text-gray-500 mb-3 sm:mb-4">
                Align the barcode or QR code within the frame
              </p>

              <QRScanner onScan={handleScan} />

              {error && (
                <div className="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg">
                  <p className="text-sm text-red-700">{error}</p>
                </div>
              )}

              {loading && (
                <div className="mt-4 text-center">
                  <p className="text-sm text-gray-500">Scanning...</p>
                </div>
              )}

              {scannedItem && (
                <div className="mt-6">
                  <ProductCard item={scannedItem} />
                </div>
              )}
            </div>
          </div>

          {/* Right Column - Cart (Shows below scanner on mobile) */}
          <div className="lg:col-span-1 order-2">
            <div className="bg-white rounded-xl shadow-sm p-4 sm:p-6 lg:sticky lg:top-4">
              <h2 className="text-lg sm:text-xl font-bold mb-3 sm:mb-4">Shopping Cart</h2>

              {cart.length === 0 ? (
                <div className="text-center py-8">
                  <p className="text-gray-500">No items scanned yet</p>
                </div>
              ) : (
                <>
                  <div className="space-y-3 mb-6 max-h-96 overflow-y-auto">
                    {cart.map((item, index) => (
                      <div key={index} className="flex justify-between items-center p-3 bg-gray-50 rounded-lg">
                        <div>
                          <p className="font-medium text-sm">{item.name}</p>
                          <p className="text-xs text-gray-500">#{item.item_uuid.substring(0, 8)}</p>
                        </div>
                        <p className="font-bold text-green-600">₹{item.price}</p>
                      </div>
                    ))}
                  </div>

                  <div className="border-t pt-4">
                    <div className="flex justify-between mb-2">
                      <span className="text-sm text-gray-600">Subtotal</span>
                      <span className="text-sm">₹{totalAmount.toFixed(2)}</span>
                    </div>
                    <div className="flex justify-between mb-2">
                      <span className="text-sm text-gray-600">Taxes (GST)</span>
                      <span className="text-sm">₹{(totalAmount * 0.05).toFixed(2)}</span>
                    </div>
                    <div className="border-t pt-2 mb-6">
                      <div className="flex justify-between">
                        <span className="text-xl font-bold">Total</span>
                        <span className="text-2xl font-bold text-green-600">
                          ₹{(totalAmount * 1.05).toFixed(2)}
                        </span>
                      </div>
                    </div>

                    <button
                      onClick={handleProceedToPayment}
                      className="w-full bg-green-500 hover:bg-green-600 text-white font-bold py-4 rounded-xl transition-colors"
                    >
                      Pay Now (UPI)
                    </button>
                  </div>
                </>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ScanPage;