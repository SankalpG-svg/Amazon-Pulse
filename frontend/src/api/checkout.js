import { apiFetch } from './client.js';

export function placeOrder({ userId, items, deliveryPincode }) {
  return apiFetch('/api/v1/checkout/place-order', {
    method: 'POST',
    body: JSON.stringify({
      user_id: userId,
      items: items.map((i) => ({
        sku: i.sku,
        name: i.name,
        price: i.price,
        quantity: i.qty,
      })),
      delivery_pincode: deliveryPincode,
    }),
  });
}
