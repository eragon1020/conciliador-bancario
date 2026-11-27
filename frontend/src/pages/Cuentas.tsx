import React, { useEffect, useState } from 'react';
import { Plus, User, CheckCircle2 } from 'lucide-react';
import { getBancos, getCuentasGuardadas, saveCuentaBancaria } from '../services/api';
import type { Banco, CuentaBancaria } from '../types';

export const Cuentas: React.FC = () => {
  const [bancos, setBancos] = useState<Banco[]>([]);
  const [cuentas, setCuentas] = useState<CuentaBancaria[]>([]);

  // Form Modal / Inline
  const [bancoId, setBancoId] = useState('bancolombia');
  const [numeroCuenta, setNumeroCuenta] = useState('');
  const [tipoCuenta, setTipoCuenta] = useState<'Ahorros' | 'Corriente'>('Corriente');
  const [titular, setTitular] = useState('Empresa Principal S.A.S');
  const [savedMsg, setSavedMsg] = useState(false);

  useEffect(() => {
    getBancos().then(setBancos);
    getCuentasGuardadas().then(setCuentas);
  }, []);

  const handleAddCuenta = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!numeroCuenta) return;

    const bObj = bancos.find((b) => b.id === bancoId);
    const nombreBanco = bObj ? bObj.nombre : bancoId;

    try {
      const nueva = await saveCuentaBancaria({
        bancoId,
        nombreBanco,
        numeroCuenta,
        tipoCuenta,
        titular,
      });

      setCuentas([nueva, ...cuentas]);
      setNumeroCuenta('');
      setSavedMsg(true);
      setTimeout(() => setSavedMsg(false), 3000);
    } catch {
      alert('No se pudo guardar la cuenta. Verifica la conexión con el servidor.');
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100 tracking-tight">
          Configuración de Bancos y Cuentas
        </h1>
        <p className="text-sm text-slate-500 dark:text-slate-400 font-medium">
          Registra tus cuentas bancarias para auto-completar los parámetros al conciliar.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Form to Register Account */}
        <div className="lg:col-span-1 p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 space-y-4 shadow-sm shadow-slate-200/50 dark:shadow-none">
          <div className="flex items-center gap-2 text-sm font-bold text-slate-900 dark:text-slate-100">
            <Plus className="w-4 h-4 text-cyan-600 dark:text-cyan-400" />
            <span>Registrar Nueva Cuenta</span>
          </div>

          {savedMsg && (
            <div className="p-3 rounded-xl bg-emerald-50 dark:bg-emerald-500/10 border border-emerald-200 dark:border-emerald-500/20 text-emerald-700 dark:text-emerald-400 text-xs flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              <span className="font-bold">Cuenta guardada correctamente.</span>
            </div>
          )}

          <form onSubmit={handleAddCuenta} className="space-y-4">
            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Banco</label>
              <select
                value={bancoId}
                onChange={(e) => setBancoId(e.target.value)}
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500 font-medium"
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
                placeholder="Ej. 123-456789-00"
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500 font-mono"
              />
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Tipo de Cuenta</label>
              <select
                value={tipoCuenta}
                onChange={(e) => setTipoCuenta(e.target.value as 'Ahorros' | 'Corriente')}
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500 font-medium"
              >
                <option value="Corriente">Corriente</option>
                <option value="Ahorros">Ahorros</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Titular de la Cuenta</label>
              <input
                type="text"
                value={titular}
                onChange={(e) => setTitular(e.target.value)}
                required
                className="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs text-slate-900 dark:text-slate-200 focus:outline-none focus:border-cyan-500 font-medium"
              />
            </div>

            <button
              type="submit"
              className="w-full py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white font-bold text-xs transition-all shadow-lg shadow-cyan-600/20 cursor-pointer"
            >
              Guardar Configuración
            </button>
          </form>
        </div>

        {/* Saved Accounts Cards List */}
        <div className="lg:col-span-2 space-y-4">
          <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">Cuentas Bancarias Registradas</h3>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {cuentas.map((c) => (
              <div
                key={c.id}
                className="p-5 rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 space-y-3 relative overflow-hidden group hover:border-cyan-500/40 transition-colors shadow-sm shadow-slate-200/50 dark:shadow-none"
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs font-bold text-cyan-700 dark:text-cyan-400 bg-cyan-500/10 px-2.5 py-1 rounded-full border border-cyan-500/20">
                    {c.nombreBanco}
                  </span>
                  <span className="text-[11px] text-slate-500 dark:text-slate-400 font-semibold">{c.tipoCuenta}</span>
                </div>

                <div className="space-y-1 pt-1">
                  <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">Número de Cuenta</p>
                  <p className="text-base font-mono font-bold text-slate-900 dark:text-slate-100">{c.numeroCuenta}</p>
                </div>

                <div className="flex items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400 pt-2 border-t border-slate-100 dark:border-slate-800 font-medium">
                  <User className="w-3.5 h-3.5 text-slate-400" />
                  <span>{c.titular}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
