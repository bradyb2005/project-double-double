import { Link } from 'react-router-dom'
import { getMenu, getRestaurantOrders, formatOrderTime, formatPrice, orderStatusLabel } from '../../api'
import { restaurantPhoto } from '../../foodImages'
import { setManagedRestaurant } from '../../demoStore'
import { useFetch } from '../../useFetch'
import ManagedRestaurant from '../../components/ManagedRestaurant'
import { Empty, ErrorState, Loading } from '../../components/States'

const GROUPS = [
  ['New', ['pending']],
  ['In the kitchen', ['in_progress']],
  ['Out for delivery', ['delivery_pending', 'delivering']],
  ['Finished', ['delivered', 'cancelled']],
]

function Queue({ restaurant, canSwitch }) {
  const menu = useFetch(() => getMenu(restaurant.id), [restaurant.id])
  const ordersFetch = useFetch(() => getRestaurantOrders(restaurant.id), [restaurant.id])
  const mine = ordersFetch.data ?? []
  const open = mine.filter((o) => !['delivered', 'cancelled'].includes(o.status))
  const unavailable = (menu.data ?? []).filter((i) => i.availability === false).length
  const photo = restaurantPhoto(restaurant)

  return (
    <>
      <title>{`Dashboard | Double Double`}</title>
      <section className="section mode-field restaurant-summary-section">
        <div className="wrap stack" style={{ '--stack': 'var(--s-7)' }}>
          <div className="restaurant-summary">
            <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
              <span className="eyebrow">You are running</span>
              <h1 className="h3">{restaurant.name}</h1>
            </div>
            {photo && (
              <figure className="restaurant-summary__photo">
                <div className={`duo photo-natural${photo.startsWith('/logos/') ? ' restaurant-logo' : ''}`}>
                  <img src={photo} alt="" width="900" height="675" />
                </div>
              </figure>
            )}
          </div>
          <dl className="grid grid--3" style={{ gap: 'var(--s-4) var(--s-5)' }}>
            <div className="fact"><dt className="micro">Open orders</dt><dd className="h3 num">{open.length}</dd></div>
            <div className="fact"><dt className="micro">Delivered</dt><dd className="h3 num">{mine.filter((o) => o.status === 'delivered').length}</dd></div>
            <div className="fact">
              <dt className="micro">Menu items</dt>
              <dd className="h3 num">{menu.data ? menu.data.length : '-'}{unavailable ? ` (${unavailable} unavailable)` : ''}</dd>
            </div>
          </dl>
          <div className="btn-row">
            <Link className="btn" to="/owner/menu">Manage menu</Link>
            <Link className="btn btn--ghost" to="/owner/restaurant/edit">Edit details</Link>
            {canSwitch && <button className="btn btn--ghost" type="button" onClick={() => setManagedRestaurant(null)}>Switch restaurant</button>}
          </div>
        </div>
      </section>

      <section className="section mode-paper">
        <div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>
          <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
            <span className="eyebrow">Orders</span>
            <h2 className="h2">Order queue</h2>
          </div>
          {ordersFetch.loading && <Loading>Fetching restaurant orders.</Loading>}
          {ordersFetch.error && <ErrorState error={ordersFetch.error} onRetry={ordersFetch.reload} />}
          {!ordersFetch.loading && !ordersFetch.error && mine.length === 0 && (
            <Empty title="No orders yet">
              When a customer orders from {restaurant.name}, it appears here. Open the customer view in another tab to place one.
            </Empty>
          )}
          {GROUPS.map(([heading, statuses]) => {
            const list = mine.filter((o) => statuses.includes(o.status))
            if (!list.length) return null
            return (
              <div className="stack" style={{ '--stack': 'var(--s-4)' }} key={heading}>
                <h3 className="eyebrow">{heading} ({list.length})</h3>
                <ul className="work-list">
                  {list.map((o) => {
                    const details = o.customer_details ?? {}
                    const name = `${details.firstname ?? ''} ${details.lastname ?? ''}`.trim() || `Customer ${o.customer_id}`
                    return (
                      <li className="order-item" key={o.id}>
                        <div className="work work--text">
                          <span className="work__idx eyebrow">#{o.id}</span>
                          <div className="work__body">
                            <h3 className="h3 work__title">{name}</h3>
                            <p className="small muted measure">{o.items.map((i) => `${i.quantity} x ${i.name}`).join(', ')}</p>
                            <p className="micro muted">{formatOrderTime(o.created_at)}</p>
                          </div>
                          <div className="work__meta">
                            <p className="work__price num">{formatPrice(o.total_price)}</p>
                            <p className="micro">//{orderStatusLabel(o.status)}</p>
                          </div>
                        </div>
                      </li>
                    )
                  })}
                </ul>
              </div>
            )
          })}
        </div>
      </section>
    </>
  )
}

export default function Dashboard() {
  return <ManagedRestaurant>{(r, opts) => <Queue restaurant={r} canSwitch={opts.canSwitch} />}</ManagedRestaurant>
}
