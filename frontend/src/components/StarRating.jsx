import { hasRating } from '../api'

export default function StarRating({ rating, size = 24, showText = true }) {
  const isRated = hasRating(rating)
  const ratingValue = isRated ? Number(rating) : 0
  const fullStars = Math.floor(ratingValue)
  const hasHalfStar = ratingValue % 1 >= 0.5

  return (
    <div className="star-rating" data-rating={ratingValue} title={isRated ? `${ratingValue.toFixed(1)} out of 5` : 'Not rated yet'}>
      <div className="stars" style={{ '--star-size': `${size}px` }}>
        {[1, 2, 3, 4, 5].map((star) => {
          let fillClass = 'empty'
          if (star <= fullStars) {
            fillClass = 'full'
          } else if (star === fullStars + 1 && hasHalfStar) {
            fillClass = 'half'
          }

          return (
            <svg
              key={star}
              className={`star star-${fillClass}`}
              viewBox="0 0 24 24"
              width={size}
              height={size}
              xmlns="http://www.w3.org/2000/svg"
            >
              {/* Background (empty) star layer */}
              <path
                className="star-background"
                d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"
              />

              {/* Foreground (filled) star layer - clipped */}
              <defs>
                {fillClass === 'half' && (
                  <clipPath id={`half-clip-${star}`}>
                    <rect x="0" y="0" width="50%" height="100%" />
                  </clipPath>
                )}
                {fillClass === 'full' && (
                  <clipPath id={`full-clip-${star}`}>
                    <rect x="0" y="0" width="100%" height="100%" />
                  </clipPath>
                )}
              </defs>

              {fillClass !== 'empty' && (
                <path
                  className="star-foreground"
                  d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"
                  clipPath={fillClass === 'half' ? `url(#half-clip-${star})` : (fillClass === 'full' ? `url(#full-clip-${star})` : 'none')}
                />
              )}
            </svg>
          )
        })}
      </div>
      {showText && (
        <span className="rating-text">
          {isRated ? `${ratingValue.toFixed(1)}/5` : 'Not rated'}
        </span>
      )}
    </div>
  )
}
