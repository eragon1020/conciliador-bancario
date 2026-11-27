import React from 'react';
import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { ThemeProvider } from './context/ThemeContext';
import { Sidebar } from './components/Sidebar';
import { Navbar } from './components/Navbar';
import { Dashboard } from './pages/Dashboard';
import { NuevaConciliacion } from './pages/NuevaConciliacion';
import { Historial } from './pages/Historial';
import { Cuentas } from './pages/Cuentas';

export const App: React.FC = () => {
  return (
    <ThemeProvider>
      <BrowserRouter>
        <div className="flex min-h-screen bg-[var(--bg-main)] text-[var(--text-primary)] antialiased font-sans transition-colors duration-200">
          <Sidebar />
          <div className="flex-1 flex flex-col min-w-0">
            <Navbar />
            <main className="flex-1 p-6 md:p-8 max-w-7xl w-full mx-auto">
              <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/nueva-conciliacion" element={<NuevaConciliacion />} />
                <Route path="/historial" element={<Historial />} />
                <Route path="/cuentas" element={<Cuentas />} />
              </Routes>
            </main>
          </div>
        </div>
      </BrowserRouter>
    </ThemeProvider>
  );
};

export default App;
