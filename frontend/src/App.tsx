import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'sonner';
import { Component, ReactNode } from 'react';
import { LanguageProvider } from './hooks/useLanguage';
import { AuthProvider, useAuth } from './hooks/useAuth';
import { Header } from './components/Header';
import { ChatView } from './components/ChatView';
import { AdminPanel } from './components/AdminPanel';
import { LogoutScreen } from './components/LogoutScreen';

// Error Boundary
class ErrorBoundary extends Component<{ children: ReactNode }, { hasError: boolean; error: any }> {
  constructor(props: { children: ReactNode }) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error: any) {
    return { hasError: true, error };
  }

  componentDidCatch(error: any, errorInfo: any) {
    console.error('React Error Boundary caught:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div style={{ padding: '20px', color: 'red' }}>
          <h1>Something went wrong</h1>
          <pre>{String(this.state.error)}</pre>
          <button onClick={() => window.location.reload()}>Reload</button>
        </div>
      );
    }
    return this.props.children;
  }
}

// Protected route wrapper
function ProtectedRoute({ children, requireAdmin = false }: { children: React.ReactNode; requireAdmin?: boolean }) {
  const { user, loading, isAdmin } = useAuth();

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen" style={{ backgroundColor: '#F7F7F7' }}>
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-gray-900 mx-auto mb-4"></div>
          <p style={{ color: '#5F5F5F' }}>Loading...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    // Redirect to backend login
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:3000';
    window.location.href = `${apiUrl}/auth/login`;
    return null;
  }

  if (requireAdmin && !isAdmin) {
    // Not admin - redirect to chat
    return <Navigate to="/chat" replace />;
  }

  return <>{children}</>;
}

function AppLayout() {
  const { isAdmin, isLoggingOut, loading } = useAuth();

  // Show logout screen when logging out - nothing else should render
  if (isLoggingOut) {
    return <LogoutScreen />;
  }

  return (
    <div className="flex flex-col h-screen" style={{ backgroundColor: '#F7F7F7' }}>
      <Header isAdmin={isAdmin} />
      <Routes>
        {/* Default route - redirect based on role (wait for loading to finish) */}
        <Route 
          path="/" 
          element={loading ? null : <Navigate to={isAdmin ? "/admin" : "/chat"} replace />} 
        />
        <Route
          path="/chat"
          element={
            <ProtectedRoute>
              <ChatView />
            </ProtectedRoute>
          }
        />
        <Route
          path="/admin"
          element={
            <ProtectedRoute requireAdmin>
              <AdminPanel />
            </ProtectedRoute>
          }
        />
        <Route path="*" element={<Navigate to={isAdmin ? "/admin" : "/chat"} replace />} />
      </Routes>
    </div>
  );
}

export default function App() {
  const handleLogout = () => {
    // Backend logout will handle redirect after deleting cookie
    const apiUrl = import.meta.env.VITE_API_URL || 'http://localhost:3000';
    window.location.href = `${apiUrl}/auth/logout`;
  };

  return (
    <ErrorBoundary>
      <BrowserRouter>
        <LanguageProvider>
          <AuthProvider onLogout={handleLogout}>
            <Toaster position="top-right" richColors closeButton style={{ marginTop: '40px' }} />
            <AppLayout />
          </AuthProvider>
        </LanguageProvider>
      </BrowserRouter>
    </ErrorBoundary>
  );
}