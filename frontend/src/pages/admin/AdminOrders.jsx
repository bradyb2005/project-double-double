import { useState } from 'react'
import {
  ORDER_STATUS, formatOrderTime, formatPrice, getRestaurants, getVisibleOrders,
  orderItemSummary, orderStatusLabel,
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

function OrderLine({ order }) {
  const customer = order.customer_details
  const customerName = customer ? `${customer.firstname} ${customer.lastname}`.trim() : `Customer ${order.customer_id}`
  return (
    <li className="order-item">
      <div className="work work--text">
        <span className="work__idx eyebrow">#{order.id}</span>
        <div className="work__body">
          <h3 className="h3 work__title">{order.restaurantName}</h3>
          <p className="small">Customer: {customerName}{customer?.email ? ` (${customer.email})` : ''}</p>
          <p className="small muted measure">{orderItemSummary(order)}</p>
          <p className="micro muted">{formatOrderTime(order.created_at)}</p>
        </div>
        <div className="work__meta">
          <p className="work__price num">{formatPrice(order.total_price)}</p>
          <p className="micro">//{orderStatusLabel(order.status)}</p>
        </div>
      </div>
    </li>
  )
}

function AdminOrdersPage() {
  const { data, error, loading, reload } = useFetch(loadOrders, [])
  const [restaurantId, setRestaurantId] = useState('')
  const [status, setStatus] = useState('')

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
          : <ul className="work-list">{list.map((o) => <OrderLine key={o.id} order={o} />)}</ul>}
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
