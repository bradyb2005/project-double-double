import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { assignRestaurantOwner, getRestaurants, getUsers, ownedRestaurantIds } from '../../api'
import { setManagedRestaurant } from '../../demoStore'
import { useFetch } from '../../useFetch'
import Field from '../../components/Field'
import RequireRole from '../../components/RequireRole'
import { Empty, ErrorState, Loading } from '../../components/States'

const fullName = (u) => `${u.firstname} ${u.lastname}`.trim()

async function loadRestaurants() {
  const [restaurants, users] = await Promise.all([getRestaurants(), getUsers()])
  return { restaurants, users }
}

function RestaurantLine({ restaurant, owner, owners, onSaved }) {
  const navigate = useNavigate()
  const current = owner ? String(owner.id) : ''
  const [choice, setChoice] = useState(current)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function saveOwner() {
    setBusy(true)
    setError('')
    try {
      await assignRestaurantOwner(restaurant.id, choice ? Number(choice) : null)
      onSaved()
    } catch (e) {
      setError(e.message)
    } finally {
      setBusy(false)
    }
  }

  // Admins use the same owner pages as restaurant owners; this picks which restaurant they open on.
  function open(path) {
    setManagedRestaurant(restaurant.id)
    navigate(path)
  }

  return (
    <li className="order-item">
      <div className="work work--text">
        <span className="work__idx eyebrow">#{restaurant.id}</span>
        <div className="work__body stack" style={{ '--stack': 'var(--s-3)' }}>
          <h3 className="h3 work__title">{restaurant.name}</h3>
          <p className="small muted">
            {[restaurant.cuisine, restaurant.address, restaurant.location?.city].filter(Boolean).join(' / ')}
          </p>
          <div className="btn-row btn-row--tight">
            <button className="btn btn--sm" type="button" onClick={() => open('/owner/restaurant/edit')}>Edit details</button>
            <button className="btn btn--sm btn--ghost" type="button" onClick={() => open('/owner/menu')}>Manage menu</button>
            <button className="btn btn--sm btn--ghost" type="button" onClick={() => open('/owner')}>Dashboard</button>
          </div>
        </div>
        <div className="work__meta stack" style={{ '--stack': 'var(--s-2)' }}>
          <Field label="Owner" as="select" value={choice} onChange={(e) => setChoice(e.target.value)} disabled={busy}>
            <option value="">No owner</option>
            {owners.map((u) => (
              <option key={u.id} value={u.id}>{fullName(u)} ({u.email}){u.is_active === false ? ' - inactive' : ''}</option>
            ))}
          </Field>
          <button className="btn btn--sm" type="button" disabled={busy || choice === current} onClick={saveOwner}>
            {busy ? 'Saving' : 'Save owner'}
          </button>
          {error && <p className="small" role="alert">{error}</p>}
        </div>
      </div>
    </li>
  )
}

function AdminRestaurantsPage() {
  const { data, error, loading, reload } = useFetch(loadRestaurants, [])
  const [query, setQuery] = useState('')

  let body
  if (error) {
    body = <ErrorState error={error} onRetry={reload} />
  } else if (loading || !data) {
    body = <Loading>Fetching restaurants.</Loading>
  } else {
    const owners = data.users.filter((u) => u.role === 'restaurant')
    const ownerOf = (id) => owners.find((u) => ownedRestaurantIds(u).includes(id))
    const active = data.restaurants.filter((r) => r.is_active !== false)
    const q = query.trim().toLowerCase()
    const list = active.filter((r) => !q || `${r.name} ${r.cuisine ?? ''} ${r.location?.city ?? ''}`.toLowerCase().includes(q))
    body = (
      <>
        <Field label="Search" value={query} placeholder="Name, cuisine or city" onChange={(e) => setQuery(e.target.value)} />
        <p className="small muted">
          Showing {list.length} of {active.length} active restaurants
          {data.restaurants.length > active.length ? ` (${data.restaurants.length - active.length} inactive hidden)` : ''}
        </p>
        {list.length === 0
          ? <Empty title="No restaurants match">Try a different search.</Empty>
          : (
            <ul className="work-list">
              {list.map((r) => {
                const owner = ownerOf(r.id)
                // key includes the owner so the dropdown resets after a save.
                return <RestaurantLine key={`${r.id}-${owner?.id ?? 'none'}`} restaurant={r} owner={owner} owners={owners} onSaved={reload} />
              })}
            </ul>
          )}
      </>
    )
  }

  return (
    <section className="section mode-paper">
      <title>Restaurants | Double Double</title>
      <div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>
        <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <span className="eyebrow">Admin</span>
          <h1 className="h2">Restaurants</h1>
          <p className="measure muted">
            Every active restaurant. Edit any of them with the same tools owners use, and choose which restaurant owner account runs each one.
          </p>
          <div className="btn-row">
            <Link className="btn btn--ghost" to="/owner/restaurants/new">Add restaurant</Link>
          </div>
        </div>
        {body}
      </div>
    </section>
  )
}

export default function AdminRestaurants() {
  return <RequireRole role="admin" label="admin">{() => <AdminRestaurantsPage />}</RequireRole>
}
