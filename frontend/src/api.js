// All backend calls go through here. In dev, Vite proxies /api to the FastAPI server.
const BASE = import.meta.env.VITE_API_URL ?? '/api'
const TOKEN_KEY = 'double-double-access-token'
export const SESSION_EXPIRED_EVENT = 'double-double-session-expired'

export class ApiError extends Error {
  constructor(message, status) {
    super(message)
    this.status = status
  }
}

// FastAPI sends {detail: "text"} for HTTPException and {detail: [{loc, msg}]} for 422.
function detailMessage(body, fallback) {
  const d = body?.detail
  if (typeof d === 'string') return d
  if (Array.isArray(d)) return d.map((e) => e.msg).join('. ')
  return fallback
}

async function request(path, options) {
  let res
  const token = getAccessToken()
  try {
    res = await fetch(`${BASE}${path}`, {
      headers: {
        'Content-Type': 'application/json',
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
      },
      ...options,
    })
  } catch {
    throw new ApiError('Cannot reach the server. Is the backend running?', 0)
  }
  const body = await res.json().catch(() => null)
  if (res.status === 401 && body?.detail === 'Invalid or expired access token') {
    expireAccessToken(token)
  }
  if (res.status >= 500) throw new ApiError('The server hit an error and could not save that. Try again later.', res.status)
  if (!res.ok) throw new ApiError(detailMessage(body, `Request failed (${res.status})`), res.status)
  return body
}

export const getRestaurants = () => request('/restaurants')
export const getRestaurant = (id) => request(`/restaurants/${id}`)
export const getMenu = (id) => request(`/restaurants/${id}/menu`)
export const createRestaurant = (data) =>
  request('/restaurants', { method: 'POST', body: JSON.stringify(data) })
// Every service-level error here, validation included, comes back as 404 with a readable detail. Show it as is.
// Returns the full updated restaurant.
export const updateRestaurant = (id, data) =>
  request(`/restaurants/update/${id}`, { method: 'PUT', body: JSON.stringify(data) })
export const createMenuItem = (id, data) =>
  request(`/restaurants/${id}/menu`, { method: 'POST', body: JSON.stringify(data) })
// The PUT response holds only the fields that were sent, so callers should refetch the menu.
export const updateMenuItem = (id, itemId, data) =>
  request(`/restaurants/${id}/menu/${itemId}`, { method: 'PUT', body: JSON.stringify(data) })
export const deleteMenuItem = (id, itemId) =>
  request(`/restaurants/${id}/menu/${itemId}`, { method: 'DELETE' })
export const registerUser = (data) =>
  request('/users', { method: 'POST', body: JSON.stringify(data) })
export const loginUser = (data) =>
  request('/login', { method: 'POST', body: JSON.stringify(data) })
export const getUser = (id) => request(`/users/${id}`)
export const getUsers = () => request('/users')
export const updateUser = (id, data) =>
  request(`/users/${id}`, { method: 'PUT', body: JSON.stringify(data) })
// Deactivates the signed-in user's own account. Only an admin can reactivate it.
export const deactivateUser = (id) => request(`/users/${id}/deactivate`, { method: 'PUT' })
// Admin only. Changes any user's details, role or active status.
export const adminUpdateUser = (id, data) =>
  request(`/admin/users/${id}`, { method: 'PUT', body: JSON.stringify(data) })
// Admin only. ownerId null removes the owner; otherwise that owner replaces the current one.
export const assignRestaurantOwner = (restaurantId, ownerId) =>
  request(`/admin/restaurants/${restaurantId}/owner`, { method: 'PUT', body: JSON.stringify({ owner_id: ownerId }) })
// Every restaurant a user owns: restaurant_id first, then restaurant_ids.
export const ownedRestaurantIds = (user) =>
  [...new Set([user?.restaurant_id, ...(user?.restaurant_ids ?? [])].filter((id) => id != null))]
// Cart and checkout. The cart holds only ids and quantities; names and prices come from the menu.
export const getCart = (userId) => request(`/users/${userId}/cart`)
export const addCartItem = (userId, data) =>
  request(`/users/${userId}/cart/items`, { method: 'POST', body: JSON.stringify(data) })
// quantity is a query parameter on this endpoint, not a JSON body.
export const updateCartItem = (userId, itemId, quantity) =>
  request(`/users/${userId}/cart/items/${itemId}?quantity=${quantity}`, { method: 'PUT' })
export const removeCartItem = (userId, itemId) =>
  request(`/users/${userId}/cart/items/${itemId}`, { method: 'DELETE' })
