/* =========================================================
   PERSIAN OXYGEN
   TV SHOWS PAGE
   FULL MOVIE DEMO PLAYER
   ========================================================= */

document.addEventListener(
    'DOMContentLoaded',
    function () {

        const page =
            document.querySelector(
                '.oxygen-tv-page'
            );

        if (!page) {
            return;
        }


        /* =====================================================
           ELEMENTS
           ===================================================== */

        const demoArea =
            document.getElementById(
                'oxygenTvDemoArea'
            );

        const demoPlayer =
            document.getElementById(
                'oxygenTvDemoPlayer'
            );

        const backdrop =
            document.getElementById(
                'oxygenTvDemoBackdrop'
            );

        const video =
            document.getElementById(
                'oxygenTvDemoVideo'
            );

        const source =
            document.getElementById(
                'oxygenTvDemoSource'
            );

        const playButton =
            document.getElementById(
                'oxygenTvDemoPlay'
            );

        const demoTitle =
            document.getElementById(
                'oxygenTvDemoTitle'
            );

        const demoType =
            document.getElementById(
                'oxygenTvDemoType'
            );

        const demoYear =
            document.getElementById(
                'oxygenTvDemoYear'
            );

        const demoAge =
            document.getElementById(
                'oxygenTvDemoAge'
            );

        const demoScore =
            document.getElementById(
                'oxygenTvDemoScore'
            );

        const demoVotes =
            document.getElementById(
                'oxygenTvDemoVotes'
            );

        const starsFilled =
            document.getElementById(
                'oxygenTvDemoStarsFilled'
            );


        const cards =
            Array.from(
                document.querySelectorAll(
                    '.oxygen-tv-card'
                )
            );


        /* =====================================================
           SAFETY CHECK
           ===================================================== */

        if (
            !demoArea ||
            !demoPlayer ||
            !backdrop ||
            !video ||
            !source ||
            !playButton ||
            !demoTitle ||
            !demoType ||
            !demoYear ||
            !demoAge ||
            !demoScore ||
            !demoVotes ||
            !starsFilled
        ) {
            return;
        }


        /* =====================================================
           DEMO SETTINGS
           
           Each selected section is approximately 30 seconds.
           ===================================================== */

        const DEMO_SEGMENT_LENGTH = 30;


        let demoSegments = [];

        let currentSegment = 0;

        let currentDemoUrl = '';

        let currentBackdropUrl = '';


        /* =====================================================
           RATING
           ===================================================== */

        function updateStars(rating) {

            let numericRating =
                parseFloat(
                    rating || '0'
                );

            if (
                Number.isNaN(
                    numericRating
                )
            ) {
                numericRating = 0;
            }

            numericRating =
                Math.max(
                    0,
                    Math.min(
                        10,
                        numericRating
                    )
                );

            const percentage =
                (
                    numericRating / 10
                ) * 100;

            starsFilled.style.width =
                percentage + '%';
        }


        /* =====================================================
           META
           ===================================================== */

        function setMetaText(
            element,
            value
        ) {

            if (
                value === null ||
                value === undefined ||
                value === ''
            ) {

                element.textContent = '';

                element.hidden = true;

                return;
            }

            element.textContent =
                value;

            element.hidden =
                false;
        }


        /* =====================================================
           SHOW BACKDROP
           ===================================================== */

        function showBackdrop() {

            demoPlayer.classList.remove(
                'is-playing'
            );

            backdrop.classList.add(
                'is-visible'
            );

            video.classList.remove(
                'is-visible'
            );

            playButton.textContent =
                '▶';

        }


        /* =====================================================
           SHOW VIDEO
           ===================================================== */

        function showVideo() {

            demoPlayer.classList.add(
                'is-playing'
            );

            backdrop.classList.remove(
                'is-visible'
            );

            video.classList.add(
                'is-visible'
            );

            playButton.textContent =
                '▶';

        }


        /* =====================================================
           RESET PLAYER
           ===================================================== */

        function resetPlayer() {

            video.pause();

            demoSegments = [];

            currentSegment = 0;

            showBackdrop();

        }


        /* =====================================================
           CREATE THREE DEMO SEGMENTS
           
           Example for a 2 hour movie:

           00:00 - 00:30
           around middle - 30 seconds
           last 30 seconds
           ===================================================== */

        function createDemoSegments() {

            const duration =
                video.duration;

            if (
                !Number.isFinite(
                    duration
                ) ||
                duration <= 0
            ) {

                demoSegments = [];

                return;
            }


            const segmentLength =
                Math.min(
                    DEMO_SEGMENT_LENGTH,
                    duration / 3
                );


            /* -------------------------------------------------
               VERY SHORT VIDEO
               ------------------------------------------------- */

            if (
                duration <=
                DEMO_SEGMENT_LENGTH * 3
            ) {

                const third =
                    duration / 3;

                demoSegments = [

                    {
                        start: 0,

                        end: third
                    },

                    {
                        start: third,

                        end: third * 2
                    },

                    {
                        start: third * 2,

                        end: duration
                    }

                ];

                return;
            }


            /* -------------------------------------------------
               NORMAL FULL-LENGTH MOVIE
               ------------------------------------------------- */

            const middleStart =
                Math.max(
                    segmentLength,
                    (duration / 2) -
                    (segmentLength / 2)
                );


            const middleEnd =
                Math.min(
                    duration -
                    segmentLength,
                    middleStart +
                    segmentLength
                );


            const endingStart =
                Math.max(
                    0,
                    duration -
                    segmentLength
                );


            demoSegments = [

                /* Beginning */

                {
                    start: 0,

                    end: segmentLength
                },


                /* Middle */

                {
                    start: middleStart,

                    end: middleEnd
                },


                /* Ending */

                {
                    start: endingStart,

                    end: duration
                }

            ];

        }


        /* =====================================================
           START CURRENT SEGMENT
           ===================================================== */

        function startCurrentSegment(
            continueFromCurrentPosition = false
        ) {

            if (
                !demoSegments.length
            ) {
                return;
            }


            const segment =
                demoSegments[
                    currentSegment
                ];


            if (!segment) {
                return;
            }


            /*
             * If continuing after Pause,
             * DO NOT change currentTime.
             *
             * This is what makes the video
             * continue exactly where it stopped.
             */

            if (
                !continueFromCurrentPosition
            ) {

                try {

                    video.currentTime =
                        segment.start;

                } catch (error) {

                    return;
                }

            }


            const playPromise =
                video.play();


            if (
                playPromise !== undefined
            ) {

                playPromise.catch(
                    function () {

                        showBackdrop();

                    }
                );

            }

        }


        /* =====================================================
           LOAD MOVIE DEMO
           ===================================================== */

        function loadDemo(card) {

            if (!card) {
                return;
            }


            const demoUrl =
                card.dataset.videoUrl ||
                '';


            const backdropUrl =
                card.dataset.backdropUrl ||
                '';


            const title =
                card.dataset.title ||
                '';


            const type =
                card.dataset.type ||
                '';


            const year =
                card.dataset.year ||
                '';


            const age =
                card.dataset.age ||
                '';


            const rating =
                card.dataset.rating ||
                '0';


            const ratingCount =
                card.dataset.ratingCount ||
                '0';


            /* =================================================
               STOP PREVIOUS MOVIE
               ================================================= */

            video.pause();

            video.removeAttribute(
                'src'
            );

            source.removeAttribute(
                'src'
            );

            video.load();


            currentDemoUrl =
                demoUrl;

            currentBackdropUrl =
                backdropUrl;

            demoSegments = [];

            currentSegment = 0;


            /* =================================================
               BACKDROP
               ================================================= */

            if (backdropUrl) {

                backdrop.src =
                    backdropUrl;

                backdrop.classList.add(
                    'is-visible'
                );

            } else {

                backdrop.removeAttribute(
                    'src'
                );

                backdrop.classList.add(
                    'is-visible'
                );

            }


            /* =================================================
               MOVIE INFORMATION
               ================================================= */

            demoTitle.textContent =
                title;


            setMetaText(
                demoType,
                type
            );


            setMetaText(
                demoYear,
                year
            );


            setMetaText(
                demoAge,
                age
            );


            /* =================================================
               SCORE
               ================================================= */

            const numericRating =
                parseFloat(
                    rating || '0'
                );


            const safeRating =
                Number.isNaN(
                    numericRating
                )
                    ? 0
                    : numericRating;


            demoScore.textContent =
                safeRating.toFixed(1) +
                '/10';


            demoVotes.textContent =
                ratingCount +
                ' votes';


            updateStars(
                safeRating
            );


            /* =================================================
               NO VIDEO
               ================================================= */

            if (!demoUrl) {

                playButton.hidden =
                    true;

                video.classList.remove(
                    'is-visible'
                );

                demoPlayer.classList.remove(
                    'is-playing'
                );

                demoArea.hidden =
                    false;

                return;
            }


            /* =================================================
               VIDEO EXISTS
               ================================================= */

            playButton.hidden =
                false;


            /*
             * Important:
             *
             * We only load the video.
             * We DO NOT play it.
             *
             * Therefore backdrop remains visible
             * before the user presses Play.
             */

            source.src =
                demoUrl;

            video.load();


            showBackdrop();


            /* =================================================
               SHOW DEMO AREA
               ================================================= */

            demoArea.hidden =
                false;


            /* =================================================
               SCROLL TO DEMO
               ================================================= */

            window.requestAnimationFrame(
                function () {

                    demoArea.scrollIntoView(
                        {
                            behavior: 'smooth',
                            block: 'start'
                        }
                    );

                }
            );

        }


        /* =====================================================
           CARD CLICK
           ===================================================== */

        cards.forEach(
            function (card) {

                const button =
                    card.querySelector(
                        '.oxygen-tv-card-button'
                    );

                if (!button) {
                    return;
                }


                button.addEventListener(
                    'click',
                    function () {

                        loadDemo(
                            card
                        );

                    }
                );

            }
        );


        /* =====================================================
           VIDEO METADATA
           ===================================================== */

        video.addEventListener(
            'loadedmetadata',
            function () {

                if (!currentDemoUrl) {
                    return;
                }


                createDemoSegments();


                currentSegment = 0;


                /*
                 * Keep backdrop visible.
                 *
                 * Video has loaded but has NOT
                 * started playing.
                 */

                showBackdrop();

            }
        );


        /* =====================================================
           PLAY BUTTON
           ===================================================== */

        playButton.addEventListener(
            'click',
            function () {

                if (!currentDemoUrl) {
                    return;
                }


                /* ---------------------------------------------
                   PLAY
                   --------------------------------------------- */

                if (
                    video.paused
                ) {

                    /*
                     * If demo has completely finished,
                     * restart from first section.
                     */

                    if (
                        video.ended ||
                        currentSegment >=
                        demoSegments.length
                    ) {

                        currentSegment =
                            0;

                        showVideo();

                        startCurrentSegment(
                            false
                        );

                        return;
                    }


                    /*
                     * First Play
                     *
                     * Start from the beginning
                     * of the current segment.
                     */

                    if (
                        video.currentTime === 0
                    ) {

                        showVideo();

                        startCurrentSegment(
                            false
                        );

                        return;
                    }


                    /*
                     * Resume after Pause.
                     *
                     * Keep EXACT currentTime.
                     */

                    showVideo();

                    startCurrentSegment(
                        true
                    );

                }


                /* ---------------------------------------------
                   PAUSE
                   --------------------------------------------- */

                else {

                    video.pause();

                    showBackdrop();

                }

            }
        );


        /* =====================================================
           VIDEO PLAY
           ===================================================== */

        video.addEventListener(
            'play',
            function () {

                showVideo();

            }
        );


        /* =====================================================
           VIDEO PAUSE
           ===================================================== */

        video.addEventListener(
            'pause',
            function () {

                /*
                 * Do not reset currentTime.
                 *
                 * This is important because
                 * Play must resume from the same point.
                 */

                showBackdrop();

            }
        );


        /* =====================================================
           TIME UPDATE
           
           Detect the end of each selected section.
           ===================================================== */

        video.addEventListener(
            'timeupdate',
            function () {

                if (
                    !demoSegments.length
                ) {
                    return;
                }


                const segment =
                    demoSegments[
                        currentSegment
                    ];


                if (!segment) {
                    return;
                }


                /*
                 * Only move to the next section
                 * when the current section reaches
                 * its ending time.
                 */

                if (
                    video.currentTime >=
                    segment.end - 0.15
                ) {


                    /* -----------------------------------------
                       NEXT SECTION
                       ----------------------------------------- */

                    if (
                        currentSegment <
                        demoSegments.length - 1
                    ) {

                        currentSegment += 1;


                        const nextSegment =
                            demoSegments[
                                currentSegment
                            ];


                        try {

                            video.currentTime =
                                nextSegment.start;

                        } catch (error) {

                            return;
                        }


                        const playPromise =
                            video.play();


                        if (
                            playPromise !==
                            undefined
                        ) {

                            playPromise.catch(
                                function () {}
                            );

                        }

                    }


                    /* -----------------------------------------
                       DEMO FINISHED
                       ----------------------------------------- */

                    else {

                        video.pause();


                        currentSegment =
                            demoSegments.length;


                        showBackdrop();

                    }

                }

            }
        );


        /* =====================================================
           VIDEO ENDED
           ===================================================== */

        video.addEventListener(
            'ended',
            function () {

                currentSegment =
                    demoSegments.length;

                showBackdrop();

            }
        );


        /* =====================================================
           VIDEO CLICK
           
           Clicking the video itself toggles
           Play / Pause.
           ===================================================== */

        video.addEventListener(
            'click',
            function () {

                if (!currentDemoUrl) {
                    return;
                }


                if (
                    video.paused
                ) {

                    /*
                     * Finished demo:
                     * restart from beginning.
                     */

                    if (
                        video.ended ||
                        currentSegment >=
                        demoSegments.length
                    ) {

                        currentSegment =
                            0;

                        showVideo();

                        startCurrentSegment(
                            false
                        );

                        return;
                    }


                    /*
                     * Resume exactly from
                     * currentTime.
                     */

                    showVideo();

                    startCurrentSegment(
                        true
                    );

                } else {

                    video.pause();

                    showBackdrop();

                }

            }
        );


        /* =====================================================
           INITIAL STATE
           ===================================================== */

        demoArea.hidden =
            true;

        demoPlayer.classList.remove(
            'is-playing'
        );

        backdrop.classList.remove(
            'is-visible'
        );

        video.classList.remove(
            'is-visible'
        );

        playButton.textContent =
            '▶';

    }
);

