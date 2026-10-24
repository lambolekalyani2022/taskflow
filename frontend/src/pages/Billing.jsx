import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';

import api from '../api/client';

function Billing() {
    const { orgId } = useParams();
    const [info, setInfo] = useState(null);
    const [error, setError] = useState('');
    const [message, setMessage] = useState('');

    useEffect(() => {
        let ignore = false;
        api.get(`/organizations/${orgId}/billing/status/`)
            .then((r) => { if (!ignore) setInfo(r.data); })
            .catch(() => { if (!ignore) setError('Could not load billing info.'); });
        return () => { ignore = true; };
    }, [orgId]);

    const handleUpgrade = async () => {
        setError('');
        try {
            const response = await api.post(`/organizations/${orgId}/billing/checkout/`);
            setMessage(
                `Checkout created. Mock payment token: ${response.data.session_token}. ` +
                'Complete it with: python mock_pay.py <token>'
            );
        } catch (err) {
            setError(err.response?.data?.detail || 'Could not start checkout.');
        }
    };

    const limitText = (item) => (item.limit === null ? `${item.used} (unlimited)` : `${item.used} / ${item.limit}`);

    return (
        <>
            <header className="topbar">
                <div className="brand">
                    <span className="brand-logo">T</span> TaskFlow
                </div>
                <Link to={`/org/${orgId}`} className="logout-btn">Back to projects</Link>
            </header>

            <div className="page">
                <h2>Plan and usage</h2>
                {error && <p className="error">{error}</p>}
                {message && <p className="success">{message}</p>}

                {info && (
                    <>
                        <div className="plan-card">
                            <span className="role">{info.plan}</span>
                            <p>Projects: <strong>{limitText(info.projects)}</strong></p>
                            <p>Members: <strong>{limitText(info.members)}</strong></p>
                        </div>

                        {info.plan === 'free' && info.role === 'owner' && (
                            <button className="upgrade-btn" onClick={handleUpgrade}>Upgrade to Pro</button>
                        )}
                        {info.plan === 'free' && info.role !== 'owner' && (
                            <div className="empty">Only the owner can upgrade the plan.</div>
                        )}
                    </>
                )}
            </div>
        </>
    );
}

export default Billing;