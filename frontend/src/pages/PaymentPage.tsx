/**
 * PaymentPage - UPI Payment Processing
 * 
 * This page handles the complete payment flow:
 * 1. Receives cart items from ScanPage
 * 2. Creates payment intent via backend API
 * 3. Shows UPI payment link
 * 4. Polls for payment status or simulates callback
 * 5. On success, navigates to exit page with token
 * 
 * Flow matches the system design:
 * Frontend → Backend (Create Payment API) → UPI App → Callback → n8n → Exit Token
 */
import React, { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import PaymentButton from '../components/PaymentButton';
import { createPayment, simulatePaymentCallback, getPaymentStatus, PaymentResponse } from '../api/paymentApi';
import { ItemResponse } from '../api/itemApi';

interface LocationState {
    items: ItemResponse[];
}

const PaymentPage: React.FC = () => {
    const location = useLocation();
    const navigate = useNavigate();
    const state = location.state as LocationState | null;

    const [payment, setPayment] = useState<PaymentResponse | null>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string>('');
    const [paymentStatus, setPaymentStatus] = useState<'pending' | 'processing' | 'success' | 'failed'>('pending');
    const [pollingInterval, setPollingInterval] = useState<ReturnType<typeof setInterval> | null>(null);

    // Get cart items from navigation state
    const items = state?.items || [];
    const totalAmount = items.reduce((sum, item) => sum + item.price, 0);
    const totalWithTax = totalAmount * 1.05; // 5% GST

    useEffect(() => {
        // If no items, redirect back to scan page
        if (items.length === 0) {
            navigate('/');
            return;
        }

        // Create payment for the first item (simplified - would handle multiple items in production)
        const initPayment = async () => {
            try {
                setLoading(true);
                const paymentResponse = await createPayment({
                    item_uuid: items[0].item_uuid,
                    customer_phone: '', // Could collect from user
                });
                setPayment(paymentResponse);
            } catch (err: any) {
                setError(err.response?.data?.detail || 'Failed to create payment');
            } finally {
                setLoading(false);
            }
        };

        initPayment();

        // Cleanup polling on unmount
        return () => {
            if (pollingInterval) {
                clearInterval(pollingInterval);
            }
        };
    }, [items, navigate]);

    // Start polling for payment status
    const startPolling = () => {
        if (!payment) return;

        const interval = setInterval(async () => {
            try {
                const status = await getPaymentStatus(payment.payment_uuid);
                if (status.status === 'SUCCESS') {
                    clearInterval(interval);
                    setPaymentStatus('success');
                    // Wait a moment then navigate to exit page
                    setTimeout(() => {
                        navigate('/exit', {
                            state: {
                                paymentUuid: payment.payment_uuid,
                                itemName: items[0]?.name,
                                amount: totalWithTax
                            }
                        });
                    }, 2000);
                } else if (status.status === 'FAILED') {
                    clearInterval(interval);
                    setPaymentStatus('failed');
                }
            } catch (err) {
                console.error('Error polling payment status:', err);
            }
        }, 2000);

        setPollingInterval(interval);
    };

    // Handle payment button click
    const handlePaymentInitiated = () => {
        setPaymentStatus('processing');
        startPolling();
    };

    // Simulate successful payment (for testing)
    const handleSimulateSuccess = async () => {
        if (!payment) return;

        try {
            setPaymentStatus('processing');
            await simulatePaymentCallback(payment.payment_uuid, 'SUCCESS', `UPI${Date.now()}`);
            setPaymentStatus('success');

            // Navigate to exit page after brief delay
            setTimeout(() => {
                navigate('/exit', {
                    state: {
                        paymentUuid: payment.payment_uuid,
                        itemName: items[0]?.name,
                        amount: totalWithTax
                    }
                });
            }, 2000);
        } catch (err: any) {
            setError(err.response?.data?.detail || 'Payment simulation failed');
            setPaymentStatus('failed');
        }
    };

    if (loading) {
        return (
            <div className="min-h-screen bg-gray-50 flex items-center justify-center">
                <div className="text-center">
                    <div className="loading-spinner mx-auto mb-4"></div>
                    <p className="text-gray-600">Creating payment...</p>
                </div>
            </div>
        );
    }

    if (error) {
        return (
            <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
                <div className="bg-white rounded-xl shadow-lg p-8 max-w-md w-full text-center">
                    <div className="w-16 h-16 bg-red-100 rounded-full flex items-center justify-center mx-auto mb-4">
                        <svg className="w-8 h-8 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
                        </svg>
                    </div>
                    <h2 className="text-xl font-bold text-gray-900 mb-2">Payment Error</h2>
                    <p className="text-gray-600 mb-6">{error}</p>
                    <button
                        onClick={() => navigate('/')}
                        className="bg-gray-800 text-white px-6 py-3 rounded-lg font-medium hover:bg-gray-700 transition-colors"
                    >
                        Back to Scan
                    </button>
                </div>
            </div>
        );
    }

    if (paymentStatus === 'success') {
        return (
            <div className="min-h-screen bg-gray-50 flex items-center justify-center p-4">
                <div className="bg-white rounded-xl shadow-lg p-8 max-w-md w-full text-center">
                    <div className="w-20 h-20 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4 success-check">
                        <svg className="w-10 h-10 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                        </svg>
                    </div>
                    <h2 className="text-2xl font-bold text-gray-900 mb-2">Payment Successful!</h2>
                    <p className="text-gray-600 mb-4">Generating your exit QR code...</p>
                    <div className="loading-spinner mx-auto"></div>
                </div>
            </div>
        );
    }

    return (
        <div className="min-h-screen bg-gray-50 p-4">
            <div className="max-w-lg mx-auto">
                {/* Header */}
                <header className="mb-6">
                    <button
                        onClick={() => navigate('/')}
                        className="flex items-center text-gray-600 hover:text-gray-900 mb-4"
                    >
                        <svg className="w-5 h-5 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
                        </svg>
                        Back to Cart
                    </button>
                    <h1 className="text-2xl font-bold text-gray-900">Complete Payment</h1>
                </header>

                {/* Order Summary Card */}
                <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
                    <h2 className="text-lg font-bold mb-4">Order Summary</h2>

                    <div className="space-y-3 mb-4">
                        {items.map((item, index) => (
                            <div key={index} className="flex justify-between items-center py-2 border-b border-gray-100">
                                <div>
                                    <p className="font-medium text-gray-900">{item.name}</p>
                                    <p className="text-xs text-gray-500">#{item.item_uuid.substring(0, 8)}</p>
                                </div>
                                <p className="font-bold text-gray-900">₹{item.price.toFixed(2)}</p>
                            </div>
                        ))}
                    </div>

                    <div className="space-y-2 pt-2">
                        <div className="flex justify-between text-sm">
                            <span className="text-gray-600">Subtotal</span>
                            <span>₹{totalAmount.toFixed(2)}</span>
                        </div>
                        <div className="flex justify-between text-sm">
                            <span className="text-gray-600">GST (5%)</span>
                            <span>₹{(totalAmount * 0.05).toFixed(2)}</span>
                        </div>
                        <div className="flex justify-between pt-2 border-t border-gray-200">
                            <span className="text-xl font-bold">Total</span>
                            <span className="text-2xl font-bold text-green-600">₹{totalWithTax.toFixed(2)}</span>
                        </div>
                    </div>
                </div>

                {/* Payment Section */}
                <div className="bg-white rounded-xl shadow-sm p-6">
                    <h2 className="text-lg font-bold mb-4">Pay via UPI</h2>

                    {payment && (
                        <>
                            <PaymentButton
                                upiLink={payment.upi_link}
                                amount={totalWithTax}
                                loading={paymentStatus === 'processing'}
                                onPaymentInitiated={handlePaymentInitiated}
                            />

                            {/* Simulate Payment Button (for testing) */}
                            <div className="mt-4 pt-4 border-t border-gray-100">
                                <p className="text-xs text-gray-500 text-center mb-3">
                                    For testing: Simulate payment completion
                                </p>
                                <button
                                    onClick={handleSimulateSuccess}
                                    disabled={paymentStatus === 'processing'}
                                    className="w-full py-3 px-4 bg-gray-100 hover:bg-gray-200 text-gray-700 rounded-lg font-medium transition-colors disabled:opacity-50"
                                >
                                    Simulate Successful Payment
                                </button>
                            </div>
                        </>
                    )}

                    {paymentStatus === 'processing' && (
                        <div className="mt-4 text-center">
                            <div className="loading-spinner mx-auto mb-2"></div>
                            <p className="text-sm text-gray-600">Waiting for payment confirmation...</p>
                        </div>
                    )}

                    {paymentStatus === 'failed' && (
                        <div className="mt-4 p-4 bg-red-50 rounded-lg">
                            <p className="text-sm text-red-700 text-center">
                                Payment failed. Please try again.
                            </p>
                        </div>
                    )}
                </div>

                {/* Security Note */}
                <div className="mt-6 text-center">
                    <p className="text-xs text-gray-500">
                        🔒 Secure payment powered by UPI
                    </p>
                </div>
            </div>
        </div>
    );
};

export default PaymentPage;
