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
    const [people, setPeople] = useState([]);
    const [title, setTitle] = useState('');
    const [error, setError] = useState('');
    const [selected, setSelected] = useState(null);
    const [comments, setComments] = useState([]);
    const [commentText, setCommentText] = useState('');

    useEffect(() => {
        let ignore = false;
        api.get(base)
            .then((r) => { if (!ignore) setTasks(r.data); })
            .catch(() => { if (!ignore) setError('Could not load tasks.'); });
        api.get(`/organizations/${orgId}/people/`)
            .then((r) => { if (!ignore) setPeople(r.data); })
            .catch(() => { });
        return () => { ignore = true; };
    }, [base, orgId]);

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

    const updateTask = async (task, changes) => {
        setError('');
        try {
            const response = await api.patch(`${base}${task.id}/`, changes);
            setTasks(tasks.map((t) => (t.id === task.id ? response.data : t)));
            if (selected && selected.id === task.id) setSelected(response.data);
        } catch (err) {
            const data = err.response?.data;
            const first = data ? Object.values(data)[0] : null;
            setError(Array.isArray(first) ? first[0] : (data?.detail || 'Could not update task.'));
        }
    };

    const openTask = async (task) => {
        setSelected(task);
        setComments([]);
        try {
            const response = await api.get(`${base}${task.id}/comments/`);
            setComments(response.data);
        } catch {
            setError('Could not load comments.');
        }
    };

    const addComment = async (event) => {
        event.preventDefault();
        try {
            const response = await api.post(`${base}${selected.id}/comments/`, { body: commentText });
            setComments([...comments, response.data]);
            setCommentText('');
        } catch (err) {
            setError(err.response?.data?.detail || 'Could not add comment.');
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
                                <div key={task.id} className="task-card" onClick={() => openTask(task)}>
                                    <p>{task.title}</p>
                                    {task.due_date && <small className="due">Due {task.due_date}</small>}
                                    <select
                                        value={task.status}
                                        onClick={(e) => e.stopPropagation()}
                                        onChange={(e) => updateTask(task, { status: e.target.value })}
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

            {selected && (
                <aside className="detail-panel">
                    <button className="close-btn" onClick={() => setSelected(null)}>Close</button>
                    <h2>{selected.title}</h2>

                    <label>Assignee</label>
                    <select
                        value={selected.assignee || ''}
                        onChange={(e) =>
                            updateTask(selected, { assignee: e.target.value ? Number(e.target.value) : null })
                        }
                    >
                        <option value="">Unassigned</option>
                        {people.map((p) => (
                            <option key={p.id} value={p.user_id}>{p.email}</option>
                        ))}
                    </select>

                    <label>Due date</label>
                    <input
                        type="date"
                        value={selected.due_date || ''}
                        onChange={(e) => updateTask(selected, { due_date: e.target.value || null })}
                    />

                    <h3>Comments</h3>
                    {comments.length === 0 && <p className="muted">No comments yet.</p>}
                    {comments.map((c) => (
                        <div key={c.id} className="comment">
                            <strong>{c.author_email}</strong>
                            <p>{c.body}</p>
                        </div>
                    ))}
                    <form onSubmit={addComment}>
                        <input
                            placeholder="Write a comment"
                            value={commentText}
                            onChange={(e) => setCommentText(e.target.value)}
                            required
                        />
                        <button type="submit">Post</button>
                    </form>
                </aside>
            )}
        </>
    );
}

export default Board;