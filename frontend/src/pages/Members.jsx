import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';

import api from '../api/client';

function Members() {
    const { orgId } = useParams();
    const [members, setMembers] = useState([]);
    const [invitations, setInvitations] = useState([]);
    const [email, setEmail] = useState('');
    const [role, setRole] = useState('member');
    const [error, setError] = useState('');
    const [message, setMessage] = useState('');
    const [reload, setReload] = useState(0);

    useEffect(() => {
        let ignore = false;
        Promise.all([
            api.get(`/organizations/${orgId}/members/`),
            api.get(`/organizations/${orgId}/invitations/`),
        ])
            .then(([membersRes, invitesRes]) => {
                if (ignore) return;
                setMembers(membersRes.data);
                setInvitations(invitesRes.data);
            })
            .catch((err) => {
                if (ignore) return;
                if (err.response?.status === 403) {
                    setError('Only owners and admins can manage members.');
                } else {
                    setError('Could not load members.');
                }
            });
        return () => {
            ignore = true;
        };
    }, [orgId, reload]);

    const handleInvite = async (event) => {
        event.preventDefault();
        setError('');
        setMessage('');
        try {
            await api.post(`/organizations/${orgId}/invitations/`, { email, role });
            setMessage(`Invitation sent to ${email}.`);
            setEmail('');
            setReload((n) => n + 1);
        } catch (err) {
            const data = err.response?.data;
            const first = data ? Object.values(data)[0] : null;
            setError(Array.isArray(first) ? first[0] : (data?.detail || 'Could not send invitation.'));
        }
    };

    return (
        <>
            <header className="topbar">
                <div className="brand">
                    <span className="brand-logo">T</span> TaskFlow
                </div>
                <Link to={`/org/${orgId}`} className="logout-btn">Back to projects</Link>
            </header>

            <div className="page">
                <h2>Members</h2>
                {error && <p className="error">{error}</p>}
                {message && <p className="success">{message}</p>}

                <ul className="org-list">
                    {members.map((m) => (
                        <li key={m.id}>
                            <span className="org-avatar">{m.email.charAt(0).toUpperCase()}</span>
                            <span className="org-name">{m.email}</span>
                            <span className="role">{m.role}</span>
                        </li>
                    ))}
                </ul>

                <h2>Invite someone</h2>
                <form onSubmit={handleInvite} className="inline-form">
                    <input
                        type="email"
                        placeholder="Email address"
                        value={email}
                        onChange={(e) => setEmail(e.target.value)}
                        required
                    />
                    <select value={role} onChange={(e) => setRole(e.target.value)}>
                        <option value="admin">Admin</option>
                        <option value="member">Member</option>
                        <option value="viewer">Viewer</option>
                    </select>
                    <button type="submit">Send invite</button>
                </form>

                {invitations.length > 0 && (
                    <>
                        <h2 style={{ marginTop: 28 }}>Invitations</h2>
                        <ul className="org-list">
                            {invitations.map((inv) => (
                                <li key={inv.id}>
                                    <span className="org-name">{inv.email}</span>
                                    <span className="role">{inv.accepted ? 'accepted' : 'pending'}</span>
                                </li>
                            ))}
                        </ul>
                    </>
                )}
            </div>
        </>
    );
}

export default Members;