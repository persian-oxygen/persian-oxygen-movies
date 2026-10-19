/* =========================================================
   PERSIAN OXYGEN
   LIVE MOVIE SEARCH
   NAVBAR + DASHBOARD
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    const SEARCH_URL = "/search/";
    const MAX_RESULTS = 10;
    const DEBOUNCE_DELAY = 280;


    /* =====================================================
       HELPERS
       ===================================================== */

    function escapeHtml(value) {

        return String(value ?? "")
            .replace(/&/g, "&amp;")
            .replace(/</g, "&lt;")
            .replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;")
            .replace(/'/g, "&#039;");
    }


    function isPersianText(text) {

        return /[\u0600-\u06FF]/.test(text);
    }


    function getMovieTitle(movie, query) {

        if (
            isPersianText(query) &&
            movie.title_fa
        ) {
            return movie.title_fa;
        }

        return (
            movie.title_en ||
            movie.title_fa ||
            "Untitled"
        );
    }


    function formatRating(rating) {

        const value = Number(rating);

        if (!Number.isFinite(value)) {
            return "0/10";
        }

        const formatted = Number.isInteger(value)
            ? String(value)
            : value.toFixed(1);

        return `${formatted}/10`;
    }


    /* =====================================================
       SEARCH INITIALIZER
       ===================================================== */

    function initSearch(options) {

        const wrapper = document.querySelector(
            options.wrapper
        );

        const form = document.getElementById(
            options.form
        );

        const input = document.getElementById(
            options.input
        );

        const panel = document.getElementById(
            options.panel
        );

        /*
         * Navbar:
         * panel and results are different elements.
         *
         * Dashboard:
         * panel and results are the SAME element.
         */

        const results = document.getElementById(
            options.results
        );

        const empty = options.empty
            ? document.getElementById(options.empty)
            : null;

        const loading = options.loading
            ? document.getElementById(options.loading)
            : null;


        /* =================================================
           REQUIRED ELEMENTS
           ================================================= */

        if (
            !wrapper ||
            !form ||
            !input ||
            !panel ||
            !results
        ) {
            return;
        }


        let debounceTimer = null;
        let currentController = null;


        /* =================================================
           OPEN PANEL
           ================================================= */

        function openPanel() {

            panel.hidden = false;

            input.setAttribute(
                "aria-expanded",
                "true"
            );
        }


        /* =================================================
           CLOSE PANEL
           ================================================= */

        function closePanel() {

            panel.hidden = true;

            input.setAttribute(
                "aria-expanded",
                "false"
            );
        }


        /* =================================================
           DASHBOARD MESSAGE
           ================================================= */

        function dashboardMessage(
            text,
            className
        ) {

            results.innerHTML = `
                <div class="${className}">
                    ${escapeHtml(text)}
                </div>
            `;

            openPanel();
        }


        /* =================================================
           SHOW LOADING
           ================================================= */

        function showLoading() {

            openPanel();

            /*
             * Dashboard has only one results element.
             */

            if (options.type === "dashboard") {

                dashboardMessage(
                    "Searching...",
                    "dashboard-search-loading"
                );

                return;
            }


            /*
             * Navbar.
             */

            results.innerHTML = "";

            if (loading) {
                loading.hidden = false;
            }

            if (empty) {
                empty.hidden = true;
            }
        }


        /* =================================================
           HIDE LOADING
           ================================================= */

        function hideLoading() {

            if (loading) {
                loading.hidden = true;
            }
        }


        /* =================================================
           CLEAR SEARCH
           ================================================= */

        function clearSearch() {

            results.innerHTML = "";

            if (empty) {
                empty.hidden = true;
            }

            if (loading) {
                loading.hidden = true;
            }

            closePanel();
        }


        /* =================================================
           RENDER RESULTS
           ================================================= */

        function renderResults(
            movies,
            query
        ) {

            results.innerHTML = "";

            if (empty) {
                empty.hidden = true;
            }


            /*
             * NO RESULTS
             */

            if (
                !Array.isArray(movies) ||
                movies.length === 0
            ) {

                if (options.type === "dashboard") {

                    dashboardMessage(
                        "No results found.",
                        "dashboard-search-empty"
                    );

                } else {

                    if (empty) {
                        empty.hidden = false;
                    }

                    openPanel();
                }

                return;
            }


            /*
             * LIMIT RESULTS
             */

            const limitedMovies =
                movies.slice(
                    0,
                    MAX_RESULTS
                );


            /*
             * CREATE RESULTS
             */

            limitedMovies.forEach(
                function (movie) {

                    const title =
                        escapeHtml(
                            getMovieTitle(
                                movie,
                                query
                            )
                        );


                    const contentType =
                        escapeHtml(
                            movie.content_type || ""
                        );


                    const releaseYear =
                        escapeHtml(
                            movie.release_year || ""
                        );


                    const rating =
                        escapeHtml(
                            formatRating(
                                movie.rating
                            )
                        );


                    const url =
                        movie.url || "#";


                    /* =====================================
                       DASHBOARD RESULT
                       ===================================== */

                    if (
                        options.type === "dashboard"
                    ) {

                        const result =
                            document.createElement("a");


                        result.href = url;

                        result.className =
                            "dashboard-search-result";


                        result.setAttribute(
                            "role",
                            "option"
                        );


                        /*
                         * POSTER
                         */

                        let posterHtml = "";


                        if (movie.poster) {

                            posterHtml = `
                                <div class="dashboard-search-result-poster">
                                    <img
                                        src="${escapeHtml(movie.poster)}"
                                        alt="${title}"
                                        loading="lazy"
                                    >
                                </div>
                            `;

                        } else {

                            posterHtml = `
                                <div class="dashboard-search-result-poster-placeholder">
                                    <i class="fas fa-film"></i>
                                </div>
                            `;
                        }


                        result.innerHTML = `
                            ${posterHtml}

                            <div class="dashboard-search-result-info">

                                <div class="dashboard-search-result-title">
                                    ${title}
                                </div>

                                <div class="dashboard-search-result-meta">

                                    <span>
                                        ${contentType}
                                    </span>

                                    <span>
                                        -
                                    </span>

                                    <span>
                                        ${releaseYear}
                                    </span>

                                </div>

                                <div class="dashboard-search-result-rating">
                                    ${rating}
                                </div>

                            </div>
                        `;


                        results.appendChild(
                            result
                        );


                        return;
                    }


                    /* =====================================
                       NAVBAR RESULT
                       ===================================== */

                    const result =
                        document.createElement("a");


                    result.href = url;

                    result.className =
                        "oxygen-search-result";


                    result.setAttribute(
                        "role",
                        "option"
                    );


                    let posterHtml = "";


                    if (movie.poster) {

                        posterHtml = `
                            <img
                                class="oxygen-search-poster"
                                src="${escapeHtml(movie.poster)}"
                                alt="${title}"
                                loading="lazy"
                            >
                        `;

                    } else {

                        posterHtml = `
                            <div
                                class="oxygen-search-poster-placeholder"
                                aria-hidden="true"
                            >
                                <i class="fas fa-film"></i>
                            </div>
                        `;
                    }


                    result.innerHTML = `
                        ${posterHtml}

                        <div class="oxygen-search-result-info">

                            <div class="oxygen-search-result-title">
                                ${title}
                            </div>

                            <div class="oxygen-search-result-meta">

                                <span>
                                    ${contentType}
                                </span>

                                <span class="oxygen-search-result-dash">
                                    -
                                </span>

                                <span>
                                    ${releaseYear}
                                </span>

                            </div>

                            <div class="oxygen-search-result-rating">
                                ${rating}
                            </div>

                        </div>
                    `;


                    results.appendChild(
                        result
                    );

                }
            );


            openPanel();
        }


        /* =================================================
           PERFORM SEARCH
           ================================================= */

        async function performSearch(query) {

            if (!query) {

                clearSearch();

                return;
            }


            /*
             * CANCEL PREVIOUS REQUEST
             */

            if (currentController) {

                currentController.abort();
            }


            currentController =
                new AbortController();


            showLoading();


            try {

                const url =
                    `${SEARCH_URL}?q=${encodeURIComponent(query)}&ajax=1`;


                const response =
                    await fetch(
                        url,
                        {
                            method: "GET",

                            headers: {
                                "X-Requested-With":
                                    "XMLHttpRequest",

                                "Accept":
                                    "application/json"
                            },

                            signal:
                                currentController.signal
                        }
                    );


                if (!response.ok) {

                    throw new Error(
                        `Search request failed: ${response.status}`
                    );
                }


                const data =
                    await response.json();


                /*
                 * Make sure this is still the
                 * latest request.
                 */

                if (
                    currentController.signal.aborted
                ) {
                    return;
                }


                hideLoading();


                if (
                    !data ||
                    data.success !== true
                ) {

                    if (
                        options.type === "dashboard"
                    ) {

                        dashboardMessage(
                            "No results found.",
                            "dashboard-search-empty"
                        );

                    } else {

                        results.innerHTML = "";

                        if (empty) {
                            empty.hidden = false;
                        }

                        openPanel();
                    }

                    return;
                }


                renderResults(
                    data.results || [],
                    query
                );


            } catch (error) {

                if (
                    error.name === "AbortError"
                ) {
                    return;
                }


                console.error(
                    "Persian Oxygen Search Error:",
                    error
                );


                hideLoading();


                if (
                    options.type === "dashboard"
                ) {

                    dashboardMessage(
                        "Search is temporarily unavailable.",
                        "dashboard-search-empty"
                    );

                } else {

                    results.innerHTML = "";

                    if (empty) {
                        empty.hidden = false;
                    }

                    openPanel();
                }
            }

        }


        /* =================================================
           INPUT
           ================================================= */

        input.addEventListener(
            "input",
            function () {

                const query =
                    input.value.trim();


                clearTimeout(
                    debounceTimer
                );


                if (!query) {

                    if (currentController) {
                        currentController.abort();
                    }

                    clearSearch();

                    return;
                }


                debounceTimer =
                    setTimeout(
                        function () {

                            performSearch(
                                query
                            );

                        },
                        DEBOUNCE_DELAY
                    );

            }
        );


        /* =================================================
           FORM SUBMIT
           ================================================= */

        form.addEventListener(
            "submit",
            function (event) {

                const query =
                    input.value.trim();


                if (!query) {

                    event.preventDefault();

                    clearSearch();

                    return;
                }

                /*
                 * IMPORTANT:
                 *
                 * Enter goes to:
                 *
                 * /search/?q=...
                 *
                 * and opens the full search page.
                 */
            }
        );


        /* =================================================
           FOCUS
           ================================================= */

        input.addEventListener(
            "focus",
            function () {

                const query =
                    input.value.trim();


                /*
                 * If the user has already typed something
                 * and results exist, show them again.
                 */

                if (
                    query &&
                    results.children.length > 0
                ) {

                    openPanel();

                }

            }
        );


        /* =================================================
           ESCAPE
           ================================================= */

        input.addEventListener(
            "keydown",
            function (event) {

                if (
                    event.key === "Escape"
                ) {

                    closePanel();

                    /*
                     * Keep the input focused so the user
                     * can continue typing immediately.
                     */

                    event.preventDefault();
                }

            }
        );


        /* =================================================
           CLICK OUTSIDE
           ================================================= */

        document.addEventListener(
            "mousedown",
            function (event) {

                if (
                    !wrapper.contains(
                        event.target
                    )
                ) {

                    closePanel();

                }

            }
        );


        /* =================================================
           RESULT CLICK
           ================================================= */

        results.addEventListener(
            "click",
            function (event) {

                const result =
                    event.target.closest("a");


                if (result) {

                    closePanel();

                }

            }
        );

    }


    /* =====================================================
       NAVBAR SEARCH
       ===================================================== */

    initSearch({

        type: "navbar",

        wrapper:
            ".oxygen-search-wrapper",

        form:
            "oxygenSearchForm",

        input:
            "oxygenSearchInput",

        panel:
            "oxygenSearchPanel",

        results:
            "oxygenSearchResults",

        empty:
            "oxygenSearchEmpty",

        loading:
            "oxygenSearchLoading"

    });


    /* =====================================================
       DASHBOARD SEARCH
       ===================================================== */

    initSearch({

        type: "dashboard",

        wrapper:
            ".dashboard-search",

        form:
            "dashboardSearchForm",

        input:
            "dashboardSearchInput",

        panel:
            "dashboardSearchResults",

        results:
            "dashboardSearchResults",

        empty:
            null,

        loading:
            null

    });

});

