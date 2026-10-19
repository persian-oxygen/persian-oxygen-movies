/* =========================================================
   PERSIAN OXYGEN
   MOVIES PAGE
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    const moviesPage =
        document.querySelector(".oxygen-movies-page");

    if (!moviesPage) {
        return;
    }


    /* =====================================================
       ELEMENTS
       ===================================================== */

    const heroSlides = Array.from(
        document.querySelectorAll(
            ".oxygen-movies-hero-slide"
        )
    );

    const movieCards = Array.from(
        document.querySelectorAll(
            ".oxygen-movie-card"
        )
    );

    const recommendedTrack =
        document.querySelector(
            ".oxygen-movies-track"
        );


    if (!heroSlides.length) {
        return;
    }


    let currentHeroIndex = 0;

    let autoPlayTimer = null;

    let currentCardStart = 0;


    /* =====================================================
       GET BACKDROP
       ===================================================== */

    function getMovieBackground(slide) {

        if (!slide) {
            return "";
        }

        return (
            slide.dataset.backdrop ||
            ""
        ).trim();
    }


    /* =====================================================
       SET FULL PAGE BACKGROUND
       ===================================================== */

    function setFullPageBackground(slide) {

        const background =
            getMovieBackground(slide);

        if (!background) {
            return;
        }

        /*
         * The backdrop belongs to the whole
         * Movies page, not just the Hero.
         */

        moviesPage.style.backgroundImage =
            `url("${background}")`;
    }


    /* =====================================================
       DATABASE RATING → FIVE STARS
       ===================================================== */

    function updateStars(slide) {

        const stars =
            slide.querySelector(
                ".oxygen-movies-stars"
            );

        if (!stars) {
            return;
        }

        const filledStars =
            slide.querySelector(
                ".oxygen-movies-stars-filled"
            );

        if (!filledStars) {
            return;
        }


        let rating =
            parseFloat(
                stars.dataset.rating
            );


        if (Number.isNaN(rating)) {
            rating = 0;
        }


        /*
         * Database rating is /10.
         *
         * 10  = 100%
         * 9   = 90%
         * 8.5 = 85%
         * 7.2 = 72%
         */

        rating =
            Math.max(
                0,
                Math.min(
                    10,
                    rating
                )
            );


        filledStars.style.width =
            `${rating * 10}%`;
    }


    /* =====================================================
       ACTIVE RECOMMENDED CARD
       ===================================================== */

    function setActiveCard(slug) {

        movieCards.forEach(
            function (card) {

                const isActive =
                    card.dataset.movieSlug === slug;

                card.classList.toggle(
                    "is-active",
                    isActive
                );

            }
        );
    }


    /* =====================================================
       VISIBLE CARD COUNT
       ===================================================== */

    function getVisibleCardCount() {

        if (window.innerWidth <= 480) {
            return 1;
        }

        if (window.innerWidth <= 700) {
            return 2;
        }

        if (window.innerWidth <= 1050) {
            return 3;
        }

        return 5;
    }


    /* =====================================================
       RECOMMENDED POSITION
       ===================================================== */

    function updateRecommendedPosition() {

        if (
            !recommendedTrack ||
            !movieCards.length
        ) {
            return;
        }


        const visibleCount =
            getVisibleCardCount();


        const maxStart =
            Math.max(
                0,
                movieCards.length -
                visibleCount
            );


        if (
            currentCardStart >
            maxStart
        ) {
            currentCardStart = 0;
        }


        const firstCard =
            movieCards[0];

        if (!firstCard) {
            return;
        }


        const cardWidth =
            firstCard.getBoundingClientRect()
                .width;


        const styles =
            window.getComputedStyle(
                recommendedTrack
            );


        const gap =
            parseFloat(
                styles.gap || "0"
            );


        const distance =
            currentCardStart *
            (cardWidth + gap);


        recommendedTrack.style.transform =
            `translateX(-${distance}px)`;
    }


    /* =====================================================
       SHOW MOVIE
       ===================================================== */

    function showMovie(
        index,
        restartTimer = true
    ) {

        if (!heroSlides.length) {
            return;
        }


        if (index < 0) {
            index =
                heroSlides.length - 1;
        }


        if (
            index >=
            heroSlides.length
        ) {
            index = 0;
        }


        currentHeroIndex = index;


        heroSlides.forEach(
            function (slide, slideIndex) {

                slide.classList.toggle(
                    "is-active",
                    slideIndex ===
                    currentHeroIndex
                );

            }
        );


        const activeSlide =
            heroSlides[
                currentHeroIndex
            ];


        /*
         * THIS is the important part:
         * change the background of the
         * ENTIRE Movies page.
         */

        setFullPageBackground(
            activeSlide
        );


        updateStars(
            activeSlide
        );


        const slug =
            activeSlide.dataset.movieSlug;


        setActiveCard(
            slug
        );


        moveRecommendedToMovie(
            slug
        );


        if (restartTimer) {
            restartAutoPlay();
        }
    }


    /* =====================================================
       FIND MOVIE
       ===================================================== */

    function findMovieIndex(slug) {

        return heroSlides.findIndex(
            function (slide) {

                return (
                    slide.dataset.movieSlug ===
                    slug
                );

            }
        );
    }


    /* =====================================================
       MOVE RECOMMENDED TO MOVIE
       ===================================================== */

    function moveRecommendedToMovie(slug) {

        if (!movieCards.length) {
            return;
        }


        const movieIndex =
            movieCards.findIndex(
                function (card) {

                    return (
                        card.dataset.movieSlug ===
                        slug
                    );

                }
            );


        if (movieIndex === -1) {
            return;
        }


        const visibleCount =
            getVisibleCardCount();


        if (
            movieIndex <
            currentCardStart
        ) {

            currentCardStart =
                movieIndex;

        } else if (
            movieIndex >=
            currentCardStart +
            visibleCount
        ) {

            currentCardStart =
                movieIndex -
                visibleCount +
                1;
        }


        updateRecommendedPosition();
    }


    /* =====================================================
       CLICK MOVIE CARD
       ===================================================== */

    movieCards.forEach(
        function (card) {

            card.addEventListener(
                "click",
                function (event) {

                    const slug =
                        card.dataset.movieSlug;


                    const heroIndex =
                        findMovieIndex(
                            slug
                        );


                    /*
                     * First click selects movie.
                     */

                    if (
                        heroIndex !== -1 &&
                        currentHeroIndex !==
                        heroIndex
                    ) {

                        event.preventDefault();

                        showMovie(
                            heroIndex,
                            true
                        );

                        return;
                    }


                    /*
                     * If it is already active,
                     * the normal href opens the
                     * movie detail page.
                     */

                }
            );

        }
    );


    /* =====================================================
       AUTO HERO ROTATION
       ===================================================== */

    function restartAutoPlay() {

        if (autoPlayTimer) {

            clearInterval(
                autoPlayTimer
            );
        }


        if (
            heroSlides.length <= 1
        ) {
            return;
        }


        autoPlayTimer =
            setInterval(
                function () {

                    showMovie(
                        currentHeroIndex + 1,
                        false
                    );

                },
                6000
            );
    }


    /* =====================================================
       AUTO RECOMMENDED ROTATION
       ===================================================== */

    let recommendedTimer = null;


    function restartRecommendedRotation() {

        if (recommendedTimer) {

            clearInterval(
                recommendedTimer
            );
        }


        if (
            movieCards.length <=
            getVisibleCardCount()
        ) {
            return;
        }


        recommendedTimer =
            setInterval(
                function () {

                    const visibleCount =
                        getVisibleCardCount();


                    const maxStart =
                        Math.max(
                            0,
                            movieCards.length -
                            visibleCount
                        );


                    if (
                        currentCardStart >=
                        maxStart
                    ) {

                        currentCardStart = 0;

                    } else {

                        currentCardStart++;
                    }


                    updateRecommendedPosition();

                },
                3500
            );
    }


    /* =====================================================
       INITIALIZE
       ===================================================== */

    showMovie(
        0,
        false
    );


    updateRecommendedPosition();

    restartAutoPlay();

    restartRecommendedRotation();


    /* =====================================================
       RESIZE
       ===================================================== */

    window.addEventListener(
        "resize",
        function () {

            updateRecommendedPosition();

            restartRecommendedRotation();

        }
    );

});

