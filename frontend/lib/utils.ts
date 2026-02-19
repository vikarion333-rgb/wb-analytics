export function formatRub(value: number | undefined | null): string {
  if (value == null) return "—";
  return new Intl.NumberFormat("ru-RU", {
    style: "currency",
    currency: "RUB",
    maximumFractionDigits: 0,
  }).format(value);
}

export function formatPct(value: number | undefined | null): string {
  if (value == null) return "—";
  return `${value.toFixed(1)}%`;
}

export function formatNum(value: number | undefined | null): string {
  if (value == null) return "—";
  return new Intl.NumberFormat("ru-RU").format(value);
}
