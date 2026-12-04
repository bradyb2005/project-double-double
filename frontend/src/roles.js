// Which pages belong to which role. The first URL segment picks the role.
export const ROLES = {
  customer: {
    label: 'Customer',
    nav: [
      { to: '/customer', label: 'Restaurants', end: true },
      { to: '/customer/cart', label: 'Cart' },
      { to: '/customer/orders', label: 'Orders' },
    ],
  },
  owner: {
    label: 'Restaurant owner',
    nav: [
      { to: '/owner', label: 'My Restaurant', end: true },
      { to: '/owner/menu', label: 'Menu' },
      { to: '/owner/restaurant/edit', label: 'Edit details' },
      { to: '/owner/restaurants/new', label: 'Add restaurant' },
      { to: '/owner/reports', label: 'Reports' },
    ],
  },
  admin: {
    label: 'Admin',
    nav: [
      { to: '/admin', label: 'Reports', end: true },
    ],
  },
}

export const roleOf = (pathname) => {
  const first = pathname.split('/')[1]
  return ROLES[first] ? first : null
}
