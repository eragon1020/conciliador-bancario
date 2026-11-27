import axios from 'axios';
import type {
  Banco,
  ConciliacionItem,
  CuentaBancaria,
  DashboardStats,
  DetalleConciliacion,
} from '../types';

const RAW_API_URL = (import.meta.env.VITE_API_URL as string | undefined)?.trim();

const resolveBaseUrl = (): string => {
  if (!RAW_API_URL) return '/api';
  const origin = RAW_API_URL.startsWith('http')
    ? RAW_API_URL
    : `https://${RAW_API_URL}`;
  return `${origin.replace(/\/$/, '')}/api`;
};

const API_BASE = resolveBaseUrl();

const BANCOS_POR_DEFECTO: Banco[] = [
  { id: 'bancolombia', codigo: 'bancolombia', nombre: 'Bancolombia' },
  { id: 'colpatria', codigo: 'colpatria', nombre: 'Scotiabank Colpatria' },
  { id: 'davivienda', codigo: 'davivienda', nombre: 'Davivienda' },
  { id: 'occidente', codigo: 'occidente', nombre: 'Banco de Occidente' },
];

export const getBancos = async (): Promise<Banco[]> => {
  try {
    const response = await axios.get(`${API_BASE}/bancos`);
    const lista: string[] = response.data.bancos || [];
    if (lista.length === 0) return BANCOS_POR_DEFECTO;
    return lista.map((b) => ({
      id: b,
      codigo: b,
      nombre: b.charAt(0).toUpperCase() + b.slice(1),
    }));
  } catch {
    return BANCOS_POR_DEFECTO;
  }
};

export interface ConciliarParams {
  banco: string;
  nombreBanco: string;
  numeroCuenta: string;
  tipoCuenta: string;
  fechaCorte: string;
  periodo: string;
  saldoExtracto: number;
  saldoLibros: number;
  archivoBanco: File;
  archivoContabilidad: File;
}

export const enviarConciliacion = async (params: ConciliarParams): Promise<Blob> => {
  const formData = new FormData();
  formData.append('banco', params.banco);
  formData.append('nombre_banco', params.nombreBanco);
  formData.append('numero_cuenta', params.numeroCuenta);
  formData.append('tipo_cuenta', params.tipoCuenta);
  formData.append('fecha_corte', params.fechaCorte);
  formData.append('periodo', params.periodo);
  formData.append('saldo_extracto', params.saldoExtracto.toString());
  formData.append('saldo_libros', params.saldoLibros.toString());
  formData.append('archivo_banco', params.archivoBanco);
  formData.append('archivo_contabilidad', params.archivoContabilidad);

  const response = await axios.post(`${API_BASE}/conciliar`, formData, {
    responseType: 'blob',
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
};

// Cuentas guardadas en la base de datos
export const getCuentasGuardadas = async (): Promise<CuentaBancaria[]> => {
  try {
    const res = await axios.get(`${API_BASE}/cuentas`);
    if (Array.isArray(res.data)) {
      localStorage.setItem('cuentas_bancarias', JSON.stringify(res.data));
      return res.data;
    }
  } catch {
    // Sin conexión: se usa la última copia en caché, si existe.
  }
  const data = localStorage.getItem('cuentas_bancarias');
  return data ? (JSON.parse(data) as CuentaBancaria[]) : [];
};

export const saveCuentaBancaria = async (
  cuenta: Omit<CuentaBancaria, 'id'>
): Promise<CuentaBancaria> => {
  const res = await axios.post(`${API_BASE}/cuentas`, {
    banco_codigo: cuenta.bancoId,
    nombre_banco: cuenta.nombreBanco,
    numero_cuenta: cuenta.numeroCuenta,
    tipo_cuenta: cuenta.tipoCuenta,
    titular: cuenta.titular,
  });

  const guardadas = await getCuentasGuardadas();
  localStorage.setItem('cuentas_bancarias', JSON.stringify([res.data, ...guardadas]));
  return res.data;
};

// Historial de conciliaciones
export const getHistorialConciliaciones = async (): Promise<ConciliacionItem[]> => {
  try {
    const res = await axios.get(`${API_BASE}/conciliaciones`);
    if (Array.isArray(res.data)) {
      localStorage.setItem('historial_conciliaciones', JSON.stringify(res.data));
      return res.data;
    }
  } catch {
    // Sin conexión: se usa la última copia en caché, si existe.
  }
  const data = localStorage.getItem('historial_conciliaciones');
  return data ? (JSON.parse(data) as ConciliacionItem[]) : [];
};

export const getDashboardStats = async (): Promise<DashboardStats | null> => {
  try {
    const res = await axios.get(`${API_BASE}/estadisticas`);
    return res.data as DashboardStats;
  } catch {
    return null;
  }
};

export const getDetalleConciliacion = async (
  id: string
): Promise<DetalleConciliacion> => {
  const res = await axios.get(`${API_BASE}/conciliaciones/${id}/detalle`);
  return res.data as DetalleConciliacion;
};

export const descargarExcelHistorico = async (
  id: string,
  nombreArchivo?: string
): Promise<void> => {
  try {
    const response = await axios.get(`${API_BASE}/conciliaciones/${id}/descargar`, {
      responseType: 'blob',
    });

    const url = window.URL.createObjectURL(response.data);
    const link = document.createElement('a');
    link.href = url;
    link.download = nombreArchivo || `conciliacion_${id}.xlsx`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    window.URL.revokeObjectURL(url);
  } catch {
    alert('No se pudo descargar el archivo Excel. Verifica la conexión con el servidor.');
  }
};
