import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';

// Auth components
import Login from './components/auth/Login';
import Register from './components/auth/Register';
import EmailVerification from './components/common/EmailVerification';
import PasswordReset from './components/common/PasswordReset';

// Common components
import Navbar from './components/common/Navbar';
import Sidebar from './components/common/Sidebar';
import LoadingSpinner from './components/common/LoadingSpinner';

// Pages
import Home from './pages/Home';
import Profile from './pages/Profile';
import NotFound from './pages/NotFound';

// Student features
import TutorChat from './components/tutor/TutorChat';
import QuizGenerator from './components/quiz/QuizGenerator';
import ContentUpload from './components/content/ContentUpload';
import ContentLibrary from './components/content/ContentLibrary';
import Dashboard from './components/analytics/Dashboard';

// Educator features
import AdminPanel from './components/educator/AdminPanel';

import './styles/index.css';

// Protected Route wrapper
const ProtectedRoute = ({ children, requireEducator = false }) => {
    const { isAuthenticated, isEducator, loading } = useAuth();

    if (loading) {
        return <LoadingSpinner />;
    }

    if (!isAuthenticated) {
        return <Navigate to="/login" />;
    }

    if (requireEducator && !isEducator) {
        return <Navigate to="/" />;
    }

    return children;
};

// App layout with navigation
const AppLayout = ({ children }) => {
    const { isAuthenticated } = useAuth();

    return (
        <div className="app-container">
            <Navbar />
            <div className="app-content">
                {isAuthenticated && <Sidebar />}
                <main className="main-content">
                    {children}
                </main>
            </div>
        </div>
    );
};

function App() {
    return (
        <Router>
            <AuthProvider>
                <AppLayout>
                    <Routes>
                        {/* Public routes */}
                        <Route path="/login" element={<Login />} />
                        <Route path="/register" element={<Register />} />
                        <Route path="/verify/:token" element={<EmailVerification />} />
                        <Route path="/reset-password/:token" element={<PasswordReset />} />

                        {/* Protected routes */}
                        <Route 
                            path="/" 
                            element={
                                <ProtectedRoute>
                                    <Home />
                                </ProtectedRoute>
                            } 
                        />
                        <Route 
                            path="/profile" 
                            element={
                                <ProtectedRoute>
                                    <Profile />
                                </ProtectedRoute>
                            } 
                        />
                        <Route 
                            path="/tutor" 
                            element={
                                <ProtectedRoute>
                                    <TutorChat />
                                </ProtectedRoute>
                            } 
                        />
                        <Route 
                            path="/quiz" 
                            element={
                                <ProtectedRoute>
                                    <QuizGenerator />
                                </ProtectedRoute>
                            } 
                        />
                        <Route 
                            path="/content" 
                            element={
                                <ProtectedRoute>
                                    <ContentLibrary />
                                </ProtectedRoute>
                            } 
                        />
                        <Route 
                            path="/content/upload" 
                            element={
                                <ProtectedRoute>
                                    <ContentUpload />
                                </ProtectedRoute>
                            } 
                        />
                        <Route 
                            path="/analytics" 
                            element={
                                <ProtectedRoute>
                                    <Dashboard />
                                </ProtectedRoute>
                            } 
                        />

                        {/* Educator-only routes */}
                        <Route 
                            path="/educator" 
                            element={
                                <ProtectedRoute requireEducator>
                                    <AdminPanel />
                                </ProtectedRoute>
                            } 
                        />

                        {/* 404 */}
                        <Route path="*" element={<NotFound />} />
                    </Routes>
                </AppLayout>
            </AuthProvider>
        </Router>
    );
}

export default App;