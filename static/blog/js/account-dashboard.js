/* =========================================================
   PERSIAN OXYGEN
   ACCOUNT DASHBOARD — CONTINUE WATCHING CAROUSEL
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {
    const track = document.getElementById("continueTrack");

    if (!track) {
        return;
    }

    const carousel = track.closest(".continue-carousel");

    if (!carousel) {
        return;
    }

    const arrow = carousel.querySelector(
        '.continue-arrow[data-scroll-direction="right"]'
    );

    if (!arrow) {
        return;
    }

    arrow.addEventListener("click", function () {
        const firstCard = track.querySelector(".continue-card");

        if (!firstCard) {
            return;
        }

        const trackStyles = window.getComputedStyle(track);
        const gap = parseFloat(trackStyles.columnGap) || 16;
        const distance = firstCard.getBoundingClientRect().width + gap;

        track.scrollBy({
            left: distance,
            behavior: "smooth"
        });
    });
});

