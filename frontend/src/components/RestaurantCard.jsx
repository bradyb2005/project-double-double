import { Link } from 'react-router-dom'
import StarRating from './StarRating'
import { restaurantPhoto } from '../foodImages'
import { plateFor } from '../plate'


export default function RestaurantCard({ restaurant: r }) {
  const photo = restaurantPhoto(r)
  return (
    <Link className="feature feature--link" to={`/customer/restaurants/${r.id}`}>
      <span className="eyebrow">{r.cuisine ?? 'Restaurant'}</span>
      <h3 className="h3">{r.name}</h3>
      <p className="small muted">
        {r.location.city}, {r.location.province}
      </p>
      <StarRating rating={r.rating} size={20} showText={true} />
      {photo ? (
        <div className={`duo photo-natural${photo.startsWith('/logos/') ? ' restaurant-logo' : ''}`}><img src={photo} alt="" width="900" height="675" loading="lazy" /></div>
      ) : (
        <div className={`plate plate--${plateFor(r.id)}`} aria-hidden="true" />
      )}
    </Link>
  )
}
