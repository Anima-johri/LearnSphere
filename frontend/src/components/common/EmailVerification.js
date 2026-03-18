import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { authAPI } from '../../services/api';

const EmailVerification = () => {
    const { token } = useParams();
    const navigate = useNavigate();
    const [status, setStatus] = useState('verifying'); // verifying, success, error
    const [message, setMessage] = useState('');

    useEffect(() => {
        verifyEmail();
    }, []);

    const verifyEmail = async () => {
        try {
            const response = await authAPI.verifyEmail(token);
            setStatus('success');
            setMessage(response.data.message);
            setTimeout(() => navigate('/login'), 3000);
        } catch (err) {
            setStatus('error');
            setMessage(err.response?.data?.error || 'Verification failed');
        }
    };

    return (
        <div className="auth-container">
            <div className="auth-card">
                {status === 'verifying' && (
                    <>
                        <div className="spinner"></div>
                        <h2>Verifying your email...</h2>
                    </>
                )}
                
                {status === 'success' && (
                    <>
                        <div className="success-icon">✓</div>
                        <h2>Email Verified!</h2>
                        <p>{message}</p>
                        <p>Redirecting to login...</p>
                    </>
                )}
                
                {status === 'error' && (
                    <>
                        <div className="error-icon">✗</div>
                        <h2>Verification Failed</h2>
                        <p>{message}</p>
                        <button onClick={() => navigate('/login')} className="btn-primary">
                            Go to Login
                        </button>
                    </>
                )}
            </div>
        </div>
    );
};

export default EmailVerification;