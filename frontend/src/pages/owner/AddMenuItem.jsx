import { useNavigate, useParams } from 'react-router-dom'
import { createMenuItem, getMenu, getRestaurant } from '../../api'
import { useFetch } from '../../useFetch'
import MenuItemForm from '../../components/MenuItemForm'
import { ErrorState, Loading } from '../../components/States'
import NotFound from '../NotFound'

export default function AddMenuItem() {
  const { id } = useParams()
  const restaurant = useFetch(() => getRestaurant(id), [id])
  // The restaurant response doesn't include its menu, so fetch it separately for the category list.
  const menu = useFetch(() => getMenu(id), [id])
  const navigate = useNavigate()

  if (restaurant.error?.status === 404 || restaurant.error?.status === 422) {
    return <NotFound title="Restaurant not found" back />
  }

  const r = restaurant.data
  const categories = [...new Set((menu.data ?? []).map((i) => i.category).filter(Boolean))]
  return (
    <section className="section mode-paper">
      <title>Add menu item | Double Double</title>
      <div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>
        <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <span className="eyebrow">New menu item</span>
          <h1 className="h2">{r ? `Add to ${r.name}` : 'Add a menu item'}</h1>
        </div>
        {(restaurant.loading || menu.loading) && <Loading>Fetching the restaurant.</Loading>}
        {restaurant.error && !restaurant.loading && <ErrorState error={restaurant.error} onRetry={restaurant.reload} />}
        {menu.error && !menu.loading && <ErrorState error={menu.error} onRetry={menu.reload} />}
        {r && menu.data && (
          <MenuItemForm
            categories={categories}
            submitLabel="Add item" busyLabel="Saving" cancelTo="/owner/menu"
            onSubmit={async (payload) => {
              await createMenuItem(id, payload)
              navigate('/owner/menu')
            }}
          />
        )}
      </div>
    </section>
  )
}
