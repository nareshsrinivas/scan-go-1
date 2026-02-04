/**
 * App.tsx - Main Application Component
 * 
 * This is the root component that sets up routing for the Scan & Pay system.
 * 
 * Routes:
 * - / : ScanPage - Product QR scanning and cart management
 * - /payment : PaymentPage - UPI payment processing
 * - /exit : ExitPage - Exit QR display and verification
 */
import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import ScanPage from './pages/ScanPage';
import PaymentPage from './pages/PaymentPage';
import ExitPage from './pages/ExitPage';

const App: React.FC = () => {
    return (
        <BrowserRouter>
            <div className="min-h-screen bg-gradient-to-br from-gray-50 to-gray-100">
                <Routes>
                    {/* Main scanning page - customers scan product QR codes here */}
                    <Route path="/" element={<ScanPage />} />

                    {/* Payment page - UPI payment processing */}
                    <Route path="/payment" element={<PaymentPage />} />

                    {/* Exit page - displays exit QR after successful payment */}
                    <Route path="/exit" element={<ExitPage />} />

                    {/* Redirect any unknown routes to home */}
                    <Route path="*" element={<Navigate to="/" replace />} />
                </Routes>
            </div>
        </BrowserRouter>
    );
};

export default App;
