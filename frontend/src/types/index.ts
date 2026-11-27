export interface Banco {
  id: string;
  nombre: string;
  codigo: string;
  logoUrl?: string;
}

export interface CuentaBancaria {
  id: string;
  bancoId: string;
  nombreBanco: string;
  numeroCuenta: string;
  tipoCuenta: 'Ahorros' | 'Corriente';
  titular: string;
}

export interface MovimientoPartida {
  fecha: string;
  descripcion: string;
  documento?: string;
  valor: number;
  naturaleza: 'D' | 'C';
}

export interface ClasificacionPartidas {
  consignaciones_pendientes: {
    partidas: MovimientoPartida[];
    total: number;
  };
  giros_pendientes: {
    partidas: MovimientoPartida[];
    total: number;
  };
  cheques_pendientes: {
    partidas: MovimientoPartida[];
    total: number;
  };
  notas_debito_pendientes: {
    partidas: MovimientoPartida[];
    total: number;
  };
}

export interface ConciliacionItem {
  id: string;
  cuentaId?: string;
  banco: string;
  nombreBanco: string;
  numeroCuenta: string;
  tipoCuenta: string;
  fechaCorte: string;
  periodo: string;
  saldoExtracto: number;
  saldoLibros: number;
  saldoCalculado: number;
  diferencia: number;
  estado: 'CONCILIADO' | 'DESCUADRADO';
  fechaCreacion: string;
  partidasPendientesCount: number;
  archivoExcelNombre: string;
}

export interface DashboardStats {
  totalConciliaciones: number;
  conciliadosExitosos: number;
  descuadradosCount: number;
  volumenProcesado: number;
  partidasPorRegla: {
    regla1: number;
    regla2: number;
    regla3: number;
    regla4: number;
  };
  volumenPorBanco: Array<{ name: string; value: number }>;
}

export interface PartidaDetalle {
  id: number;
  regla: number;
  fecha: string | null;
  descripcion: string;
  valor: number;
  naturaleza: 'D' | 'C';
  estado: string;
}

export interface PosibleCausa {
  regla: number;
  coincidencia_exacta: boolean;
  partida: PartidaDetalle;
}

export interface DetalleFormula {
  saldo_extracto: number;
  regla1_consignaciones: number;
  regla2_giros: number;
  regla3_cheques: number;
  regla4_notas_debito: number;
  saldo_libros_calculado: number;
  saldo_libros_declarado: number;
  diferencia: number;
}

export interface DetalleConciliacion {
  conciliacion_id: string;
  banco: string;
  numero_cuenta: string;
  fecha_corte: string;
  periodo: string;
  estado: 'CONCILIADO' | 'DESCUADRADO';
  formula: DetalleFormula;
  posibles_causas: PosibleCausa[];
  partidas: PartidaDetalle[];
}
