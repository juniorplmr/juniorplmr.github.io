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
