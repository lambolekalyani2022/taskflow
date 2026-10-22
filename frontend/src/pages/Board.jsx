import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';

import api from '../api/client';

const COLUMNS = [
    { key: 'todo', label: 'To Do' },
    { key: 'in_progress', label: 'In Progress' },
    { key: 'done', label: 'Done' },
];

function Board() {
    const { orgId, projectId } = useParams();
    const base = `/organizations/${orgId}/projects/${projectId}/tasks/`;
    const [tasks, setTasks] = useState([]);
    const [title, setTitle] = useState('');
    const [error, setError] = useState('');

    useEffect(() => {
        let ignore = false;
        api.get(base)
            .then((response) => {
                if (!ignore) setTasks(response.data);
            })
            .catch(() => {
                if (!ignore) setError('Could not load tasks.');
            });
        return () => {
            ignore = true;
        };
    }, [base]);

    const handleCreate = async (event) => {
        event.preventDefault();
        setError('');
        try {
            const response = await api.post(base, { title });
            setTasks([...tasks, response.data]);
            setTitle('');
        } catch (err) {
            setError(err.response?.data?.detail || 'Could not create task.');
        }
    };

    const moveTask = async (task, status) => {
        setError('');
        try {
            const response = await api.patch(`${base}${task.id}/`, { status });
            setTasks(tasks.map((t) => (t.id === task.id ? response.data : t)));
        } catch (err) {
            setError(err.response?.data?.detail || 'Could not move task.');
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

            <div className="board-page">
                {error && <p className="error">{error}</p>}

                <form onSubmit={handleCreate} className="inline-form">
                    <input
                        placeholder="New task title"
                        value={title}
                        onChange={(e) => setTitle(e.target.value)}
                        required
                    />
                    <button type="submit">Add task</button>
                </form>

                <div className="board">
                    {COLUMNS.map((column) => (
                        <div key={column.key} className="column">
                            <h3>{column.label}</h3>
                            {tasks.filter((t) => t.status === column.key).map((task) => (
                                <div key={task.id} className="task-card">
                                    <p>{task.title}</p>
                                    <select
                                        value={task.status}
                                        onChange={(e) => moveTask(task, e.target.value)}
                                    >
                                        {COLUMNS.map((c) => (
                                            <option key={c.key} value={c.key}>{c.label}</option>
                                        ))}
                                    </select>
                                </div>
                            ))}
                        </div>
                    ))}
                </div>
            </div>
        </>
    );
}

export default Board;