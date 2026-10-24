import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';

import api from '../api/client';

function Workspace() {
    const { orgId } = useParams();
    const [projects, setProjects] = useState([]);
    const [name, setName] = useState('');
    const [error, setError] = useState('');
    const [activities, setActivities] = useState([]);

    useEffect(() => {
        let ignore = false;
        api.get(`/organizations/${orgId}/projects/`)
            .then((response) => {
                if (!ignore) setProjects(response.data);
            })
            .catch(() => {
                if (!ignore) setError('Could not load projects.');
            });
        api.get(`/organizations/${orgId}/activity/`)
            .then((response) => {
                if (!ignore) setActivities(response.data);
            })
            .catch(() => { });
        return () => {
            ignore = true;
        };
    }, [orgId]);

    const handleCreate = async (event) => {
        event.preventDefault();
        setError('');
        try {
            const response = await api.post(`/organizations/${orgId}/projects/`, { name });
            setProjects([...projects, response.data]);
            setName('');
        } catch (err) {
            setError(err.response?.data?.detail || 'Could not create project.');
        }
    };

    return (
        <>
            <header className="topbar">
                <div className="brand">
                    <span className="brand-logo">T</span> TaskFlow
                </div>
                <Link to="/dashboard" className="logout-btn">All workspaces</Link>
                <div>
                    <Link to={`/org/${orgId}/members`} className="logout-btn">Members</Link>{' '}
                    <Link to={`/org/${orgId}/billing`} className="logout-btn">Billing</Link>{' '}
                    <Link to="/dashboard" className="logout-btn">All workspaces</Link>
                </div>
            </header>

            <div className="page">
                <h2>Projects</h2>
                {error && <p className="error">{error}</p>}
                {projects.length === 0 && <div className="empty">No projects yet.</div>}
                <ul className="org-list">
                    {projects.map((project) => (
                        <li key={project.id}>
                            <Link to={`/org/${orgId}/project/${project.id}`} className="org-link">
                                <span className="org-avatar">{project.name.charAt(0).toUpperCase()}</span>
                                <span className="org-name">{project.name}</span>
                            </Link>
                        </li>
                    ))}
                </ul>

                <form onSubmit={handleCreate} className="inline-form">
                    <input
                        placeholder="New project name"
                        value={name}
                        onChange={(e) => setName(e.target.value)}
                        required
                    />
                    <button type="submit">Create project</button>
                </form>

                <h2 style={{ marginTop: 32 }}>Recent activity</h2>
                {activities.length === 0 && <div className="empty">No activity yet.</div>}
                <ul className="activity-list">
                    {activities.map((a) => (
                        <li key={a.id}>
                            <span className="activity-dot" />
                            <div>
                                <p>{a.message}</p>
                                <small>{new Date(a.created_at).toLocaleString()}</small>
                            </div>
                        </li>
                    ))}
                </ul>
            </div>
        </>
    );
}

export default Workspace;