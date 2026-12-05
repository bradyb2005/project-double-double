import { useState } from 'react'
import {
  ADMIN_NEXT_STATUS, ORDER_STATUS, adminUpdateOrderStatus, formatOrderTime, formatPrice, getRestaurants,
  getVisibleOrders, orderItemSummary, orderStatusLabel,
} from '../../api'
import { useFetch } from '../../useFetch'
import Field from '../../components/Field'
import RequireRole from '../../components/RequireRole'
import { Empty, ErrorState, Loading } from '../../components/States'

async function loadOrders() {
  const [orders, restaurants] = await Promise.all([getVisibleOrders(), getRestaurants().catch(() => [])])
  const names = new Map(restaurants.map((r) => [r.id, r.name]))
  return {
    restaurants,
    orders: orders.map((o) => ({ ...o, restaurantName: names.get(o.restaurant_id) ?? `Restaurant ${o.restaurant_id}` })),
  }
}

const ACTION_LABEL = {
  in_progress: 'Mark preparing',
  delivery_pending: 'Mark ready for delivery',
  delivered: 'Mark delivered',
  cancelled: 'Cancel order',
}

function StatusPanel({ order, onUpdated }) {
  const [busy, setBusy] = useState('')
  const [error, setError] = useState('')
  const [confirmCancel, setConfirmCancel] = useState(false)
  const next = ADMIN_NEXT_STATUS[order.status] ?? []

  async function move(status) {
    setBusy(status)
    setError('')
    try {
      await adminUpdateOrderStatus(order.id, status)
      onUpdated()
    } catch (e) {
      setError(e.message)
      setBusy('')
    }
  }

  return (
    <div className="stack note order-actions" style={{ '--stack': 'var(--s-3)' }}>
      <span className="eyebrow">Update status</span>
      <p className="small">Currently <b>{orderStatusLabel(order.status)}</b>.</p>
      {next.length === 0 && <p className="small muted">This order is {orderStatusLabel(order.status).toLowerCase()}, so its status can no longer change.</p>}
      {order.status === 'delivery_pending' && <p className="small muted">Waiting for a driver to accept it. Only a driver can take it out for delivery.</p>}
      {next.length > 0 && (
        <div className="btn-row btn-row--tight">
          {next.filter((s) => s !== 'cancelled').map((s) => (
            <button key={s} className="btn btn--sm" type="button" disabled={Boolean(busy)} onClick={() => move(s)}>
              {busy === s ? 'Saving' : ACTION_LABEL[s] ?? orderStatusLabel(s)}
            </button>
          ))}
          {next.includes('cancelled') && !confirmCancel && (
            <button className="btn btn--sm btn--ghost" type="button" disabled={Boolean(busy)} onClick={() => setConfirmCancel(true)}>
              Cancel order
            </button>
          )}
        </div>
      )}
      {confirmCancel && (
        <div className="btn-row btn-row--tight">
          <p className="small" role="alert">Cancel this order? This can't be undone.</p>
          <button className="btn btn--sm" type="button" disabled={Boolean(busy)} onClick={() => move('cancelled')}>
            {busy === 'cancelled' ? 'Cancelling' : 'Yes, cancel it'}
          </button>
          <button className="btn btn--sm btn--ghost" type="button" disabled={Boolean(busy)} onClick={() => setConfirmCancel(false)}>
            Keep it
          </button>
        </div>
      )}
      {error && <p className="small" role="alert">{error}</p>}
    </div>
  )
}

function OrderLine({ order, open, onToggle, onUpdated }) {
  const customer = order.customer_details
  const customerName = customer ? `${customer.firstname} ${customer.lastname}`.trim() : `Customer ${order.customer_id}`
  return (
    <li className="order-item">
      {/* The whole row opens the status panel; the button gives keyboard and screen reader users the same action. */}
      <div className="work work--text" onClick={onToggle} style={{ cursor: 'pointer' }}>
        <span className="work__idx eyebrow">#{order.id}</span>
        <div className="work__body">
          <h3 className="h3 work__title">{order.restaurantName}</h3>
          <p className="small">Customer: {customerName}{customer?.email ? ` (${customer.email})` : ''}</p>
          <p className="small muted measure">{orderItemSummary(order)}</p>
          <p className="micro muted">{formatOrderTime(order.created_at)}</p>
        </div>
        <div className="work__meta stack" style={{ '--stack': 'var(--s-2)' }}>
          <p className="work__price num">{formatPrice(order.total_price)}</p>
          <p className="micro">//{orderStatusLabel(order.status)}</p>
          <button
            className="btn btn--sm btn--ghost" type="button" aria-expanded={open}
            onClick={(e) => { e.stopPropagation(); onToggle() }}
          >
            {open ? 'Close' : 'Update status'}
          </button>
        </div>
      </div>
      {open && <StatusPanel order={order} onUpdated={onUpdated} />}
    </li>
  )
}

function AdminOrdersPage() {
  const { data, error, loading, reload } = useFetch(loadOrders, [])
  const [restaurantId, setRestaurantId] = useState('')
  const [status, setStatus] = useState('')
  const [openId, setOpenId] = useState(null)

  let body
  if (error) {
    body = <ErrorState error={error} onRetry={reload} />
  } else if (loading || !data) {
    body = <Loading>Fetching every order on the platform.</Loading>
  } else {
    const list = data.orders.filter((o) =>
      (!restaurantId || o.restaurant_id === Number(restaurantId)) && (!status || o.status === status))
    body = (
      <>
        <div style={{ display: 'grid', gap: 'var(--s-5)', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
          <Field label="Restaurant" as="select" value={restaurantId} onChange={(e) => setRestaurantId(e.target.value)}>
            <option value="">All restaurants</option>
            {data.restaurants.map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
          </Field>
          <Field label="Status" as="select" value={status} onChange={(e) => setStatus(e.target.value)}>
            <option value="">All statuses</option>
            {Object.keys(ORDER_STATUS).map((s) => <option key={s} value={s}>{orderStatusLabel(s)}</option>)}
          </Field>
        </div>
        <p className="small muted">Showing {list.length} of {data.orders.length}</p>
        {list.length === 0
          ? <Empty title="No orders match">Try a different restaurant or status.</Empty>
          : (
            <ul className="work-list">
              {list.map((o) => (
                <OrderLine
                  key={o.id} order={o} open={openId === o.id}
                  onToggle={() => setOpenId(openId === o.id ? null : o.id)} onUpdated={reload}
                />
              ))}
            </ul>
          )}
      </>
    )
  }

  return (
    <section className="section mode-paper">
      <title>All orders | Double Double</title>
      <div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>
        <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <span className="eyebrow">Admin</span>
          <h1 className="h2">All orders</h1>
        </div>
        {body}
      </div>
    </section>
  )
}

export default function AdminOrders() {
  return <RequireRole role="admin" label="admin">{() => <AdminOrdersPage />}</RequireRole>
}
