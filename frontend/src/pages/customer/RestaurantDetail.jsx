import { useEffect, useMemo, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { getMenu, getRestaurant } from '../../api'
import { restaurantPhoto } from '../../foodImages'
import { addItem, cartCount, cartRestaurantId, emptyCart, refreshCart, useServerCart } from '../../cartStore'
import { useFetch } from '../../useFetch'
import MenuItemRow from '../../components/MenuItemRow'
import StarRating from '../../components/StarRating'
import { Empty, ErrorState, Loading } from '../../components/States'
import NotFound from '../NotFound'

export default function RestaurantDetail() {
  const { id } = useParams()
  const restaurant = useFetch(() => getRestaurant(id), [id])
  const { cart } = useServerCart()
  const [swap, setSwap] = useState(null)   // an add that needs the cart replaced first
  const [busy, setBusy] = useState(false)
  const [cartError, setCartError] = useState('')
  const menu = useFetch(() => getMenu(id), [id])
  const errorRef = useRef(null)

  useEffect(() => { refreshCart().catch(() => {}) }, [])

  useEffect(() => {
    if (cartError && errorRef.current) {
      errorRef.current.scrollIntoView({ behavior: 'smooth', block: 'center' })
    }
  }, [cartError])

  // Group by category in first-seen order; the backend gives no category order.
  const groups = useMemo(() => {
    const map = new Map()
    for (const item of menu.data ?? []) {
      if (!map.has(item.category)) map.set(item.category, [])
      map.get(item.category).push(item)
    }
    return [...map]
  }, [menu.data])

  if (restaurant.error?.status === 404 || restaurant.error?.status === 422) {
    return <NotFound title="Restaurant not found" back />
  }

  const r = restaurant.data
  const photo = r && restaurantPhoto(r)
  const inCart = (itemId) =>
    (cartRestaurantId(cart) === r?.id ? cart.items.find((i) => i.item_id === itemId)?.quantity : 0)

  async function run(action) {
    setBusy(true)
    setCartError('')
    try { await action() } catch (e) { setCartError(e.message) } finally { setBusy(false) }
  }

  const add = (item) => {
    const otherRestaurant = cartCount(cart) > 0 && cartRestaurantId(cart) !== r.id
    if (otherRestaurant) { setSwap(item); return }
    run(() => addItem(r.id, item.id))
  }
  const addButton = (item) =>
    item.availability === false || !r || r.is_active === false ? null : (
      <button className="btn btn--sm" type="button" disabled={busy} onClick={() => add(item)} aria-label={`Add ${item.name} to cart`}>
        {inCart(item.id) ? `Add another (${inCart(item.id)})` : 'Add to cart'}
      </button>
    )
  return (
    <>
      {r && <title>{`${r.name} | Double Double`}</title>}
      <section className="section mode-field restaurant-summary-section">
        <div className="wrap stack" style={{ '--stack': 'var(--s-7)' }}>
          {restaurant.loading && <Loading>Fetching the restaurant.</Loading>}
          {restaurant.error && !restaurant.loading && <ErrorState error={restaurant.error} onRetry={restaurant.reload} />}
          {r && (
            <div className="restaurant-summary">
              <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
                <div className="stack" style={{ '--stack': 'var(--s-2)' }}>
                  <span className="eyebrow">{r.cuisine ?? 'Restaurant'}</span>
                  <h1 className="h3">{r.name}</h1>
                </div>
                <dl className="restaurant-summary__details">
                  <div><dt className="micro">Address</dt><dd>{r.address}, {r.location.city}, {r.location.province} {r.postalcode}</dd></div>
                  <div><dt className="micro">Phone</dt><dd className="num">{r.phone ?? 'Not listed'}</dd></div>
                  <div><dt className="micro">Rating</dt><dd><StarRating rating={r.rating} size={18} showText={true} /></dd></div>
                </dl>
              </div>
              {photo && (
                <figure className="restaurant-summary__photo">
                  <div className={`duo photo-natural restaurant-logo--large${photo.startsWith('/logos/') ? ' restaurant-logo' : ''}`}><img src={photo} alt="" width="900" height="675" /></div>
                </figure>
              )}
            </div>
          )}
        </div>
      </section>

      <section className="section mode-paper restaurant-menu-section" id="menu-section">
        <div className="wrap stack" style={{ '--stack': 'var(--s-5)' }}>
          <div className="stack" style={{ '--stack': 'var(--s-2)' }}>
            <span className="eyebrow">Menu</span>
            <h2 className="h3">What we've got</h2>
            {r?.is_active === false && <p className="small" role="status">This restaurant is no longer available for new orders on Double Double.</p>}
            {r?.name === "Steve's Poké Bar" && (
              <p className="small muted">
                Prices reflect the <a href="https://order.online/store/steve-s-pok-bar-kelowna-33147447" target="_blank" rel="noreferrer">Kelowna online ordering menu</a> and may change.
              </p>
            )}
            {r?.name === 'Halfmoon Pizzeria' && (
              <p className="small muted">
                Prices are for 10-inch pizzas from <a href="https://halfmoonpizzeria.com/menu/" target="_blank" rel="noreferrer">Halfmoon Pizzeria</a> and may change.
              </p>
            )}
            {r?.name === 'Specialty Bakery' && (
              <p className="small muted">
                Prices are illustrative demo prices, not Specialty Bakery&apos;s actual prices.
              </p>
            )}
            {cartCount(cart) > 0 && (
              <div className="btn-row">
                <Link className="btn" to="/customer/cart">View cart ({cartCount(cart)})</Link>
              </div>
            )}
          </div>

          {menu.loading && <Loading>Fetching the menu.</Loading>}
          {menu.error && !menu.loading && <ErrorState error={menu.error} onRetry={menu.reload} />}
          {menu.data?.length === 0 && (
            <Empty title="No menu items yet">This restaurant has not published a menu.</Empty>
          )}

          {swap && (
            <div className="note stack" style={{ '--stack': 'var(--s-3)' }} role="alert">
              <p className="small">
                Your cart has items from another restaurant. Start a new cart with {swap.name} from {r?.name}?
              </p>
              <div className="btn-row btn-row--tight">
                <button
                  className="btn btn--sm" type="button" disabled={busy}
                  onClick={() => run(async () => { await emptyCart(); await addItem(r.id, swap.id); setSwap(null) })}
                >
                  Replace cart
                </button>
                <button className="btn btn--sm btn--ghost" type="button" onClick={() => setSwap(null)}>Keep my cart</button>
              </div>
            </div>
          )}

          {cartError && (
            <div ref={errorRef}>
              <ErrorState error={{ message: cartError }} />
            </div>
          )}

          {groups.map(([category, items]) => (
            <div className="stack" style={{ '--stack': 'var(--s-4)' }} key={category}>
              <h3 className="eyebrow">{category}</h3>
              <ul className="work-list">
                {items.map((item) => (
                  <MenuItemRow key={`${id}-${item.id}`} item={item} category={category} action={addButton(item)} />
                ))}
              </ul>
            </div>
          ))}
        </div>
      </section>
    </>
  )
}