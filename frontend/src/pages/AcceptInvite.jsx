import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';

import api from '../api/client';

function AcceptInvite() {
    const { token } = useParams();
    const navigate = useNavigate();
    const [error, setError] = useState('');
    const [message, setMessage] = useState('');
    const loggedIn = Boolean(localStorage.getItem('access'));

    const handleAccept = async () => {
        setError('');
        try {
            const response = await api.post('/organizations/invitations/accept/', { token });
            setMessage(response.data.detail);
            setTimeout(() => navigate('/dashboard'), 1500);
        } catch (err) {
            setError(err.response?.data?.detail || 'Could not accept the invitation.');
        }
    };

    return (
        <div className="auth-page">
            <div className="auth-card">
                <div className="brand">
                    <span className="brand-logo">T</span> TaskFlow
                </div>
                <h1>You're invited</h1>
                <p className="subtitle">Accept to join the workspace.</p>

                {error && <p className="error">{error}</p>}
                {message && <p className="success">{message}</p>}

                {loggedIn ? (
                    <button onClick={handleAccept}>Accept invitation</button>
                ) : (
                    <p>
                        Please <Link to="/login">log in</Link> or <Link to="/register">sign up</Link> with
                        the invited email, then open this link again.
                    </p>
                )}
            </div>
        </div>
    );
}

export default AcceptInvite;