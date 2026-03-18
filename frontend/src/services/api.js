import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5001/api/v1';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json'
    }
});

// Request interceptor
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('token');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Response interceptor
api.interceptors.response.use(
    (response) => response,
    (error) => {
        if (error.response?.status === 401) {
            // Token expired or invalid
            localStorage.removeItem('token');
            window.location.href = '/login';
        }
        return Promise.reject(error);
    }
);

// API service methods
export const authAPI = {
    login: (email, password) => api.post('/auth/login', { email, password }),
    register: (data) => api.post('/auth/register', data),
    verifyEmail: (token) => api.get(`/auth/verify/${token}`),
    forgotPassword: (email) => api.post('/auth/forgot-password', { email }),
    resetPassword: (token, newPassword) => api.post('/auth/reset-password', { token, new_password: newPassword }),
    getProfile: () => api.get('/auth/profile'),
    updateProfile: (data) => api.put('/auth/profile', data)
};

export const tutorAPI = {
    ask: (message, conversationId, depth, topic) => 
        api.post('/tutor/ask', { message, conversation_id: conversationId, depth, topic }),
    getConversations: () => api.get('/tutor/conversations'),
    getConversation: (id) => api.get(`/tutor/conversations/${id}`),
    deleteConversation: (id) => api.delete(`/tutor/conversations/${id}`),
    submitFeedback: (conversationId, messageIndex, rating) => 
        api.post('/tutor/feedback', { conversation_id: conversationId, message_index: messageIndex, rating })
};

export const quizAPI = {
    generate: (topic, contentId, difficulty, numQuestions) => 
        api.post('/quiz/generate', { topic, content_id: contentId, difficulty, num_questions: numQuestions }),
    submit: (quizId, answers) => api.post('/quiz/submit', { quiz_id: quizId, answers }),
    getResult: (resultId) => api.get(`/quiz/results/${resultId}`),
    getAllResults: (page, perPage, topic) => 
        api.get('/quiz/results', { params: { page, per_page: perPage, topic } })
};

export const contentAPI = {
    upload: (formData) => api.post('/content/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
    }),
    summarize: (contentId, length) => api.post(`/content/${contentId}/summarize`, { length }),
    generateFlashcards: (contentId, numCards) => api.post(`/content/${contentId}/flashcards`, { num_cards: numCards }),
    getLibrary: () => api.get('/content/library'),
    getContent: (id) => api.get(`/content/${id}`)
};

export const analyticsAPI = {
    getDashboard: () => api.get('/analytics/dashboard')
};

export const educatorAPI = {
    createClassroom: (name, description) => api.post('/educator/classrooms', { name, description }),
    getClassrooms: () => api.get('/educator/classrooms'),
    inviteStudent: (classroomId, email) => api.post(`/educator/classrooms/${classroomId}/invite`, { email }),
    getStudents: (classroomId) => api.get(`/educator/classrooms/${classroomId}/students`),
    assignContent: (classroomId, contentId) => api.post(`/educator/classrooms/${classroomId}/assign`, { content_id: contentId }),
    getAnalytics: (classroomId) => api.get(`/educator/classrooms/${classroomId}/analytics`)
};

export default api;