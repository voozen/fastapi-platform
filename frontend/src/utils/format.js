export function formatPrice(value) {
  const amount = Number(value);
  return `${amount.toFixed(2)} zł`;
}

export function lineTotal(unitPrice, quantity) {
  return Number(unitPrice) * quantity;
}
