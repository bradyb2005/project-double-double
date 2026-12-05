import { getRestaurant } from '../../api'
import { useFetch } from '../../useFetch'
import Reports from '../../components/Reports'
import RequireRole from '../../components/RequireRole'
import { Empty } from '../../components/States'

function OwnerReportsPage({ restaurantId }) {
  const restaurant = useFetch(() => getRestaurant(restaurantId), [restaurantId])

  return (
    <section className="section mode-paper">
      <title>Reports | Double Double</title>
      <div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>
        <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <span className="eyebrow"><b>#{restaurantId}</b>Reports</span>
          <h1 className="h2">{restaurant.data?.name ?? 'Your restaurant'}</h1>
        </div>
        <Reports />
      </div>
    </section>
  )
}

export default function OwnerReports() {
  return (
    <RequireRole role="restaurant" label="restaurant">
      {(user) => (user.restaurant_id ? <OwnerReportsPage restaurantId={user.restaurant_id} /> : (
        <section className="section mode-paper">
          <div className="wrap">
            <Empty title="No restaurant yet" to="/owner/restaurants/new" action="Add your restaurant">Add your restaurant to see its reports, or ask an admin to assign an existing one to you.</Empty>
          </div>
        </section>
      ))}
    </RequireRole>
  )
}
