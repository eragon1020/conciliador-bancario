import React, { useEffect, useState } from 'react';
import {
  Building2,
  Calendar,
  DollarSign,
  Download,
  AlertCircle,
  CheckCircle2,
  Loader2,
  Sparkles,
} from 'lucide-react';
import { Dropzone } from '../components/Dropzone';
import { getBancos, getCuentasGuardadas, enviarConciliacion } from '../services/api';
import type { Banco, CuentaBancaria } from '../types';

export const NuevaConciliacion: React.FC = () => {
  const [bancos, setBancos] = useState<Banco[]>([]);
  const [cuentas, setCuentas] = useState<CuentaBancaria[]>([]);
  const [selectedCuentaId, setSelectedCuentaId] = useState<string>('');

  // Form states
  const [banco, setBanco] = useState<string>('bancolombia');
  const [nombreBanco, setNombreBanco] = useState<string>('Bancolombia');
  const [numeroCuenta, setNumeroCuenta] = useState<string>('254-987123-01');
  const [tipoCuenta, setTipoCuenta] = useState<string>('Corriente');
  const [fechaCorte, setFechaCorte] = useState<string>(
    new Date().toISOString().split('T')[0]
  );
  const [periodo, setPeriodo] = useState<string>('Septiembre 2026');
  const [saldoExtracto, setSaldoExtracto] = useState<string>('150000000');
  const [saldoLibros, setSaldoLibros] = useState<string>('148500000');

  // Files
  const [archivoBanco, setArchivoBanco] = useState<File | null>(null);
  const [archivoContabilidad, setArchivoContabilidad] = useState<File | null>(null);

  // Status
  const [loading, setLoading] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [exito, setExito] = useState<boolean>(false);
  const [downloadBlob, setDownloadBlob] = useState<Blob | null>(null);
  const [lastFilename, setLastFilename] = useState<string>('');

  useEffect(() => {
    getBancos().then(setBancos);
    getCuentasGuardadas().then((guardadas) => {
      setCuentas(guardadas);
      if (guardadas.length > 0) {
        handleSelectCuenta(guardadas[0].id, guardadas);
      }
    });
  }, []);

  const handleSelectCuenta = (id: string, listaCuentas = cuentas) => {
    setSelectedCuentaId(id);
    const found = listaCuentas.find((c) => c.id === id);
    if (found) {
      setBanco(found.bancoId);
      setNombreBanco(found.nombreBanco);
      setNumeroCuenta(found.numeroCuenta);
      setTipoCuenta(found.tipoCuenta);
    }
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg(null);

    if (!archivoBanco || !archivoContabilidad) {
      setErrorMsg('Debes subir tanto el extracto bancario como el auxiliar contable.');
      return;
    }

    setLoading(true);
    setExito(false);

    try {
      const blob = await enviarConciliacion({
        banco,
        nombreBanco,
        numeroCuenta,
        tipoCuenta,
        fechaCorte,
        periodo,
        saldoExtracto: parseFloat(saldoExtracto) || 0,
        saldoLibros: parseFloat(saldoLibros) || 0,
        archivoBanco,
        archivoContabilidad,
      });

      const filename = `conciliacion_${banco}_${fechaCorte}.xlsx`;
      setDownloadBlob(blob);
      setLastFilename(filename);
      setExito(true);
    } catch (err: unknown) {
      const error = err as { response?: { data?: { detail?: string } }; message?: string };
      setErrorMsg(
        error.response?.data?.detail ||
          error.message ||
          'Error al procesar la conciliación. Verifica que el servidor backend esté disponible.'
      );
    } finally {
      setLoading(false);
    }
  };

  const triggerDownload = () => {
    if (!downloadBlob) return;
    const url = window.URL.createObjectURL(downloadBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = lastFilename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Page Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">
          Nueva Conciliación Bancaria
        </h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 font-medium">
          Sube tus archivos Excel y ejecuta el motor automático de cruce por montos.
        </p>
      </div>

      {/* Auto-fill Account Selection */}
      <div className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 space-y-3 shadow-sm shadow-slate-200/50 dark:shadow-none">
        <div className="flex items-center gap-2 text-sm font-bold text-cyan-600 dark:text-cyan-400">
          <Building2 className="w-4.5 h-4.5" />
          <span>Seleccionar Cuenta Guardada (Auto-completado)</span>
        </div>
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
          {cuentas.map((c) => (
            <button
              key={c.id}
              type="button"
              onClick={() => handleSelectCuenta(c.id)}
              className={`p-3 rounded-xl border text-left transition-all cursor-pointer ${
                selectedCuentaId === c.id
                  ? 'bg-cyan-50 dark:bg-cyan-950/40 border-cyan-500 text-slate-900 dark:text-slate-100 shadow-sm'
                  : 'bg-slate-50/50 dark:bg-slate-950/60 border-slate-200 dark:border-slate-800 text-slate-600 dark:text-slate-400 hover:border-slate-300 dark:hover:border-slate-700'
              }`}
            >
              <p className="text-xs font-bold text-slate-900 dark:text-slate-200">{c.nombreBanco}</p>
              <p className="text-xs font-mono text-slate-600 dark:text-slate-400 mt-0.5">{c.numeroCuenta}</p>
              <span className="text-[10px] text-cyan-600 dark:text-cyan-400 font-bold uppercase tracking-wider">{c.tipoCuenta}</span>
            </button>
          ))}
        </div>
      </div>

      {/* Main Form */}
      <form onSubmit={handleSubmit} className="p-6 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 space-y-6 shadow-sm shadow-slate-200/50 dark:shadow-none">
        {errorMsg && (
          <div className="p-4 rounded-xl bg-rose-50 dark:bg-rose-500/10 border border-rose-200 dark:border-rose-500/20 text-rose-700 dark:text-rose-400 text-xs flex items-start gap-3">
            <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
            <div>
              <p className="font-bold">Error en el proceso</p>
              <p>{errorMsg}</p>
            </div>
          </div>
        )}

        {/* Section 1: Bank & Account Specs */}
        <div className="space-y-4">
          <h3 className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
            1. Datos de la Cuenta y Período
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Banco Target</label>
              <select
                value={banco}
                onChange={(e) => {
                  setBanco(e.target.value);
                  const bObj = bancos.find((b) => b.id === e.target.value);
                  if (bObj) setNombreBanco(bObj.nombre);
                }}
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500"
              >
                {bancos.map((b) => (
                  <option key={b.id} value={b.id}>
                    {b.nombre}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Número de Cuenta</label>
              <input
                type="text"
                value={numeroCuenta}
                onChange={(e) => setNumeroCuenta(e.target.value)}
                required
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500 font-mono"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Tipo de Cuenta</label>
              <select
                value={tipoCuenta}
                onChange={(e) => setTipoCuenta(e.target.value)}
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500"
              >
                <option value="Corriente">Corriente</option>
                <option value="Ahorros">Ahorros</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1 flex items-center gap-1">
                <Calendar className="w-3.5 h-3.5 text-cyan-600 dark:text-cyan-400" />
                Fecha de Corte
              </label>
              <input
                type="date"
                value={fechaCorte}
                onChange={(e) => setFechaCorte(e.target.value)}
                required
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Período de Conciliación</label>
              <input
                type="text"
                value={periodo}
                onChange={(e) => setPeriodo(e.target.value)}
                required
                placeholder="Ej. Agosto 2026"
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500"
              />
            </div>
          </div>
        </div>

        {/* Section 2: Cutoff Balances */}
        <div className="space-y-4 pt-4 border-t border-slate-200 dark:border-slate-800">
          <h3 className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
            2. Saldos al Corte
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1 flex items-center gap-1">
                <DollarSign className="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400" />
                Saldo Según Extracto Bancario
              </label>
              <input
                type="number"
                step="any"
                value={saldoExtracto}
                onChange={(e) => setSaldoExtracto(e.target.value)}
                required
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500 font-mono"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1 flex items-center gap-1">
                <DollarSign className="w-3.5 h-3.5 text-cyan-600 dark:text-cyan-400" />
                Saldo Según Libros Contables
              </label>
              <input
                type="number"
                step="any"
                value={saldoLibros}
                onChange={(e) => setSaldoLibros(e.target.value)}
                required
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-sm text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500 font-mono"
              />
            </div>
          </div>
        </div>

        {/* Section 3: File Uploads */}
        <div className="space-y-4 pt-4 border-t border-slate-200 dark:border-slate-800">
          <h3 className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
            3. Archivos Excel de Entrada
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Dropzone
              label="Extracto Bancario (.xlsx)"
              sublabel="Archivo exportado directamente de la sucursal del banco"
              file={archivoBanco}
              onFileSelect={setArchivoBanco}
            />
            <Dropzone
              label="Auxiliar Contable (.xlsx)"
              sublabel="Movimiento del libro auxiliar de bancos de la empresa"
              file={archivoContabilidad}
              onFileSelect={setArchivoContabilidad}
            />
          </div>
        </div>

        {/* Submit Action Button */}
        <div className="pt-4 border-t border-slate-200 dark:border-slate-800 flex items-center justify-between">
          <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">
            El motor ejecutará la coincidencia automática de débitos/créditos.
          </p>

          <button
            type="submit"
            disabled={loading}
            className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-cyan-600 hover:bg-cyan-500 disabled:opacity-50 text-white font-bold text-sm transition-all shadow-lg shadow-cyan-600/20 cursor-pointer"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span>Procesando Cruce...</span>
              </>
            ) : (
              <>
                <Sparkles className="w-4 h-4 text-orange-400" />
                <span>Ejecutar Conciliación</span>
              </>
            )}
          </button>
        </div>
      </form>

      {/* Success Modal / Result Banner */}
      {exito && (
        <div className="p-6 rounded-2xl bg-emerald-50 dark:bg-emerald-950/40 border border-emerald-200 dark:border-emerald-500/30 space-y-4 animate-in fade-in duration-300">
          <div className="flex items-start gap-4">
            <div className="p-3 rounded-xl bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 shrink-0">
              <CheckCircle2 className="w-6 h-6" />
            </div>
            <div>
              <h3 className="text-base font-bold text-slate-900 dark:text-slate-100">¡Conciliación Ejecutada con Éxito!</h3>
              <p className="text-xs text-slate-600 dark:text-slate-300 mt-1 leading-relaxed font-medium">
                El motor ha procesado los movimientos, clasificado las partidas no cruzadas en las 4 reglas
                financieras y generado el informe institucional en Excel.
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 pt-2">
            <button
              type="button"
              onClick={triggerDownload}
              className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-sm transition-all shadow-lg shadow-emerald-600/20 cursor-pointer"
            >
              <Download className="w-4 h-4" />
              <span>Descargar Excel Resultante ({lastFilename})</span>
            </button>
          </div>
        </div>
      )}
    </div>
  );
};
