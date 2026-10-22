import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import api from '../api/client';

function Login() {
    const [email, setEmail] = useState('');
    const [password, setPassword] = useState('');
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const handleSubmit = async (event) => {
        event.preventDefault();
        setError('');
        try {
            const response = await api.post('/auth/login/', { email, password });
            localStorage.setItem('access', response.data.access);
            localStorage.setItem('refresh', response.data.refresh);
            navigate('/dashboard');
        } catch {
            setError('Invalid email or password.');
        }
    };

    return (
        <div className="auth-page">
            <div className="auth-card">
                <div className="brand">
                    <span className="brand-logo">T</span> TaskFlow
                </div>
                <h1>Log in to TaskFlow</h1>
                <p className="subtitle">Log in to manage your workspaces.</p>
                <form onSubmit={handleSubmit}>
                    <input
                        type="email"
                        placeholder="Email"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        required
                    />
                    <input
                        type="password"
                        placeholder="Password"
                        value={password}
                        onChange={(e) => setPassword(e.target.value)}
                        required
                    />
                    {error && <p className="error">{error}</p>}
                    <button type="submit">Log in</button>
                </form>
                <p>No account? <Link to="/register">Sign up</Link></p>
            </div>
        </div>
    );
}

export default Login;