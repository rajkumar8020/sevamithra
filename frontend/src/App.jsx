import { BrowserRouter, Navigate, Route, Routes, useLocation } from 'react-router';
import Layout from './components/Layout';
import { AppProvider } from './context/AppContext';
import ActionPlanPage from './pages/ActionPlanPage';
import AdminPage from './pages/AdminPage';
import ResetPasswordPage from './pages/ResetPasswordPage';
import ChecklistPage from './pages/ChecklistPage';
import FeedbackPage from './pages/FeedbackPage';
import HomePage from './pages/HomePage';
import OnboardingPage from './pages/OnboardingPage';
import ResultsPage from './pages/ResultsPage';
import SchemeDetailPage from './pages/SchemeDetailPage';

function ResultsRedirect() {
  const { search } = useLocation();
  return <Navigate to={`/search${search}`} replace />;
}

export function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<HomePage />} />
        <Route path="onboarding" element={<OnboardingPage />} />
        <Route path="search" element={<ResultsPage />} />
        <Route path="results" element={<ResultsRedirect />} />
        <Route path="schemes/:id" element={<SchemeDetailPage />} />
        <Route path="checklist" element={<ChecklistPage />} />
        <Route path="action-plan" element={<ActionPlanPage />} />
        <Route path="feedback" element={<FeedbackPage />} />
        <Route path="admin" element={<AdminPage />} />
        <Route path="admin/reset-password" element={<ResetPasswordPage />} />
      </Route>
    </Routes>
  );
}

export default function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <AppRoutes />
      </BrowserRouter>
    </AppProvider>
  );
}
