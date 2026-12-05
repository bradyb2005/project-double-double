import { useState } from 'react'
import { Link } from 'react-router-dom'
import { getRestaurants } from '../api'
import { setManagedRestaurant, useDemo } from '../demoStore'
import { useFetch } from '../useFetch'
import Field from './Field'
import { ErrorState, Loading } from './States'

// Picks which restaurant the owner pages show; the choice is remembered in this browser.
// onlyIds limits the list (an owner's own restaurants); null lists every active restaurant (admins).
export default function RestaurantPicker({ title = 'Which restaurant do you run?', onlyIds = null }) {
  const { data, error, loading, reload } = useFetch(getRestaurants, [])
  const [choice, setChoice] = useState('')
  const { managedId } = useDemo()

  return (
    <div className="empty">
      <span className="eyebrow">Pick one</span>
      <h2 className="h3">{title}</h2>
      {loading && <Loading>Fetching restaurants.</Loading>}
      {error && <ErrorState error={error} onRetry={reload} />}
      {data && (
        <form
          className="stack form-narrow" style={{ '--stack': 'var(--s-4)', width: '100%' }}
          onSubmit={(e) => { e.preventDefault(); if (choice) setManagedRestaurant(Number(choice)) }}
        >
          <Field label="Restaurant" as="select" value={choice || (managedId ?? '')} onChange={(e) => setChoice(e.target.value)}>
            <option value="">Choose</option>
            {data.filter((r) => (onlyIds ? onlyIds.includes(r.id) : r.is_active !== false)).map((r) => <option key={r.id} value={r.id}>{r.name}</option>)}
          </Field>
          <div className="btn-row">
            <button className="btn" type="submit" disabled={!choice}>Manage this restaurant</button>
            {onlyIds && <Link className="btn btn--ghost" to="/owner/restaurants/new">Add a new one</Link>}
          </div>
        </form>
      )}
    </div>
  )
}
