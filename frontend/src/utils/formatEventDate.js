function formatYyyymmdd(value) {
  if (!value || value.length !== 8) return ''
  return `${value.slice(0, 4)}.${value.slice(4, 6)}.${value.slice(6, 8)}`
}

export function formatEventDates(startDate, endDate) {
  const start = formatYyyymmdd(startDate)
  const end = formatYyyymmdd(endDate)
  if (start && end && start !== end) return `${start} ~ ${end}`
  return start || end || ''
}
