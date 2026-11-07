// "arabic_letter" -> "arabic letter"
export function humanize(value: string): string {
  return value.replace(/_/g, ' ')
}