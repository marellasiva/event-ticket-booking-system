export const currencyInr = new Intl.NumberFormat('en-IN', {
  style: 'currency',
  currency: 'INR',
});

export const dateTimeIn = new Intl.DateTimeFormat('en-IN', {
  dateStyle: 'medium',
  timeStyle: 'short',
});

export function formatInr(value) {
  return currencyInr.format(Number(value));
}

export function formatEventDate(value) {
  return dateTimeIn.format(new Date(value));
}