export const clearServerCart = (userId) => request(`/users/${userId}/cart`, { method: 'DELETE' })
export const checkout = (userId) => request(`/users/${userId}/orders/checkout`, { method: 'POST' })
export const getOrders = (userId) => request(`/users/${userId}/orders`)
export const getOrder = (userId, orderId) => request(`/users/${userId}/orders/${orderId}`)
export const getVisibleOrders = () => request('/orders')
export const getRestaurantOrders = (restaurantId) => request(`/restaurants/${restaurantId}/orders`)
const reportQuery = (restaurantId) => (restaurantId ? `?restaurant_id=${restaurantId}` : '')
export const getRevenueReport = (restaurantId) => request(`/reports/revenue${reportQuery(restaurantId)}`)
export const getPopularItemsReport = (restaurantId) => request(`/reports/popular-items${reportQuery(restaurantId)}`)
export const getOrderStatusReport = (restaurantId) => request(`/reports/order-status${reportQuery(restaurantId)}`)
export const ORDER_STATUS = {
  pending: 'Pending', in_progress: 'Preparing', delivery_pending: 'Ready for delivery',
  delivering: 'Out for delivery', delivered: 'Delivered', cancelled: 'Cancelled',
}
export const ORDER_STEPS = ['pending', 'in_progress', 'delivery_pending', 'delivering', 'delivered']
// Where an admin can move an order next (mirrors OrderService). Only a driver can pick an order up (delivering).
export const ADMIN_NEXT_STATUS = {
  pending: ['in_progress', 'cancelled'],
  in_progress: ['delivery_pending', 'cancelled'],
  delivery_pending: ['cancelled'],
  delivering: ['delivered'],
}
export const adminUpdateOrderStatus = (orderId, status) =>
  request(`/admin/orders/${orderId}/status`, { method: 'PUT', body: JSON.stringify({ status }) })
export const RESTAURANT_NEXT_STATUS = {
  pending: ['in_progress', 'cancelled'],
  in_progress: ['delivery_pending', 'cancelled'],
  delivery_pending: ['cancelled'],
}
export const updateRestaurantOrderStatus = (restaurantId, orderId, status) =>
  request(`/restaurants/${restaurantId}/orders/${orderId}/status`, { method: 'PUT', body: JSON.stringify({ status }) })
export const cancelOrder = (userId, orderId) =>
  request(`/users/${userId}/orders/${orderId}/cancel`, { method: 'PUT' })
export const orderStatusLabel = (status) => ORDER_STATUS[status] ?? status
export const isOrderActive = (order) => !['delivered', 'cancelled'].includes(order.status)
export const formatOrderTime = (iso) =>
  new Date(iso).toLocaleString('en-CA', { year: 'numeric', month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })
export const orderItemSummary = (order) => order.items.map((i) => `${i.quantity} x ${i.name}`).join(', ')
export const getAccessToken = () => localStorage.getItem(TOKEN_KEY)
export const saveAccessToken = (token) => localStorage.setItem(TOKEN_KEY, token)
export const clearAccessToken = () => localStorage.removeItem(TOKEN_KEY)

export function expireAccessToken(token) {
  if (!token || getAccessToken() !== token) return
  clearAccessToken()
  window.dispatchEvent(new Event(SESSION_EXPIRED_EVENT))
}

export function getAuthenticatedUserId() {
  const token = getAccessToken()
  if (!token) return null
  try {
    const encodedPayload = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    const payload = JSON.parse(atob(encodedPayload.padEnd(Math.ceil(encodedPayload.length / 4) * 4, '=')))
    const id = Number(payload.sub)
    return Number.isInteger(id) && id > 0 ? id : null
  } catch {
    return null
  }
}

export const MENU_CATEGORIES = [
  'Starters', 'Pizza', 'Pasta', 'Mains', 'Vegetarian', 'Dim Sum', 'Rolls', 'Nigiri',
  'Burgers', 'Sides', 'Bread', 'Tacos', 'Burritos', 'Dessert', 'Drinks',
]

const money = new Intl.NumberFormat('en-CA', { style: 'currency', currency: 'CAD' })
export const formatPrice = (n) => money.format(n)

// The backend default of 0 means nobody has rated the restaurant. rating is a number (older data used strings).
export const hasRating = (r) => r != null && r !== '' && Number(r) > 0
export const formatRating = (r) => (hasRating(r) ? `${Number(r).toFixed(1)} of 5` : 'Not rated yet')
export const reorderMenu = (id, itemIds) =>
  request(`/restaurants/${id}/menu/reorder`, { method: 'PUT', body: JSON.stringify({ item_ids: itemIds }) })

// Driver deliveries. The backend never returns customer details or order contents here.
export const getDeliveries = (userId) => request(`/users/${userId}/deliveries`)
export const getDeliveryHistory = (userId) => request(`/users/${userId}/deliveries/history`)
export const acceptDelivery = (userId, orderId) =>
  request(`/users/${userId}/deliveries/${orderId}/accept`, { method: 'POST' })
export const completeDelivery = (userId, orderId) =>
  request(`/users/${userId}/deliveries/${orderId}/complete`, { method: 'POST' })