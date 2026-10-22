import { useCallback, useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';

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
        <>
            <header className="topbar">
                <div className="brand">
                    <span className="brand-logo">T</span> TaskFlow
                </div>
                <button className="logout-btn" onClick={handleLogout}>Log out</button>
            </header>

            <div className="page">
                <h2>Your workspaces</h2>
                {error && <p className="error">{error}</p>}
                {organizations.length === 0 && (
                    <div className="empty">No workspaces yet. Create your first one below.</div>
                )}
                <ul className="org-list">
                    {organizations.map((org) => (
                        <li key={org.id}>
                            <Link to={`/org/${org.id}`} className="org-link">
                                <span className="org-avatar">{org.name.charAt(0).toUpperCase()}</span>
                                <span className="org-name">{org.name}</span>
                                <span className="role">{org.role}</span>
                            </Link>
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
                    <button type="submit">Create workspace</button>
                </form>
            </div>
        </>
    );
}

export default Dashboard;