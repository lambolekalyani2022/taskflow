import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

import api from '../api/client';

function Register() {
    const [form, setForm] = useState({
        email: '',
        username: '',
        password: '',
    });
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const handleChange = (event) => {
        setForm({ ...form, [event.target.name]: event.target.value });
    };

    const handleSubmit = async (event) => {
        event.preventDefault();
        setError('');
        try {
            await api.post('/auth/register/', form);
            navigate('/login');
        } catch (err) {
            const data = err.response?.data;
            if (!err.response) {
                setError('Cannot reach the server. Is the backend running?');
                return;
            }
            const first = data ? Object.values(data)[0] : null;
            setError(Array.isArray(first) ? first[0] : (data?.detail || 'Registration failed.'));
        }
    };

    return (
        <div className="auth-page">
            <div className="auth-card">
                <div className="brand">
                    <span className="brand-logo">T</span> TaskFlow
                </div>
                <h1>Create your account</h1>
                <p className="subtitle">Start your first workspace in minutes.</p>
                <form onSubmit={handleSubmit}>
                    <input name="email" type="email" placeholder="Email"
                        value={form.email} onChange={handleChange} required />
                    <input name="username" placeholder="Username"
                        value={form.username} onChange={handleChange} required />
                    <input name="password" type="password" placeholder="Password (min 8 characters)"
                        value={form.password} onChange={handleChange} required />
                    {error && <p className="error">{error}</p>}
                    <button type="submit">Sign up</button>
                </form>
                <p>Already have an account? <Link to="/login">Log in</Link></p>
            </div>
        </div>
    );
}

export default Register;