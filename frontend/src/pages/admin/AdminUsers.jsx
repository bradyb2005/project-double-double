import { useState } from 'react'
import { adminUpdateUser, getAuthenticatedUserId, getRestaurants, getUsers, ownedRestaurantIds } from '../../api'
import { useFetch } from '../../useFetch'
import Field from '../../components/Field'
import RequireRole from '../../components/RequireRole'
import { Empty, ErrorState, Loading } from '../../components/States'

const ROLE_LABEL = { customer: 'Customer', restaurant: 'Restaurant owner', driver: 'Driver', admin: 'Admin' }
const PROVINCES = ['AB', 'BC', 'MB', 'NB', 'NL', 'NS', 'ON', 'PE', 'QC', 'SK']

async function loadUsers() {
  const [users, restaurants] = await Promise.all([getUsers(), getRestaurants().catch(() => [])])
  const names = new Map(restaurants.map((r) => [r.id, r.name]))
  return users.map((u) => ({
    ...u, restaurantNames: ownedRestaurantIds(u).map((id) => names.get(id) ?? `Restaurant #${id}`),
  }))
}

const formFor = (u) => ({
  firstname: u.firstname, lastname: u.lastname, email: u.email, phone: u.phone ?? '',
  role: u.role, is_active: u.is_active !== false,
  street: u.address?.street ?? '', city: u.address?.city ?? '',
  province: u.address?.province ?? '', postalcode: u.address?.postalcode ?? '',
})

function UserEditor({ user, isSelf, onCancel, onSaved }) {
  const [values, setValues] = useState(() => formFor(user))
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const bind = (key) => ({ value: values[key], onChange: (e) => setValues({ ...values, [key]: e.target.value }) })
  const losesRestaurants = user.role === 'restaurant' && values.role !== 'restaurant' && user.restaurantNames.length > 0

  async function submit(e) {
    e.preventDefault()
    setError('')
    const address = [values.street, values.city, values.province, values.postalcode].map((v) => v.trim())
    if (address.some(Boolean) && !address.every(Boolean)) {
      setError('Fill in every address field, or leave them all blank.')
      return
    }
    setBusy(true)
    try {
      const payload = {
        firstname: values.firstname.trim(), lastname: values.lastname.trim(), email: values.email.trim(),
        phone: values.phone.replace(/\D/g, '') || null,
        address: address.every(Boolean)
          ? { street: address[0], city: address[1], province: address[2], postalcode: address[3] }
          : null,
      }
      // The backend refuses role and status changes to your own account, so only send them for others.
      if (!isSelf) Object.assign(payload, { role: values.role, is_active: values.is_active })
      await adminUpdateUser(user.id, payload)
      onSaved()
    } catch (requestError) {
      setError(requestError.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form className="stack note" style={{ '--stack': 'var(--s-4)' }} onSubmit={submit} noValidate>
      <div className="field__row">
        <Field label="First name" required {...bind('firstname')} />
        <Field label="Last name" required {...bind('lastname')} />
      </div>
      <div className="field__row">
        <Field label="Email" type="email" required {...bind('email')} />
        <Field label="Phone (optional)" type="tel" {...bind('phone')} />
      </div>
      <Field label="Street address (optional)" {...bind('street')} />
      <div className="field__row">
        <Field label="City" {...bind('city')} />
        <Field label="Province" as="select" {...bind('province')}>
          <option value="">Choose</option>
          {PROVINCES.map((province) => <option key={province}>{province}</option>)}
        </Field>
      </div>
      <Field label="Postal code" {...bind('postalcode')} />
      <div className="field__row">
        <Field
          label="Role" as="select" disabled={isSelf} {...bind('role')}
          hint={isSelf ? 'You cannot change your own role.' : losesRestaurants ? `They will no longer own ${user.restaurantNames.join(', ')}.` : ''}
        >
          {Object.entries(ROLE_LABEL).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </Field>
        <Field
          label="Account status" as="select" disabled={isSelf}
          value={values.is_active ? 'active' : 'inactive'}
          onChange={(e) => setValues({ ...values, is_active: e.target.value === 'active' })}
          hint={isSelf ? 'You cannot deactivate your own account.' : 'Inactive accounts cannot sign in.'}
        >
          <option value="active">Active</option>
          <option value="inactive">Deactivated</option>
        </Field>
      </div>
      <div className="btn-row">
        <button className="btn btn--sm" type="submit" disabled={busy}>{busy ? 'Saving' : 'Save user'}</button>
        <button className="btn btn--sm btn--ghost" type="button" onClick={onCancel} disabled={busy}>Cancel</button>
      </div>
      {error && <p className="small" role="alert">{error}</p>}
    </form>
  )
}

function UserLine({ user, isSelf, editing, onEdit, onCancel, onSaved }) {
  return (
    <li className="order-item">
      <div className="work work--text">
        <span className="work__idx eyebrow">#{user.id}</span>
        <div className="work__body">
          <h3 className="h3 work__title">{`${user.firstname} ${user.lastname}`.trim()}{isSelf ? ' (you)' : ''}</h3>
          <p className="small muted">{user.email}{user.phone ? ` / ${user.phone}` : ''}</p>
          {user.restaurantNames.length > 0 && <p className="micro muted">Manages {user.restaurantNames.join(', ')}</p>}
        </div>
        <div className="work__meta stack" style={{ '--stack': 'var(--s-2)' }}>
          <p className="micro">//{ROLE_LABEL[user.role] ?? user.role}</p>
          {user.is_active === false && <p className="micro muted">Inactive</p>}
          {!editing && <button className="btn btn--sm btn--ghost" type="button" onClick={onEdit}>Edit</button>}
        </div>
      </div>
      {editing && <UserEditor user={user} isSelf={isSelf} onCancel={onCancel} onSaved={onSaved} />}
    </li>
  )
}

function AdminUsersPage() {
  const { data: users, error, loading, reload } = useFetch(loadUsers, [])
  const [role, setRole] = useState('')
  const [query, setQuery] = useState('')
  const [editingId, setEditingId] = useState(null)
  const selfId = getAuthenticatedUserId()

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
          : (
            <ul className="work-list">
              {list.map((u) => (
                <UserLine
                  key={u.id} user={u} isSelf={u.id === selfId} editing={editingId === u.id}
                  onEdit={() => setEditingId(u.id)} onCancel={() => setEditingId(null)}
                  onSaved={() => { setEditingId(null); reload() }}
                />
              ))}
            </ul>
          )}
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
