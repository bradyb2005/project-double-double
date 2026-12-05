import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { deleteMenuItem, getMenu } from '../../api'
import { useFetch } from '../../useFetch'
import ManagedRestaurant from '../../components/ManagedRestaurant'
import MenuItemRow from '../../components/MenuItemRow'
import { Empty, ErrorState, Loading } from '../../components/States'

function ItemActions({ restaurantId, item, onRemoved }) {
  const [confirming, setConfirming] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function remove() {
    setBusy(true)
    setError('')
    try {
      await deleteMenuItem(restaurantId, item.id)
      onRemoved()
    } catch (e) {
      setError(e.message)
      setBusy(false)
    }
  }

  if (confirming) {
    return (
      <div className="stack" style={{ '--stack': 'var(--s-2)' }}>
        <p className="small" role="alert">Remove {item.name} from the menu?</p>
        <div className="btn-row btn-row--tight">
          <button className="btn btn--sm" type="button" disabled={busy} onClick={remove}>
            {busy ? 'Removing' : 'Yes, remove it'}
          </button>
          <button className="btn btn--sm btn--ghost" type="button" disabled={busy} onClick={() => setConfirming(false)}>
            Keep it
          </button>
        </div>
        {error && <p className="small" role="alert">{error}</p>}
      </div>
    )
  }

  return (
    <div className="btn-row btn-row--tight">
      <Link className="link small" to={`/owner/restaurants/${restaurantId}/menu/${item.id}/edit`} aria-label={`Edit ${item.name}`}>Edit</Link>
      <button className="btn btn--sm btn--ghost" type="button" aria-label={`Remove ${item.name}`} onClick={() => setConfirming(true)}>
        Remove
      </button>
    </div>
  )
}

function MenuManager({ restaurant }) {
  const menu = useFetch(() => getMenu(restaurant.id), [restaurant.id])
  const groups = useMemo(() => {
    const map = new Map()
    for (const item of menu.data ?? []) {
      if (!map.has(item.category)) map.set(item.category, [])
      map.get(item.category).push(item)
    }
    return [...map]
  }, [menu.data])

  const hasMultipleItems = menu.data && menu.data.length > 1
  const hasMultipleCategories = groups.length > 1

  return (
    <section className="section mode-paper">
      <title>Menu | Double Double</title>
      <div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>
        <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <span className="eyebrow">{restaurant.name}</span>
          <h1 className="h2">Your menu</h1>
          <div className="btn-row">
            <Link className="btn" to={`/owner/restaurants/${restaurant.id}/menu/new`}>Add menu item</Link>
            {hasMultipleItems && (
              <Link className="btn btn--ghost" to="/owner/menu/reorder">Reorder menu</Link>
            )}
            {hasMultipleCategories && (
              <Link className="btn btn--ghost" to="/owner/menu/reorder-categories">Reorder categories</Link>
            )}
          </div>
        </div>
        {menu.loading && <Loading>Fetching the menu.</Loading>}
        {menu.error && !menu.loading && <ErrorState error={menu.error} onRetry={menu.reload} />}
        {menu.data?.length === 0 && (
          <Empty title="No menu items yet" to={`/owner/restaurants/${restaurant.id}/menu/new`} action="Add the first item">
            Customers cannot order until you add something.
          </Empty>
        )}
        {groups.map(([category, items]) => (
          <div className="stack" style={{ '--stack': 'var(--s-4)' }} key={category}>
            <h2 className="eyebrow">{category}</h2>
            <ul className="work-list">
              {items.map((item) => (
                <MenuItemRow
                  key={`${restaurant.id}-${item.id}`} item={item} category={category}
                  action={<ItemActions restaurantId={restaurant.id} item={item} onRemoved={menu.reload} />}
                />
              ))}
            </ul>
          </div>
        ))}
      </div>
    </section>
  )
}

export default function OwnerMenu() {
  return <ManagedRestaurant>{(r) => <MenuManager restaurant={r} />}</ManagedRestaurant>
}
