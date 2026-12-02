import { BrowserRouter, Routes, Route, useLocation } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useQuery } from '@tanstack/react-query';
import { Sidebar } from './components/layout/Sidebar';
import { Header } from './components/layout/Header';
import { Dashboard } from './pages/Dashboard';
import { SchemaPage } from './pages/SchemaPage';
import { HistoryPage } from './pages/HistoryPage';
import { AboutPage } from './pages/AboutPage';
import { getHealth } from './services/api';
import { useState } from 'react';

const queryClient = new QueryClient({
  defaultOptions: {
    queries: { retry: 1, refetchOnWindowFocus: false },
  },
});

const PAGE_TITLES: Record<string, { title: string; subtitle: string }> = {
  '/': { title: 'Dashboard', subtitle: 'Generate and execute SQL queries' },
  '/schema': { title: 'Schema Explorer', subtitle: 'Browse tables and relationships' },
  '/history': { title: 'Query History', subtitle: 'Queries generated this session' },
  '/about': { title: 'About QueryCraft', subtitle: 'How it works' },
};

function AppLayout() {
  const location = useLocation();
  const page = PAGE_TITLES[location.pathname] || PAGE_TITLES['/'];
  const [reuseQuestion, setReuseQuestion] = useState<string | undefined>(undefined);

  const { data: health } = useQuery({
    queryKey: ['health'],
    queryFn: getHealth,
    staleTime: 30000,
    retry: false,
  });

  // Handle history reuse navigation state
  const state = location.state as { reuseQuestion?: string } | null;
  if (state?.reuseQuestion && reuseQuestion !== state.reuseQuestion) {
    setReuseQuestion(state.reuseQuestion);
  }

  return (
    <div className="flex min-h-screen bg-qc-bg text-qc-text font-sans">
      {/* Cobweb decoration – top-left corner */}
      <div className="fixed top-0 left-0 w-24 h-24 opacity-5 pointer-events-none z-50">
        <svg viewBox="0 0 96 96" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M0 0 L96 0 L0 96 Z" fill="#E58A35" opacity="0.3" />
          <path d="M0 0 L48 0 L0 48 Z" stroke="#E58A35" strokeWidth="0.5" fill="none" />
          <path d="M0 0 L24 0 L0 24 Z" stroke="#E58A35" strokeWidth="0.5" fill="none" />
          <path d="M48 0 L0 0 M0 48" stroke="#E58A35" strokeWidth="0.3" strokeDasharray="2 4" />
        </svg>
      </div>

      <Sidebar health={health} />

      <div className="flex-1 flex flex-col md:ml-56">
        <Header title={page.title} subtitle={page.subtitle} />
        <main className="flex-1 overflow-y-auto">
          <Routes>
            <Route
              path="/"
              element={
                <Dashboard
                  initialQuestion={reuseQuestion}
                  onInitialQuestionConsumed={() => setReuseQuestion(undefined)}
                />
              }
            />
            <Route path="/schema" element={<SchemaPage />} />
            <Route path="/history" element={<HistoryPage />} />
            <Route path="/about" element={<AboutPage />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}

export function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <AppLayout />
      </BrowserRouter>
    </QueryClientProvider>
  );
}
