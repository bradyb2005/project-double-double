import { useState } from 'react'
import {
  acceptDelivery, completeDelivery, getAuthenticatedUserId, getDeliveries, getDeliveryHistory, getRestaurants, getUser,
} from '../../api'
import { useFetch } from '../../useFetch'
import { Empty, ErrorState, Loading } from '../../components/States'

const when = (iso) =>
  new Date(iso).toLocaleString('en-CA', { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' })

export default function Deliveries() {
  const userId = getAuthenticatedUserId()
  const [busy, setBusy] = useState(false)
  const [actionError, setActionError] = useState('')

  const driver = useFetch(() => (userId ? getUser(userId) : Promise.resolve(null)), [userId])
  const restaurants = useFetch(() => getRestaurants(), [])
  const deliveries = useFetch(() => (userId ? getDeliveries(userId) : Promise.resolve([])), [userId])
  const history = useFetch(() => (userId ? getDeliveryHistory(userId) : Promise.resolve([])), [userId])

  if (!userId) {
    return (
      <section className="section mode-paper">
        <div className="wrap">
          <Empty title="Sign in to see your deliveries" to="/login" action="Sign in">
            Deliveries are only shown to signed-in drivers.
          </Empty>
        </div>
      </section>
    )
  }

  const nameOf = (id) => restaurants.data?.find((r) => r.id === id)?.name ?? `Restaurant #${id}`
  const waiting = (deliveries.data ?? []).filter((d) => d.status === 'delivery_pending')
  const inProgress = (deliveries.data ?? []).filter((d) => d.status === 'delivering' && d.driver_id === userId)
  const failed = deliveries.error ?? history.error ?? driver.error
  const loading = deliveries.loading || history.loading

  async function act(action) {
    setBusy(true)
    setActionError('')
    try {
      await action()
      deliveries.reload()
      history.reload()
    } catch (e) {
      setActionError(e.message)
    } finally {
      setBusy(false)
    }
  }

  // Only restaurant, order number and time are shown: no customer details and no order contents.
  const list = (items, emptyText, button) =>
    items.length === 0 ? (
      <p className="small muted">{emptyText}</p>
    ) : (
      <ul>
        {items.map((d) => (
          <li className="step" key={d.id}>
            <div className="stack" style={{ '--stack': 'var(--s-2)' }}>
              <p>{nameOf(d.restaurant_id)}</p>
              <p className="small muted num">Order #{d.id} · {when(d.created_at)}</p>
            </div>
            {button?.(d)}
          </li>
        ))}
      </ul>
    )

  return (
    <section className="section mode-paper">
      <title>Deliveries | Double Double</title>
      <div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>
        <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <span className="eyebrow"><b>#1</b>Driver</span>
          <h1 className="h2">Deliveries</h1>
          {driver.data && (
            <p className="small muted">Driver: {`${driver.data.firstname} ${driver.data.lastname}`.trim()} · ID {driver.data.id}</p>
          )}
        </div>

        {actionError && <ErrorState error={{ message: actionError }} />}
        {failed && <ErrorState error={failed} onRetry={() => { deliveries.reload(); history.reload() }} />}
        {loading && !failed && <Loading>Fetching your deliveries.</Loading>}

        {!failed && !loading && (
          <>
            <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
              <span className="eyebrow">Available deliveries</span>
              {list(waiting, 'No deliveries are waiting right now.', (d) => (
                <button className="btn btn--sm" type="button" disabled={busy} onClick={() => act(() => acceptDelivery(userId, d.id))}>
                  Accept
                </button>
              ))}
            </div>

            <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
              <span className="eyebrow">Delivery progress</span>
              {list(inProgress, 'You have no deliveries in progress.', (d) => (
                <button className="btn btn--sm" type="button" disabled={busy} onClick={() => act(() => completeDelivery(userId, d.id))}>
                  Mark delivered
                </button>
              ))}
            </div>

            <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
              <span className="eyebrow">Delivery history</span>
              {list(history.data ?? [], 'You have not completed any deliveries yet.')}
            </div>
          </>
        )}
      </div>
    </section>
  )
}