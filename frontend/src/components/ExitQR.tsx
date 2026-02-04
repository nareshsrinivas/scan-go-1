/**
 * ExitQR Component
 * 
 * Displays the exit QR code with a countdown timer.
 * The QR code contains the secure time-bound token for exit verification.
 * 
 * Props:
 * - exitToken: The secure token to encode in QR
 * - expiresAt: Token expiration timestamp
 * - onExpired: Callback when token expires
 */
import React, { useState, useEffect } from 'react';
import { QRCodeSVG } from 'qrcode.react';

interface ExitQRProps {
    exitToken: string;
    expiresAt: string;
    onExpired?: () => void;
    itemName?: string;
    amount?: number;
}

const ExitQR: React.FC<ExitQRProps> = ({
    exitToken,
    expiresAt,
    onExpired,
    itemName,
    amount,
}) => {
    const [secondsRemaining, setSecondsRemaining] = useState<number>(0);
    const [isExpired, setIsExpired] = useState<boolean>(false);

    useEffect(() => {
        // Calculate initial seconds remaining
        const calculateRemaining = () => {
            const now = new Date().getTime();
            const expiry = new Date(expiresAt).getTime();
            const remaining = Math.floor((expiry - now) / 1000);
            return Math.max(0, remaining);
        };

        setSecondsRemaining(calculateRemaining());

        // Update countdown every second
        const interval = setInterval(() => {
            const remaining = calculateRemaining();
            setSecondsRemaining(remaining);

            if (remaining <= 0) {
                setIsExpired(true);
                clearInterval(interval);
                if (onExpired) {
                    onExpired();
                }
            }
        }, 1000);

        return () => clearInterval(interval);
    }, [expiresAt, onExpired]);

    // Format seconds as MM:SS
    const formatTime = (seconds: number): string => {
        const mins = Math.floor(seconds / 60);
        const secs = seconds % 60;
        return `${mins}:${secs.toString().padStart(2, '0')}`;
    };

    // Determine urgency color based on remaining time
    const getUrgencyColor = (): string => {
        if (secondsRemaining <= 10) return 'text-red-500';
        if (secondsRemaining <= 30) return 'text-yellow-500';
        return 'text-green-500';
    };

    if (isExpired) {
        return (
            <div className="bg-white rounded-2xl shadow-lg p-8 text-center">
                <div className="w-20 h-20 mx-auto mb-4 bg-red-100 rounded-full flex items-center justify-center">
                    <svg className="w-10 h-10 text-red-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
                    </svg>
                </div>
                <h3 className="text-xl font-bold text-gray-900 mb-2">QR Code Expired</h3>
                <p className="text-gray-500 mb-6">
                    Your exit QR has expired. Please contact staff for assistance.
                </p>
                <button
                    onClick={() => window.location.reload()}
                    className="bg-gray-800 text-white px-6 py-3 rounded-lg font-medium hover:bg-gray-700 transition-colors"
                >
                    Start New Transaction
                </button>
            </div>
        );
    }

    return (
        <div className="bg-white rounded-2xl shadow-lg p-8">
            {/* Success Header */}
            <div className="text-center mb-6">
                <div className="w-16 h-16 mx-auto mb-4 bg-green-100 rounded-full flex items-center justify-center success-check">
                    <svg className="w-8 h-8 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                    </svg>
                </div>
                <h2 className="text-2xl font-bold text-gray-900">Payment Successful!</h2>
                <p className="text-gray-500 mt-1">Show this QR code at the exit gate</p>
            </div>

            {/* Purchase Details */}
            {(itemName || amount) && (
                <div className="bg-gray-50 rounded-xl p-4 mb-6">
                    <div className="flex justify-between items-center">
                        <div>
                            <p className="text-sm text-gray-500">Item</p>
                            <p className="font-medium text-gray-900">{itemName || 'Item'}</p>
                        </div>
                        {amount && (
                            <div className="text-right">
                                <p className="text-sm text-gray-500">Amount</p>
                                <p className="font-bold text-green-600 text-lg">₹{amount.toFixed(2)}</p>
                            </div>
                        )}
                    </div>
                </div>
            )}

            {/* QR Code */}
            <div className="flex justify-center mb-6">
                <div className={`p-4 bg-white rounded-xl border-4 ${secondsRemaining <= 10 ? 'border-red-400 countdown-pulse' : 'border-green-400'}`}>
                    <QRCodeSVG
                        value={exitToken}
                        size={200}
                        level="H"
                        includeMargin={true}
                        bgColor="#ffffff"
                        fgColor="#000000"
                    />
                </div>
            </div>

            {/* Countdown Timer */}
            <div className="text-center">
                <p className="text-sm text-gray-500 mb-2">QR Code expires in</p>
                <div className={`text-4xl font-bold ${getUrgencyColor()} countdown-pulse`}>
                    {formatTime(secondsRemaining)}
                </div>
                {secondsRemaining <= 30 && (
                    <p className="text-sm text-yellow-600 mt-2">
                        ⚠️ Please proceed to exit quickly!
                    </p>
                )}
            </div>

            {/* Instructions */}
            <div className="mt-6 bg-blue-50 rounded-xl p-4">
                <h4 className="font-medium text-blue-900 mb-2">Exit Instructions:</h4>
                <ol className="text-sm text-blue-800 space-y-1">
                    <li>1. Walk to the nearest exit gate</li>
                    <li>2. Hold this QR code to the scanner</li>
                    <li>3. Wait for green light to exit</li>
                </ol>
            </div>
        </div>
    );
};

export default ExitQR;
