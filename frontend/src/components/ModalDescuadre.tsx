import React, { useEffect, useState } from 'react';
import { X, AlertTriangle, CheckCircle2, Calculator, Sparkles, Download, Loader2 } from 'lucide-react';
import type { ConciliacionItem, DetalleConciliacion } from '../types';
import { descargarExcelHistorico, getDetalleConciliacion } from '../services/api';

interface ModalDescuadreProps {
  item: ConciliacionItem | null;
  onClose: () => void;
}

const REGLA_LABEL: Record<number, string> = {
  1: 'Regla 1: Consignaciones y ND pendientes en libros',
  2: 'Regla 2: Giros y NC pendientes en libros',
  3: 'Regla 3: Cheques pendientes de cobro en extracto',
  4: 'Regla 4: Notas débito no registradas en extracto',
};

export const ModalDescuadre: React.FC<ModalDescuadreProps> = ({ item, onClose }) => {
  const [detalle, setDetalle] = useState<DetalleConciliacion | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const itemId = item?.id;

  useEffect(() => {
    if (!itemId) {
      setDetalle(null);
      return;
    }
    let activo = true;
    setLoading(true);
    setError(null);
    getDetalleConciliacion(itemId)
      .then((data) => {
        if (activo) setDetalle(data);
      })
      .catch(() => {
        if (activo) setError('No se pudo cargar el detalle de la conciliación.');
      })
      .finally(() => {
        if (activo) setLoading(false);
      });
    return () => {
      activo = false;
    };
  }, [itemId]);

  if (!item) return null;

  const formatCurrency = (val: number) =>
    new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', maximumFractionDigits: 0 }).format(val);

  const esConciliado = item.estado === 'CONCILIADO';
  const absDiferencia = Math.abs(detalle?.formula.diferencia ?? item.diferencia);
  const formula = detalle?.formula;

  return (
    <div className="fixed inset-0 z-50 bg-slate-950/60 backdrop-blur-sm flex items-center justify-center p-4 animate-in fade-in duration-200">
      <div className="bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-2xl max-w-2xl w-full p-6 space-y-6 shadow-2xl relative overflow-hidden text-slate-900 dark:text-slate-100 max-h-[90vh] overflow-y-auto">
        {/* Header */}
        <div className="flex items-start justify-between">
          <div className="flex items-center gap-3">
            <div
              className={`p-3 rounded-xl ${
                esConciliado
                  ? 'bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20'
                  : 'bg-amber-500/10 text-amber-600 dark:text-amber-400 border border-amber-500/20'
              }`}
            >
              {esConciliado ? <CheckCircle2 className="w-6 h-6" /> : <AlertTriangle className="w-6 h-6" />}
            </div>
            <div>
              <h2 className="text-lg font-bold text-slate-900 dark:text-slate-100">
                Auditoría de Conciliación - {item.nombreBanco}
              </h2>
              <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">
                Cuenta {item.numeroCuenta} ({item.tipoCuenta}) • Período: {item.periodo}
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="p-1.5 rounded-lg text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors cursor-pointer"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Highlight Banner */}
        <div
          className={`p-4 rounded-xl border flex items-center justify-between ${
            esConciliado
              ? 'bg-emerald-50 dark:bg-emerald-950/30 border-emerald-200 dark:border-emerald-500/30 text-emerald-700 dark:text-emerald-300'
              : 'bg-amber-50 dark:bg-amber-950/30 border-amber-200 dark:border-amber-500/30 text-amber-800 dark:text-amber-300'
          }`}
        >
          <div className="space-y-0.5">
            <p className="text-xs font-bold uppercase tracking-wider">Estado de la Conciliación</p>
            <p className="text-sm font-bold">
              {esConciliado ? 'Conciliación Perfecta ($0 de descuadre)' : `Descuadrado por ${formatCurrency(absDiferencia)}`}
            </p>
          </div>
          <span className="text-xs font-mono font-bold px-3 py-1 rounded-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 shadow-sm">
            ID: {item.id}
          </span>
        </div>

        {loading && (
          <div className="flex items-center gap-2 text-xs text-slate-500">
            <Loader2 className="w-4 h-4 animate-spin" />
            <span>Cargando detalle real desde el servidor...</span>
          </div>
        )}

        {error && (
          <div className="p-3 rounded-xl bg-rose-50 dark:bg-rose-500/10 border border-rose-200 dark:border-rose-500/20 text-rose-700 dark:text-rose-400 text-xs">
            {error}
          </div>
        )}

        {/* Step-by-Step Conciliation Formula Breakdown */}
        <div className="space-y-3">
          <h3 className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider flex items-center gap-1.5">
            <Calculator className="w-4 h-4 text-cyan-600 dark:text-cyan-400" />
            <span>Desglose de la Fórmula de Conciliación</span>
          </h3>

          <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-950/80 border border-slate-200 dark:border-slate-800 space-y-2 text-xs font-mono">
            <div className="flex justify-between py-1 border-b border-slate-200 dark:border-slate-800/60">
              <span className="text-slate-700 dark:text-slate-300 font-medium">Saldo Según Extracto Bancario:</span>
              <span className="font-bold text-slate-900 dark:text-slate-100">
                {formatCurrency(formula?.saldo_extracto ?? item.saldoExtracto)}
              </span>
            </div>
            <div className="flex justify-between py-1 text-slate-600 dark:text-slate-400">
              <span>(+) Regla 1: Consignaciones y ND pendientes en libros</span>
              <span className="text-emerald-600 dark:text-emerald-400 font-bold">
                + {formatCurrency(formula?.regla1_consignaciones ?? 0)}
              </span>
            </div>
            <div className="flex justify-between py-1 text-slate-600 dark:text-slate-400">
              <span>(-) Regla 2: Giros y NC pendientes en libros</span>
              <span className="text-amber-600 dark:text-amber-400 font-bold">
                - {formatCurrency(formula?.regla2_giros ?? 0)}
              </span>
            </div>
            <div className="flex justify-between py-1 text-slate-600 dark:text-slate-400">
              <span>(+) Regla 3: Cheques pendientes de cobro en extracto</span>
              <span className="text-emerald-600 dark:text-emerald-400 font-bold">
                + {formatCurrency(formula?.regla3_cheques ?? 0)}
              </span>
            </div>
            <div className="flex justify-between py-1 text-slate-600 dark:text-slate-400 border-b border-slate-200 dark:border-slate-800/60 pb-2">
              <span>(-) Regla 4: Notas débito no registradas en extracto</span>
              <span className="text-rose-600 dark:text-rose-400 font-bold">
                - {formatCurrency(formula?.regla4_notas_debito ?? 0)}
              </span>
            </div>

            <div className="flex justify-between py-1 font-bold text-cyan-700 dark:text-cyan-300">
              <span>(=) Saldo Según Libros Calculado:</span>
              <span>{formatCurrency(formula?.saldo_libros_calculado ?? item.saldoCalculado)}</span>
            </div>
            <div className="flex justify-between py-1 font-bold text-slate-800 dark:text-slate-300">
              <span>(-) Saldo Según Libros Declarado:</span>
              <span>{formatCurrency(formula?.saldo_libros_declarado ?? item.saldoLibros)}</span>
            </div>

            <div
              className={`flex justify-between py-2 border-t-2 text-sm font-bold ${
                esConciliado
                  ? 'border-emerald-500/50 text-emerald-600 dark:text-emerald-400'
                  : 'border-amber-500/50 text-amber-600 dark:text-amber-400'
              }`}
            >
              <span>Diferencia / Descuadre Detectado:</span>
              <span>{formatCurrency(formula?.diferencia ?? item.diferencia)}</span>
            </div>
          </div>
        </div>

        {/* Diagnostic Assistant Cause Analysis */}
        {!esConciliado && detalle && (
          <div className="p-4 rounded-xl bg-cyan-50 dark:bg-cyan-950/30 border border-cyan-200 dark:border-cyan-500/30 space-y-2">
            <div className="flex items-center gap-2 text-xs font-bold text-cyan-700 dark:text-cyan-400">
              <Sparkles className="w-4 h-4 text-orange-500" />
              <span>Diagnóstico Automático de Causas del Descuadre</span>
            </div>

            {detalle.posibles_causas.length > 0 ? (
              <div className="space-y-1.5">
                <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed font-medium">
                  Se encontraron partidas cuyo valor coincide exactamente con el descuadre de{' '}
                  <strong className="text-amber-600 dark:text-amber-400">{formatCurrency(absDiferencia)}</strong>:
                </p>
                {detalle.posibles_causas.map((causa) => (
                  <div
                    key={`${causa.regla}-${causa.partida.id}`}
                    className="p-2.5 rounded-lg bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-[11px] font-mono text-slate-800 dark:text-slate-300 flex items-center justify-between gap-2 shadow-sm"
                  >
                    <span className="truncate">
                      {REGLA_LABEL[causa.regla]} — {causa.partida.descripcion}
                    </span>
                    <span className="font-bold text-amber-600 dark:text-amber-400 shrink-0">
                      {formatCurrency(causa.partida.valor)}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-xs text-slate-700 dark:text-slate-300 leading-relaxed font-medium">
                No se encontró una partida individual que coincida exactamente con el descuadre. Revisa los
                cruces con diferencia o registra un ajuste contable.
              </p>
            )}

            <p className="text-[11px] text-slate-500 dark:text-slate-400">
              Partidas pendientes registradas: {detalle.partidas.length}
            </p>
          </div>
        )}

        {/* Footer Actions */}
        <div className="flex items-center justify-between pt-2 border-t border-slate-200 dark:border-slate-800">
          <p className="text-[11px] text-slate-500 font-medium">
            Datos obtenidos en tiempo real desde la API Django.
          </p>
          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={() => descargarExcelHistorico(item.id, item.archivoExcelNombre)}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-xs font-bold transition-colors cursor-pointer"
            >
              <Download className="w-4 h-4" />
              <span>Descargar Excel</span>
            </button>
            <button
              type="button"
              onClick={onClose}
              className="px-4 py-2 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-200 text-xs font-bold transition-colors cursor-pointer"
            >
              Cerrar Ventana
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};
