import { useCallback, useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';

import api from '../api/client';

function Dashboard() {
    const [organizations, setOrganizations] = useState([]);
    const [name, setName] = useState('');
    const [error, setError] = useState('');
    const navigate = useNavigate();

    const loadOrganizations = useCallback(async () => {
        try {
            const response = await api.get('/organizations/');
            setOrganizations(response.data);
        } catch (err) {
            if (err.response?.status === 401) {
                localStorage.clear();
                navigate('/login');
            } else {
                setError('Could not load organizations.');
            }
        }
    }, [navigate]);

    useEffect(() => {
        let ignore = false;

        api.get('/organizations/')
            .then((response) => {
                if (!ignore) setOrganizations(response.data);
            })
            .catch((err) => {
                if (err.response?.status === 401) {
                    localStorage.clear();
                    navigate('/login');
                } else if (!ignore) {
                    setError('Could not load organizations.');
                }
            });

        return () => {
            ignore = true;
        };
    }, [navigate]);

    const handleCreate = async (event) => {
        event.preventDefault();
        setError('');
        try {
            await api.post('/organizations/', { name });
            setName('');
            loadOrganizations();
        } catch {
            setError('Could not create organization.');
        }
    };

    const handleLogout = () => {
        localStorage.clear();
        navigate('/login');
    };

    return (
        <div className="page">
            <header className="topbar">
                <h1>TaskFlow</h1>
                <button onClick={handleLogout}>Log out</button>
            </header>

            <h2>Your workspaces</h2>
            {error && <p className="error">{error}</p>}
            {organizations.length === 0 && <p>You have no workspaces yet. Create one below.</p>}
            <ul className="org-list">
                {organizations.map((org) => (
                    <li key={org.id}>
                        <strong>{org.name}</strong> <span className="role">{org.role}</span>
                    </li>
                ))}
            </ul>

            <form onSubmit={handleCreate} className="inline-form">
                <input
                    placeholder="New workspace name"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    required
                />
                <button type="submit">Create</button>
            </form>
        </div>
    );
}

export default Dashboard;