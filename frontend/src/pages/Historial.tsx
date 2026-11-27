import React, { useEffect, useState } from 'react';
import {
  Search,
  Filter,
  Download,
  CheckCircle2,
  AlertTriangle,
  Building2,
  Calendar,
  Eye,
} from 'lucide-react';
import { ModalDescuadre } from '../components/ModalDescuadre';
import { getHistorialConciliaciones, descargarExcelHistorico } from '../services/api';
import type { ConciliacionItem } from '../types';

export const Historial: React.FC = () => {
  const [items, setItems] = useState<ConciliacionItem[]>([]);
  const [selectedItem, setSelectedItem] = useState<ConciliacionItem | null>(null);
  const [searchTerm, setSearchTerm] = useState('');
  const [filtroEstado, setFiltroEstado] = useState<'TODOS' | 'CONCILIADO' | 'DESCUADRADO'>('TODOS');

  useEffect(() => {
    getHistorialConciliaciones().then(setItems);
  }, []);

  const filteredItems = items.filter((item) => {
    const matchSearch =
      item.nombreBanco.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.numeroCuenta.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.periodo.toLowerCase().includes(searchTerm.toLowerCase());

    const matchEstado = filtroEstado === 'TODOS' || item.estado === filtroEstado;

    return matchSearch && matchEstado;
  });

  const formatCurrency = (val: number) =>
    new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(val);

  return (
    <div className="space-y-6">
      {/* Modal de Auditoría y Diagnóstico de Descuadre */}
      <ModalDescuadre item={selectedItem} onClose={() => setSelectedItem(null)} />

      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">
          Historial & Auditoría de Conciliaciones
        </h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 font-medium">
          Consulta y analiza el desglose de descuadres e informes anteriores.
        </p>
      </div>

      {/* Search and Filters Bar */}
      <div className="p-4 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 flex flex-col md:flex-row gap-4 items-center justify-between shadow-sm shadow-slate-200/50 dark:shadow-none">
        <div className="relative w-full md:w-80">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Buscar por banco, cuenta o período..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl pl-9 pr-3 py-2 text-xs text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500"
          />
        </div>

        <div className="flex items-center gap-2 w-full md:w-auto">
          <Filter className="w-4 h-4 text-slate-400" />
          <span className="text-xs text-slate-500 dark:text-slate-400 font-medium">Estado:</span>
          <select
            value={filtroEstado}
            onChange={(e) => setFiltroEstado(e.target.value as 'TODOS' | 'CONCILIADO' | 'DESCUADRADO')}
            className="bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-1.5 text-xs text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500"
          >
            <option value="TODOS">Todos</option>
            <option value="CONCILIADO">Conciliado (Sin descuadres)</option>
            <option value="DESCUADRADO">Descuadrado</option>
          </select>
        </div>
      </div>

      {/* History Table */}
      <div className="rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 overflow-hidden shadow-sm shadow-slate-200/50 dark:shadow-none">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 dark:bg-slate-950 text-slate-500 dark:text-slate-400 uppercase tracking-wider border-b border-slate-200 dark:border-slate-800">
              <tr>
                <th className="p-4">ID / Registro</th>
                <th className="p-4">Banco / Cuenta</th>
                <th className="p-4">Período</th>
                <th className="p-4">Saldo Extracto</th>
                <th className="p-4">Saldo Libros</th>
                <th className="p-4">Diferencia</th>
                <th className="p-4">Estado (Clic para ver)</th>
                <th className="p-4 text-right">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 dark:divide-slate-800/60 text-slate-700 dark:text-slate-300 font-medium">
              {filteredItems.length === 0 ? (
                <tr>
                  <td colSpan={8} className="p-8 text-center text-slate-500">
                    No se encontraron registros de conciliación con los filtros aplicados.
                  </td>
                </tr>
              ) : (
                filteredItems.map((item) => (
                  <tr key={item.id} className="hover:bg-slate-50 dark:hover:bg-slate-800/40 transition-colors">
                    <td className="p-4">
                      <span className="font-mono text-cyan-600 dark:text-cyan-400 font-bold">{item.id}</span>
                      <p className="text-[10px] text-slate-400 flex items-center gap-1 mt-0.5 font-medium">
                        <Calendar className="w-3 h-3" />
                        {item.fechaCreacion}
                      </p>
                    </td>
                    <td className="p-4">
                      <div className="flex items-center gap-2">
                        <Building2 className="w-4 h-4 text-slate-400 shrink-0" />
                        <div>
                          <p className="text-slate-900 dark:text-slate-100 font-bold">{item.nombreBanco}</p>
                          <p className="text-[11px] text-slate-500 dark:text-slate-400 font-mono">{item.numeroCuenta}</p>
                        </div>
                      </div>
                    </td>
                    <td className="p-4">
                      <p className="font-semibold text-slate-800 dark:text-slate-200">{item.periodo}</p>
                      <p className="text-[11px] text-slate-500 dark:text-slate-400">Corte: {item.fechaCorte}</p>
                    </td>
                    <td className="p-4 font-mono">{formatCurrency(item.saldoExtracto)}</td>
                    <td className="p-4 font-mono">{formatCurrency(item.saldoLibros)}</td>
                    <td className="p-4 font-mono">
                      {Math.abs(item.diferencia) < 0.01 ? (
                        <span className="text-slate-400">$0</span>
                      ) : (
                        <span className="text-amber-600 dark:text-amber-400 font-bold">{formatCurrency(item.diferencia)}</span>
                      )}
                    </td>
                    <td className="p-4">
                      {item.estado === 'CONCILIADO' ? (
                        <button
                          type="button"
                          onClick={() => setSelectedItem(item)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[10px] font-bold bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-500/20 hover:bg-emerald-500/20 transition-colors cursor-pointer"
                        >
                          <CheckCircle2 className="w-3 h-3" />
                          Conciliado
                        </button>
                      ) : (
                        <button
                          type="button"
                          onClick={() => setSelectedItem(item)}
                          className="inline-flex items-center gap-1 px-2.5 py-1 rounded-full text-[10px] font-bold bg-amber-500/10 text-amber-700 dark:text-amber-400 border border-amber-500/20 hover:bg-amber-500/20 transition-colors cursor-pointer"
                        >
                          <AlertTriangle className="w-3 h-3" />
                          Descuadrado
                        </button>
                      )}
                    </td>
                    <td className="p-4 text-right flex items-center justify-end gap-2">
                      <button
                        type="button"
                        onClick={() => setSelectedItem(item)}
                        className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-cyan-500/10 hover:bg-cyan-500/20 text-cyan-700 dark:text-cyan-400 border border-cyan-500/20 text-xs font-bold transition-colors cursor-pointer"
                        title="Auditar Descuadre"
                      >
                        <Eye className="w-3.5 h-3.5" />
                        <span>Ver Auditoría</span>
                      </button>
                      <button
                        type="button"
                        onClick={() => descargarExcelHistorico(item.id, item.archivoExcelNombre)}                        className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 text-xs font-bold transition-colors cursor-pointer"
                      >
                        <Download className="w-3.5 h-3.5" />
                        <span>Excel</span>
                      </button>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
