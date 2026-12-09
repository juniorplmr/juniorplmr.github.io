const reviewTrack = document.querySelector('.review-track');
const reviewControls = document.querySelector('.review-controls');
const reviewDate = new Intl.RelativeTimeFormat('nl-NL', { numeric: 'auto' });

for (const time of reviewTrack.querySelectorAll('time')) {
    const date = Date.parse(time.dateTime);
    if (!Number.isFinite(date)) continue;
    const days = -Math.max(0, Math.floor((Date.now() - date) / 86400000));
    time.textContent = days > -30 ? reviewDate.format(days, 'day')
        : days > -365 ? reviewDate.format(Math.ceil(days / 30), 'month')
        : reviewDate.format(Math.ceil(days / 365), 'year');
}

reviewControls.hidden = false;
reviewControls.addEventListener('click', (event) => {
    const button = event.target.closest('[data-review-step]');
    if (!button) return;
    const card = reviewTrack.firstElementChild;
    if (!card) return;
    const gap = parseFloat(getComputedStyle(reviewTrack).columnGap);
    const behavior = matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';
    reviewTrack.scrollBy({ left: Number(button.dataset.reviewStep) * (card.offsetWidth + gap), behavior });
});

const reviewSection = reviewTrack.closest('.reviews-section');
const reviewPlaceId = reviewSection.dataset.googlePlaceId;
const reviewProgress = reviewSection.querySelector('.review-progress');
const reviewProgressThumb = reviewProgress?.firstElementChild;
const numberFormat = new Intl.NumberFormat('nl-NL');
const ratingFormat = new Intl.NumberFormat('nl-NL', { maximumFractionDigits: 1 });

function updateReviewProgress() {
    if (!reviewProgressThumb) return;
    const { clientWidth, scrollWidth, scrollLeft } = reviewTrack;
    const maxScroll = scrollWidth - clientWidth;
    reviewProgress.hidden = maxScroll < 1;
    if (reviewProgress.hidden) return;

    const offset = Math.max(0, Math.min(scrollLeft, maxScroll));
    reviewProgressThumb.style.width = (clientWidth / scrollWidth * 100) + '%';
    reviewProgressThumb.style.left = (offset / scrollWidth * 100) + '%';
}

if (reviewProgressThumb) {
    reviewTrack.addEventListener('scroll', updateReviewProgress, { passive: true });
    window.addEventListener('resize', updateReviewProgress);
    updateReviewProgress();
}

function reviewElement(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text) element.textContent = text;
    return element;
}

function reviewLink(url, label) {
    const element = reviewElement(url?.startsWith('https://') ? 'a' : 'span', '', label);
    if (element.tagName === 'A') element.href = url;
    return element;
}

function liveStars(rating) {
    const stars = reviewElement('span', 'review-stars review-stars-live');
    stars.setAttribute('role', 'img');
    stars.setAttribute('aria-label', ratingFormat.format(rating) + ' van 5 sterren');
    for (let index = 0; index < 5; index++) {
        const star = reviewElement('span', 'review-star-fill', '★');
        const fill = Math.max(0, Math.min(1, rating - index)) * 100;
        star.style.setProperty('--star-fill', fill + '%');
        star.setAttribute('aria-hidden', 'true');
        stars.append(star);
    }
    return stars;
}

