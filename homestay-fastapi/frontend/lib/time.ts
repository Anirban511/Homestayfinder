// SQLite returns timestamps without a zone. They are UTC, so say so before
// parsing, or the browser reads them as local time.
export function formatTime(value?: string | null): string {
  if (!value) return "";
  const hasZone = /(Z|[+-]\d\d:?\d\d)$/.test(value);
  return new Date(hasZone ? value : `${value}Z`).toLocaleString();
}
