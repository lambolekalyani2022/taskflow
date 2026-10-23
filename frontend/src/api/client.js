import axios from 'axios';

const api = axios.create({
    baseURL: 'http://127.0.0.1:8000/api',
});

// attach the access token to every request, if we have one
const PUBLIC_PATHS = ['/auth/login/', '/auth/register/'];

api.interceptors.request.use((config) => {
    const token = localStorage.getItem('access');
    if (token && !PUBLIC_PATHS.includes(config.url)) {
        config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
});

export default api;