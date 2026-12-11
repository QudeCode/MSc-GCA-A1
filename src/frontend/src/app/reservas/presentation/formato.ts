/** La fecha en formato AAAA-MM-DD, según el calendario local del navegador. */
export function fechaIso(fecha: Date): string {
  const anio = fecha.getFullYear();
  const mes = String(fecha.getMonth() + 1).padStart(2, '0');
  const dia = String(fecha.getDate()).padStart(2, '0');
  return `${anio}-${mes}-${dia}`;
}

export function sumarDias(fecha: Date, dias: number): Date {
  const resultado = new Date(fecha);
  resultado.setDate(resultado.getDate() + dias);
  return resultado;
}

/** "2026-12-15" → "2026-12". */
export function mesDe(fecha: string): string {
  return fecha.slice(0, 7);
}

/** "2026-12" + 1 → "2027-01". */
export function sumarMeses(mes: string, meses: number): string {
  const [anio, numero] = mes.split('-').map(Number);
  const resultado = new Date(anio, numero - 1 + meses, 1);
  return `${resultado.getFullYear()}-${String(resultado.getMonth() + 1).padStart(2, '0')}`;
}

const FECHA_LEGIBLE = new Intl.DateTimeFormat('es-ES', {
  weekday: 'short',
  day: 'numeric',
  month: 'short',
  year: 'numeric',
});

/** "2026-12-15" → "mar, 15 dic 2026". */
export function fechaLegible(fecha: string): string {
  const [anio, mes, dia] = fecha.split('-').map(Number);
  return FECHA_LEGIBLE.format(new Date(anio, mes - 1, dia));
}

/** "10:00–12:00" en una reserva de sala, "Día completo" en las demás. */
export function horasDe(reserva: { hora_inicio: string | null; hora_fin: string | null }): string {
  if (reserva.hora_inicio && reserva.hora_fin) {
    return `${horaCorta(reserva.hora_inicio)}–${horaCorta(reserva.hora_fin)}`;
  }
  return 'Día completo';
}

/** "08:00:00" → "08:00". */
export function horaCorta(hora: string): string {
  return hora.slice(0, 5);
}

/** "08:00" para la hora 8. */
export function horaEnPunto(hora: number): string {
  return `${String(hora).padStart(2, '0')}:00`;
}
