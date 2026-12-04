import { useState } from 'react'
import { getRestaurants } from '../../api'
import { useFetch } from '../../useFetch'
import Field from '../../components/Field'
import Reports from '../../components/Reports'
import RequireRole from '../../components/RequireRole'

function AdminReportsPage() {
  const restaurants = useFetch(() => getRestaurants(), [])
  const [restaurantId, setRestaurantId] = useState('')
  const selected = restaurantId ? Number(restaurantId) : null

  return (
    <section className="section mode-paper">
      <title>Reports | Double Double</title>
      <div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>
        <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <span className="eyebrow"><b>#1</b>Admin</span>
          <h1 className="h2">Platform reports</h1>
        </div>
        <div className="form-narrow">
          <Field
            label="Restaurant" as="select" value={restaurantId}
            onChange={(e) => setRestaurantId(e.target.value)}
            hint={restaurants.error ? 'Could not load the restaurant list.' : undefined}
          >
            <option value="">All restaurants</option>
            {(restaurants.data ?? []).map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
          </Field>
        </div>
        <Reports restaurantId={selected} showRestaurant={!selected} />
      </div>
    </section>
  )
}

export default function AdminReports() {
  return <RequireRole role="admin" label="admin">{() => <AdminReportsPage />}</RequireRole>
}
