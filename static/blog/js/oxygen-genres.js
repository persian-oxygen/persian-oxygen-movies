document.addEventListener("DOMContentLoaded", function () {

    const slider = document.getElementById("oxygenGenreSlider");

    const prevButton = document.querySelector(
        ".oxygen-genre-slider-prev"
    );

    const nextButton = document.querySelector(
        ".oxygen-genre-slider-next"
    );

    if (!slider) {
        return;
    }

    const scrollAmount = 500;

    if (prevButton) {
        prevButton.addEventListener("click", function () {
            slider.scrollBy({
                left: -scrollAmount,
                behavior: "smooth"
            });
        });
    }

    if (nextButton) {
        nextButton.addEventListener("click", function () {
            slider.scrollBy({
                left: scrollAmount,
                behavior: "smooth"
            });
        });
    }

});

