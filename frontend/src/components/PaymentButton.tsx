/**
 * PaymentButton Component
 * 
 * A visually appealing button component for UPI payment.
 * Opens the UPI app when clicked for seamless payment experience.
 * 
 * Props:
 * - upiLink: The UPI deep link to open payment app
 * - amount: Payment amount to display
 * - loading: Whether payment is being processed
 * - onPaymentInitiated: Callback when payment is initiated
 */
import React from 'react';

interface PaymentButtonProps {
    upiLink: string;
    amount: number;
    loading?: boolean;
    onPaymentInitiated?: () => void;
    disabled?: boolean;
}

const PaymentButton: React.FC<PaymentButtonProps> = ({
    upiLink,
    amount,
    loading = false,
    onPaymentInitiated,
    disabled = false,
}) => {
    const handleClick = () => {
        if (disabled || loading) return;

        // Open UPI app with deep link
        window.location.href = upiLink;

        // Notify parent component
        if (onPaymentInitiated) {
            onPaymentInitiated();
        }
    };

    return (
        <button
            onClick={handleClick}
            disabled={disabled || loading}
            className={`
        w-full py-4 px-6 rounded-xl font-bold text-lg text-white
        upi-button shadow-lg
        flex items-center justify-center gap-3
        ${disabled || loading ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
      `}
        >
            {loading ? (
                <>
                    <div className="loading-spinner w-6 h-6 border-2 border-white border-t-transparent" />
                    <span>Processing...</span>
                </>
            ) : (
                <>
                    {/* UPI Icon */}
                    <svg
                        className="w-8 h-8"
                        viewBox="0 0 24 24"
                        fill="none"
                        xmlns="http://www.w3.org/2000/svg"
                    >
                        <path
                            d="M12 2L2 7L12 12L22 7L12 2Z"
                            stroke="currentColor"
                            strokeWidth="2"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                        />
                        <path
                            d="M2 17L12 22L22 17"
                            stroke="currentColor"
                            strokeWidth="2"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                        />
                        <path
                            d="M2 12L12 17L22 12"
                            stroke="currentColor"
                            strokeWidth="2"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                        />
                    </svg>
                    <span>Pay ₹{amount.toFixed(2)} via UPI</span>
                </>
            )}
        </button>
    );
};

export default PaymentButton;
