import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  FileCheck2,
  AlertTriangle,
  CheckCircle2,
  TrendingUp,
  Building,
  ArrowRight,
  Download,
  Eye,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from 'recharts';
import { KpiCard } from '../components/KpiCard';
import { ModalDescuadre } from '../components/ModalDescuadre';
import {
  getHistorialConciliaciones,
  descargarExcelHistorico,
  getDashboardStats,
} from '../services/api';
import type { ConciliacionItem, DashboardStats } from '../types';
import { useTheme } from '../context/ThemeContext';

const PALETA = ['#eab308', '#ef4444', '#0284c7', '#8b5cf6', '#10b981', '#f97316'];

export const Dashboard: React.FC = () => {
  const [historial, setHistorial] = useState<ConciliacionItem[]>([]);
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [selectedItem, setSelectedItem] = useState<ConciliacionItem | null>(null);
  const { theme } = useTheme();

  useEffect(() => {
    getHistorialConciliaciones().then(setHistorial);
    getDashboardStats().then(setStats);
  }, []);

  const totalConciliaciones = stats?.totalConciliaciones ?? historial.length;
  const conciliadosExitosos =
    stats?.conciliadosExitosos ?? historial.filter((h) => h.estado === 'CONCILIADO').length;
  const descuadradosCount =
    stats?.descuadradosCount ?? historial.filter((h) => h.estado === 'DESCUADRADO').length;
  const volumenProcesado =
    stats?.volumenProcesado ?? historial.reduce((acc, h) => acc + h.saldoExtracto, 0);

  const isDark = theme === 'dark';

  const reglas = stats?.partidasPorRegla;
  const dataReglas = [
    { name: 'Regla 1 (Consignaciones)', monto: reglas?.regla1 ?? 0, color: '#00a8e8' },
    { name: 'Regla 2 (Giros pend.)', monto: reglas?.regla2 ?? 0, color: '#f97316' },
    { name: 'Regla 3 (Cheques pend.)', monto: reglas?.regla3 ?? 0, color: '#10b981' },
    { name: 'Regla 4 (Notas débito)', monto: reglas?.regla4 ?? 0, color: '#ec4899' },
  ];

  const dataBancos = (stats?.volumenPorBanco ?? []).map((b, i) => ({
    name: b.name,
    value: b.value,
    color: PALETA[i % PALETA.length],
  }));

  const formatCurrency = (val: number) =>
    new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(val);

  return (
    <div className="space-y-6">
      {/* Modal de Auditoría y Diagnóstico de Descuadre */}
      <ModalDescuadre item={selectedItem} onClose={() => setSelectedItem(null)} />

      {/* Header Section */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">
            Dashboard de Conciliación
          </h1>
          <p className="text-sm text-slate-500 dark:text-slate-400 font-medium">
            Resumen en tiempo real de extractos bancarios y movimientos contables.
          </p>
        </div>
        <Link
          to="/nueva-conciliacion"
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white font-bold text-sm transition-all shadow-lg shadow-cyan-600/20 hover:shadow-cyan-600/30"
        >
          <FileCheck2 className="w-4.5 h-4.5" />
          <span>Nueva Conciliación</span>
        </Link>
      </div>

      {/* KPI Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <KpiCard
          title="Total Conciliaciones"
          value={totalConciliaciones}
          subtitle="Procesadas históricamente"
          icon={Building}
          color="cyan"
        />
        <KpiCard
          title="Conciliados Perfectos"
          value={conciliadosExitosos}
          subtitle="Sin descuadres"
          icon={CheckCircle2}
          color="emerald"
        />
        <KpiCard
          title="Descuadres por Revisar"
          value={descuadradosCount}
          subtitle="Requieren auditoría"
          icon={AlertTriangle}
          color="orange"
        />
        <KpiCard
          title="Volumen Procesado"
          value={formatCurrency(volumenProcesado)}
          subtitle="Total acumulado"
          icon={TrendingUp}
          color="purple"
        />
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Bar Chart - Partidas por Regla */}
        <div className="lg:col-span-2 p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm shadow-slate-200/50 dark:shadow-none">
          <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100 mb-1">
            Partidas Pendientes por Regla Financiera
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 font-medium mb-4">
            Monto de diferencias no cruzadas clasificadas automáticamente.
          </p>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={dataReglas} margin={{ top: 10, right: 10, left: 0, bottom: 0 }}>
                <XAxis dataKey="name" stroke={isDark ? '#64748b' : '#94a3b8'} fontSize={11} tickLine={false} />
                <YAxis stroke={isDark ? '#64748b' : '#94a3b8'} fontSize={11} tickLine={false} tickFormatter={(v) => `$${v / 1000000}M`} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: isDark ? '#0f172a' : '#ffffff',
                    borderColor: isDark ? '#334155' : '#cbd5e1',
                    borderRadius: '12px',
                    color: isDark ? '#f8fafc' : '#0f172a',
                    boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1)',
                  }}
                  formatter={(value: any) => [formatCurrency(Number(value || 0)), 'Monto']}
                />
                <Bar dataKey="monto" radius={[6, 6, 0, 0]}>
                  {dataReglas.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.color} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Pie Chart - Distribución por Banco */}
        <div className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 flex flex-col shadow-sm shadow-slate-200/50 dark:shadow-none">
          <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100 mb-1">Volumen por Banco</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 font-medium mb-4">Distribución porcentual de operaciones</p>
          <div className="h-48 my-auto">
            {dataBancos.length === 0 ? (
              <div className="h-full flex items-center justify-center text-xs text-slate-400">
                Aún no hay conciliaciones registradas.
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={dataBancos}
                    cx="50%"
                    cy="50%"
                    innerRadius={50}
                    outerRadius={75}
                    paddingAngle={4}
                    dataKey="value"
                  >
                    {dataBancos.map((entry, index) => (
                      <Cell key={`cell-pie-${index}`} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip
                    contentStyle={{
                      backgroundColor: isDark ? '#0f172a' : '#ffffff',
                      borderColor: isDark ? '#334155' : '#cbd5e1',
                      borderRadius: '12px',
                      color: isDark ? '#f8fafc' : '#0f172a',
                    }}
                    formatter={(v) => [`${v}%`, 'Porcentaje']}
                  />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>
          <div className="grid grid-cols-2 gap-2 text-xs pt-2 border-t border-slate-200 dark:border-slate-800">
            {dataBancos.map((b) => (
              <div key={b.name} className="flex items-center gap-2">
                <span className="w-2.5 h-2.5 rounded-full shrink-0" style={{ backgroundColor: b.color }} />
                <span className="text-slate-700 dark:text-slate-300 font-semibold truncate">{b.name}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recent Conciliations Table */}
      <div className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-sm shadow-slate-200/50 dark:shadow-none">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">Últimas Conciliaciones Procesadas</h3>
            <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">
              Haz clic en el estado o en ver auditoría para analizar descuadres
            </p>
          </div>
          <Link
            to="/historial"
            className="text-xs font-bold text-cyan-600 dark:text-cyan-400 hover:text-cyan-500 flex items-center gap-1"
          >
            <span>Ver todo</span>
            <ArrowRight className="w-3.5 h-3.5" />
          </Link>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 dark:bg-slate-950 text-slate-500 dark:text-slate-400 uppercase tracking-wider border-b border-slate-200 dark:border-slate-800">
              <tr>
                <th className="p-3 rounded-l-lg">Banco / Cuenta</th>
                <th className="p-3">Período / Corte</th>
                <th className="p-3">Saldo Extracto</th>
                <th className="p-3">Saldo Libros</th>
                <th className="p-3">Estado (Clic para detalle)</th>
                <th className="p-3 rounded-r-lg text-right">Acción</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800/60 text-slate-700 dark:text-slate-300 font-medium">
              {historial.length === 0 && (
                <tr>
                  <td colSpan={6} className="p-8 text-center text-slate-500">
                    No hay conciliaciones registradas todavía.
                  </td>
                </tr>
              )}
              {historial.map((item) => (
                <tr key={item.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/40 transition-colors">
                  <td className="p-3">
                    <p className="text-slate-900 dark:text-slate-100 font-bold">{item.nombreBanco}</p>
                    <p className="text-[11px] text-slate-500 dark:text-slate-400 font-mono">{item.numeroCuenta} ({item.tipoCuenta})</p>
                  </td>
                  <td className="p-3">
                    <p className="font-semibold text-slate-800 dark:text-slate-200">{item.periodo}</p>
                    <p className="text-[11px] text-slate-500 dark:text-slate-400">{item.fechaCorte}</p>
                  </td>
                  <td className="p-3 font-mono">{formatCurrency(item.saldoExtracto)}</td>
                  <td className="p-3 font-mono">{formatCurrency(item.saldoLibros)}</td>
                  <td className="p-3">
                    {item.estado === 'CONCILIADO' ? (
                      <button
                        type="button"
                        onClick={() => setSelectedItem(item)}
                        className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-500/20 hover:bg-emerald-500/20 transition-colors cursor-pointer"
                      >
                        <CheckCircle2 className="w-3 h-3" />
                        Conciliado
                      </button>
                    ) : (
                      <button
                        type="button"
                        onClick={() => setSelectedItem(item)}
                        className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-amber-500/10 text-amber-700 dark:text-amber-400 border border-amber-500/20 hover:bg-amber-500/20 transition-colors cursor-pointer"
                        title="Haz clic para ver el desglose y causa del descuadre"
                      >
                        <AlertTriangle className="w-3 h-3" />
                        Descuadrado ({formatCurrency(item.diferencia)})
                      </button>
                    )}
                  </td>
                  <td className="p-3 text-right flex items-center justify-end gap-1">
                    <button
                      type="button"
                      onClick={() => setSelectedItem(item)}
                      className="p-1.5 rounded-lg text-slate-400 hover:text-cyan-600 dark:hover:text-cyan-400 hover:bg-cyan-500/10 transition-colors cursor-pointer"
                      title="Ver Auditoría del Descuadre"
                    >
                      <Eye className="w-4 h-4" />
                    </button>
                    <button
                      type="button"
                      onClick={() => descargarExcelHistorico(item.id, item.archivoExcelNombre)}
                      className="p-1.5 rounded-lg text-slate-400 hover:text-cyan-600 dark:hover:text-cyan-400 hover:bg-cyan-500/10 transition-colors cursor-pointer"
                      title="Descargar Excel"
                    >
                      <Download className="w-4 h-4" />
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
