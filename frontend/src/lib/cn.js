/** cn — tiny className joiner (no runtime dep). */
export function cn(...parts) {
  return parts.filter(Boolean).join(' ')
}