function reviewCard(review) {
    const card = reviewElement('article', 'review-card');
    const header = document.createElement('header');
    const author = review.authorAttribution;
    const avatar = reviewElement('span', 'review-avatar', author.displayName.slice(0, 1).toUpperCase());
    avatar.setAttribute('aria-hidden', 'true');
    const photo = document.createElement('img');
    if (author.photoURI?.startsWith('https://')) {
        photo.className = 'review-avatar review-photo';
        photo.src = author.photoURI;
        photo.alt = '';
        photo.loading = 'lazy';
        photo.addEventListener('error', () => photo.replaceWith(avatar), { once: true });
    }
    const identity = document.createElement('div');
    const name = document.createElement('strong');
    name.append(reviewLink(author.uri, author.displayName));
    identity.append(name);
    if (review.relativePublishTimeDescription) {
        const time = reviewElement('time', '', review.relativePublishTimeDescription);
        if (review.publishTime) time.dateTime = review.publishTime.toISOString();
        identity.append(time);
    }
    const source = reviewLink(review.googleMapsURI, 'Bekijk deze review op Google Maps');
    source.className = 'review-google review-card-source';
    source.textContent = '';
    source.setAttribute('aria-label', 'Bekijk deze review op Google Maps');
    const icon = document.createElement('img');
    icon.src = 'https://cdn.trustindex.io/assets/platform/Google/icon.svg';
    icon.alt = '';
    icon.width = 17;
    icon.height = 17;
    source.append(icon);
    header.append(photo.hasAttribute('src') ? photo : avatar, identity, source);
    card.append(header);
    if (Number.isFinite(review.rating)) {
        const rating = reviewElement('div', 'review-rating');
        const badge = reviewElement('span', 'review-verified', '✓');
        badge.title = 'Review uit Google Maps';
        badge.setAttribute('role', 'img');
        badge.setAttribute('aria-label', 'Review uit Google Maps');
        rating.append(liveStars(review.rating), badge);
        card.append(rating);
    }
    const text = review.text || review.originalText || '';
    if (text.length > 180) {
        const details = document.createElement('details');
        details.append(reviewElement('summary', '', 'Lees verder'), reviewElement('p', 'review-text', text));
        card.append(reviewElement('p', 'review-excerpt review-text', text), details);
    } else if (text) {
        card.append(reviewElement('p', 'review-text', text));
    }
    return card;
}

async function loadLiveReviews() {
    try {
        const { Place } = await google.maps.importLibrary('places');
        const place = new Place({ id: reviewPlaceId });
        await place.fetchFields({ fields: ['reviews', 'rating', 'userRatingCount', 'googleMapsURI', 'googleMapsLinks'] });

        const cards = (place.reviews || [])
            .filter(review => review.authorAttribution?.displayName)
            .map(reviewCard);
        if (!cards.length) return;

        const summary = reviewSection.querySelector('.review-summary');
        const count = summary.querySelector('.review-count');
        const source = summary.querySelector('.review-source');
        const attributions = summary.querySelector('.review-attributions');
        const link = place.googleMapsLinks?.reviewsURI || place.googleMapsURI;
        if (link?.startsWith('https://')) source.href = link;
        const logo = source.querySelector('img');
        logo.src = '/assets/google-maps-attribution.svg';
        logo.alt = 'Google Maps';
        logo.className = 'review-maps-logo';

        const heading = summary.querySelector('h2');
        heading.textContent = place.rating >= 4.5 ? 'UITSTEKEND' : 'Google-reviews';
        const summaryStars = summary.querySelector('.review-stars');
        if (Number.isFinite(place.rating)) summaryStars.replaceWith(liveStars(place.rating));
        else summaryStars.remove();
        count.hidden = !Number.isInteger(place.userRatingCount);
        if (!count.hidden) count.querySelector('strong').textContent = numberFormat.format(place.userRatingCount) + ' recensies';
        for (const attribution of place.attributions || []) {
            if (!attribution.provider) continue;
            if (attributions.childNodes.length) attributions.append(' · ');
            attributions.append(reviewLink(attribution.providerURI, attribution.provider));
        }
        attributions.hidden = !attributions.childNodes.length;

        reviewTrack.replaceChildren(...cards);
        reviewTrack.scrollLeft = 0;
        reviewControls.hidden = cards.length < 2;
        updateReviewProgress();
    } catch (error) {
        console.warn('Google-reviews konden niet live worden geladen.', error);
    }
}

function loadReviewsWhenVisible() {
    if (!('IntersectionObserver' in window)) {
        loadLiveReviews();
        return;
    }
    const observer = new IntersectionObserver(entries => {
        if (!entries.some(entry => entry.isIntersecting)) return;
        observer.disconnect();
        loadLiveReviews();
    }, { rootMargin: '200px' });
    observer.observe(reviewSection);
}

if (reviewPlaceId) {
    if (typeof window.google?.maps?.importLibrary === 'function') loadReviewsWhenVisible();
    else document.addEventListener('tco:maps-ready', loadReviewsWhenVisible, { once: true });
}
