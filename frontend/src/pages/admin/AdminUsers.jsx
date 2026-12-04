import { useState } from 'react'
import { getRestaurants, getUsers } from '../../api'
import { useFetch } from '../../useFetch'
import Field from '../../components/Field'
import RequireRole from '../../components/RequireRole'
import { Empty, ErrorState, Loading } from '../../components/States'

const ROLE_LABEL = { customer: 'Customer', restaurant: 'Restaurant owner', admin: 'Admin' }

async function loadUsers() {
  const [users, restaurants] = await Promise.all([getUsers(), getRestaurants().catch(() => [])])
  const names = new Map(restaurants.map((r) => [r.id, r.name]))
  return users.map((u) => ({ ...u, restaurantName: u.restaurant_id != null ? names.get(u.restaurant_id) : null }))
}

function UserLine({ user }) {
  return (
    <li className="order-item">
      <div className="work work--text">
        <span className="work__idx eyebrow">#{user.id}</span>
        <div className="work__body">
          <h3 className="h3 work__title">{`${user.firstname} ${user.lastname}`.trim()}</h3>
          <p className="small muted">{user.email}{user.phone ? ` / ${user.phone}` : ''}</p>
          {user.restaurantName && <p className="micro muted">Manages {user.restaurantName}</p>}
        </div>
        <div className="work__meta">
          <p className="micro">//{ROLE_LABEL[user.role] ?? user.role}</p>
          {user.is_active === false && <p className="micro muted">Inactive</p>}
        </div>
      </div>
    </li>
  )
}

function AdminUsersPage() {
  const { data: users, error, loading, reload } = useFetch(loadUsers, [])
  const [role, setRole] = useState('')
  const [query, setQuery] = useState('')

  let body
  if (error) {
    body = <ErrorState error={error} onRetry={reload} />
  } else if (loading || !users) {
    body = <Loading>Fetching accounts.</Loading>
  } else {
    const q = query.trim().toLowerCase()
    const list = users.filter((u) =>
      (!role || u.role === role)
      && (!q || `${u.firstname} ${u.lastname} ${u.email}`.toLowerCase().includes(q)))
    body = (
      <>
        <div style={{ display: 'grid', gap: 'var(--s-5)', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))' }}>
          <Field label="Search" value={query} placeholder="Name or email" onChange={(e) => setQuery(e.target.value)} />
          <Field label="Role" as="select" value={role} onChange={(e) => setRole(e.target.value)}>
            <option value="">All roles</option>
            {Object.entries(ROLE_LABEL).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </Field>
        </div>
        <p className="small muted">Showing {list.length} of {users.length}</p>
        {list.length === 0
          ? <Empty title="No users match">Try a different name or role.</Empty>
          : <ul className="work-list">{list.map((u) => <UserLine key={u.id} user={u} />)}</ul>}
      </>
    )
  }

  return (
    <section className="section mode-paper">
      <title>Users | Double Double</title>
      <div className="wrap stack" style={{ '--stack': 'var(--s-8)' }}>
        <div className="stack" style={{ '--stack': 'var(--s-4)' }}>
          <span className="eyebrow">Admin</span>
          <h1 className="h2">Users</h1>
        </div>
        {body}
      </div>
    </section>
  )
}

export default function AdminUsers() {
  return <RequireRole role="admin" label="admin">{() => <AdminUsersPage />}</RequireRole>
}
