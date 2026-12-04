import { formatPrice } from '../api'
import { itemPhoto } from '../foodImages'
import { plateFor } from '../plate'

// `action` is the role-specific control: Add to cart for customers, Edit for owners.
export default function MenuItemRow({ item, category, action }) {
  const available = item.availability !== false
  const photo = itemPhoto(item)
  return (
    <li className="work work--menu" aria-disabled={!available || undefined}>
      {photo ? (
        <div className="duo photo-natural"><img src={photo} alt="" loading="lazy" /></div>
      ) : (
        <div className={`plate plate--${plateFor(category.length + item.id)}`} aria-hidden="true" />
      )}
      <div className="work__body">
        <h4 className="h3 work__title">{item.name}</h4>
        {item.description && <p className="small muted measure">{item.description}</p>}
      </div>
      <div className="work__meta">
        <p className="work__price num">{formatPrice(item.price)}</p>
        {!available && <p className="micro">//Unavailable</p>}
        {action}
      </div>
    </li>
  )
}
