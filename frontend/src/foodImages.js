import photos from './foodPhotos.json'

// The backend stores image "" for every seed item, so placeholders are matched by name here.
// A real `image` URL from the backend always wins. Anything not listed keeps its generative plate.
const ITEM_PHOTO = {
  'shoyu a good time': 'steves-shoyu',
  "california dreamin'": 'steves-california',
  'toona spicy': 'steves-toona',
  "no swimmin'": 'steves-no-swimmin',
  'spicy musubi bowl': 'steves-musubi',
  "steve's snacker": 'steves-snacker',
  "steve's hawaii fruit tea": 'steves-fruit-tea',
  'pepperoni pizza (10 inch)': 'halfmoon-pepperoni',
  'meat lover (10 inch)': 'halfmoon-meat-lover',
  'vegetarian (10 inch)': 'halfmoon-vegetarian',
  'halfmoon house special (10 inch)': 'halfmoon-house-special',
  'everything pizza (10 inch)': 'halfmoon-everything',
  kelownut: 'specialty-kelownut',
  'glazed donut': 'specialty-glazed-donut',
  'cinnamon bun': 'specialty-cinnamon-bun',
  'carrot cake': 'specialty-carrot-cake',
  'nanaimo bar': 'specialty-nanaimo-bar',
}

const RESTAURANT_PHOTO = {
  "steve's poké bar": 'steves-logo',
  'halfmoon pizzeria': 'halfmoon-logo',
  'bna burger': 'bna-logo',
  'specialty bakery': 'specialty-kelownut',
}

const lookup = (table, name) => photos[table[name?.trim().toLowerCase()]]?.src ?? null

export const itemPhoto = (item) => item.image || lookup(ITEM_PHOTO, item.name)
// A restaurant's own uploaded logo wins; the name table is the fallback.
export const restaurantPhoto = (r) => r.logo || lookup(RESTAURANT_PHOTO, r.name)
export const allPhotos = Object.values(photos)
