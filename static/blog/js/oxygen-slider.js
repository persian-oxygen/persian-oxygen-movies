/* =========================================================
   PERSIAN OXYGEN
   HERO SLIDER
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {
    const heroWrapper = document.querySelector(".oxygen-hero-wrapper");
    const hero = document.querySelector(".oxygen-hero");

    if (!heroWrapper || !hero) {
        return;
    }
    const heroSlides = Array.from(
        document.querySelectorAll(".oxygen-hero-slide")
    );
    const heroDots = Array.from(
        document.querySelectorAll(".oxygen-hero-dot")
    );
    const leftArrow = document.querySelector(
        ".oxygen-hero-arrow-left"
    );
    const rightArrow = document.querySelector(
        ".oxygen-hero-arrow-right"
    );

    if (heroSlides.length === 0) {
        return;
    }


    /* =====================================================
       CURRENT SLIDE
       ===================================================== */

    let currentHeroSlide = 0;

    /* =====================================================
       CREATE SIDE PREVIEWS
       ===================================================== */

    const previousPreview = document.createElement("div");
    previousPreview.className =
        "oxygen-hero-side oxygen-hero-side-prev";
    const nextPreview = document.createElement("div");
    nextPreview.className =
        "oxygen-hero-side oxygen-hero-side-next";
    heroWrapper.insertBefore(
        previousPreview,
        hero
    );
    heroWrapper.appendChild(
        nextPreview
    );


    /* =====================================================
       GET BACKGROUND IMAGE
       ===================================================== */
    function getSlideBackground(slide) {
        const background =
            slide.querySelector(
                ".oxygen-hero-background"
            );
        if (!background) {
            return "";
        }
        return background.style.backgroundImage;
    }


    /* =====================================================
       UPDATE SIDE PREVIEWS
       ===================================================== */

    function updateSidePreviews() {
        if (heroSlides.length === 1) {
            previousPreview.style.backgroundImage =
                getSlideBackground(heroSlides[0]);
            nextPreview.style.backgroundImage =
                getSlideBackground(heroSlides[0]);
            previousPreview.classList.add("single");
            nextPreview.classList.add("single");
            return;
        }


        const previousIndex =
            (currentHeroSlide - 1 + heroSlides.length)
            % heroSlides.length;

        const nextIndex =
            (currentHeroSlide + 1)
            % heroSlides.length;

        previousPreview.style.backgroundImage =
            getSlideBackground(
                heroSlides[previousIndex]
            );

        nextPreview.style.backgroundImage =
            getSlideBackground(
                heroSlides[nextIndex]
            );

        previousPreview.classList.remove("single");
        nextPreview.classList.remove("single");
    }


    /* =====================================================
       UPDATE DOTS
       ===================================================== */

    function updateDots() {
        heroDots.forEach(function (dot, index) {
            dot.classList.toggle(
                "active",
                index === currentHeroSlide
            );
        });
    }


    /* =====================================================
       SHOW SLIDE
       ===================================================== */

    function showHeroSlide(index, direction = 0) {
        if (heroSlides.length === 0) {
            return;
        }


        /* ---------------------------------------------
           LOOP
           --------------------------------------------- */

        if (index >= heroSlides.length) {
            currentHeroSlide = 0;
        } else if (index < 0) {
            currentHeroSlide =
                heroSlides.length - 1;
        } else {
            currentHeroSlide = index;
        }


        /* ---------------------------------------------
           ACTIVE SLIDE
           --------------------------------------------- */

        heroSlides.forEach(function (slide, slideIndex) {
            slide.classList.remove("active");
            slide.classList.remove("hero-slide-enter-right");
            slide.classList.remove("hero-slide-enter-left");
            slide.classList.remove("hero-slide-exit-right");
            slide.classList.remove("hero-slide-exit-left");

            if (slideIndex === currentHeroSlide) {
                slide.classList.add("active");
                if (direction > 0) {
                    slide.classList.add(
                        "hero-slide-enter-right"
                    );
                } else if (direction < 0) {
                    slide.classList.add(
                        "hero-slide-enter-left"
                    );
                }
            }
        });


        /* ---------------------------------------------
           DOTS
           --------------------------------------------- */
        updateDots();
        /* ---------------------------------------------
           SIDE BACKGROUNDS
           --------------------------------------------- */
        updateSidePreviews();
    }


    /* =====================================================
       NEXT SLIDE
       ===================================================== */
    function nextHeroSlide() {
        showHeroSlide(
            currentHeroSlide + 1,
            1
        );
    }


    /* =====================================================
       PREVIOUS SLIDE
       ===================================================== */
    function previousHeroSlide() {
        showHeroSlide(
            currentHeroSlide - 1,
            -1
        );
    }


    /* =====================================================
       DOT CLICK
       ===================================================== */
    heroDots.forEach(function (dot, index) {
        dot.addEventListener(
            "click",
            function () {
                if (index === currentHeroSlide) {
                    return;
                }
                const direction =
                    index > currentHeroSlide
                        ? 1
                        : -1;
                showHeroSlide(
                    index,
                    direction
                );
            }
        );
    });


    /* =====================================================
       ARROWS
       ===================================================== */
    if (leftArrow) {
        leftArrow.addEventListener(
            "click",
            function () {
                previousHeroSlide();
            }
        );
    }


    if (rightArrow) {
        rightArrow.addEventListener(
            "click",
            function () {
                nextHeroSlide();
            }
        );
    }


    /* =====================================================
       KEYBOARD
       ===================================================== */
    document.addEventListener(
        "keydown",
        function (event) {
            if (event.key === "ArrowLeft") {
                previousHeroSlide();
            }
            else if (event.key === "ArrowRight") {
                nextHeroSlide();
            }
        }
    );


    /* =====================================================
       TOUCH / SWIPE
       ===================================================== */
    let touchStartX = 0;
    let touchEndX = 0;


    hero.addEventListener(
        "touchstart",
        function (event) {
            touchStartX =
                event.changedTouches[0].screenX;
        },
        { passive: true }
    );


    hero.addEventListener(
        "touchend",
        function (event) {
            touchEndX =
                event.changedTouches[0].screenX;
            handleSwipe();
        },
        { passive: true }
    );


    function handleSwipe() {
        const swipeDistance =
            touchEndX - touchStartX;
        if (Math.abs(swipeDistance) < 50) {
            return;
        }

        if (swipeDistance < 0) {
            nextHeroSlide();
        } else {
            previousHeroSlide();
        }
    }


    /* =====================================================
       INITIALIZE
       ===================================================== */
    showHeroSlide(0);
    /* =====================================================
       AUTO SLIDE
       ===================================================== */
    let autoSlideTimer;
    function startAutoSlide() {
        stopAutoSlide();

        if (heroSlides.length <= 1) {
            return;
        }
        autoSlideTimer =
            setInterval(
                function () {
                    nextHeroSlide();
                },
                7000
            );
    }


    function stopAutoSlide() {
        if (autoSlideTimer) {
            clearInterval(
                autoSlideTimer
            );
        }
    }
    startAutoSlide();

    /* =====================================================
       PAUSE WHILE HOVERING
       ===================================================== */
    heroWrapper.addEventListener(
        "mouseenter",
        function () {
            stopAutoSlide();
        }
    );

    heroWrapper.addEventListener(
        "mouseleave",
        function () {
            startAutoSlide();
        }
    );
});