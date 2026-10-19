document.addEventListener('DOMContentLoaded', function () {

    
/* =====================================================
   WATCHLIST — MOVIE DETAIL HEART
   ===================================================== */

const heartButton = document.querySelector(
    ".oxygen-detail-heart[data-watchlist-toggle]"
);

if (heartButton) {
    const movieId = heartButton.dataset.movieId;
    const statusUrl = heartButton.dataset.statusUrl;
    const toggleUrl = heartButton.dataset.toggleUrl;

    const isAuthenticated =
        heartButton.dataset.authenticated === "true";

    function getCsrfToken() {
        // First, try the CSRF token in the comment form.
        const formToken = document.querySelector(
            '#oxygenCommentForm [name="csrfmiddlewaretoken"]'
        )?.value;

        if (formToken) {
            return formToken;
        }

        // Fall back to the CSRF cookie.
        return document.cookie
            .split("; ")
            .find((item) => item.startsWith("csrftoken="))
            ?.split("=")
            .slice(1)
            .join("=") || "";
    }

    function updateHeart(isSaved) {
        heartButton.classList.toggle(
            "is-in-watchlist",
            isSaved
        );

        heartButton.setAttribute(
            "aria-pressed",
            isSaved ? "true" : "false"
        );

        heartButton.setAttribute(
            "aria-label",
            isSaved
                ? "Remove from Watchlist"
                : "Add to Watchlist"
        );

        heartButton.setAttribute(
            "title",
            isSaved
                ? "Remove from Watchlist"
                : "Add to Watchlist"
        );
    }

    function redirectToLogin() {
        const next = encodeURIComponent(
            window.location.pathname + window.location.search
        );

        window.location.href = `/login/?next=${next}`;
    }

    // Restore the current Watchlist state from the database.
    if (isAuthenticated && movieId && statusUrl) {
        const query = new URLSearchParams({
            movie_id: movieId
        });

        fetch(`${statusUrl}?${query.toString()}`, {
            method: "GET",
            credentials: "same-origin",
            headers: {
                "X-Requested-With": "XMLHttpRequest"
            }
        })
            .then((response) => {
                if (!response.ok) {
                    throw new Error(
                        "Could not load Watchlist status."
                    );
                }

                return response.json();
            })
            .then((data) => {
                if (data.ok) {
                    updateHeart(data.in_watchlist);
                }
            })
            .catch((error) => {
                console.error(
                    "Watchlist status error:",
                    error
                );
            });
    }

    heartButton.addEventListener(
        "click",
        async function (event) {
            event.preventDefault();

            if (heartButton.dataset.busy === "true") {
                return;
            }

            // Visitors must sign in before saving a movie.
            if (!isAuthenticated) {
                redirectToLogin();
                return;
            }

            if (!movieId || !toggleUrl) {
                console.error(
                    "Watchlist configuration is incomplete."
                );
                return;
            }

            const csrfToken = getCsrfToken();

            if (!csrfToken) {
                console.error(
                    "CSRF token was not found."
                );

                window.alert(
                    "Unable to update Watchlist. Please refresh the page and try again."
                );
                return;
            }

            heartButton.dataset.busy = "true";
            heartButton.classList.add("is-loading");
            heartButton.setAttribute("aria-busy", "true");

            try {
                const response = await fetch(toggleUrl, {
                    method: "POST",
                    credentials: "same-origin",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": csrfToken,
                        "X-Requested-With": "XMLHttpRequest"
                    },
                    body: JSON.stringify({
                        movie_id: movieId
                    })
                });

                // Django's login_required may redirect an
                // anonymous request to the login HTML page.
                if (
                    response.redirected &&
                    new URL(response.url).pathname.includes("login")
                ) {
                    redirectToLogin();
                    return;
                }

                const contentType =
                    response.headers.get("content-type") || "";

                if (!contentType.includes("application/json")) {
                    throw new Error(
                        "Unexpected server response. Please refresh and try again."
                    );
                }

                const data = await response.json();

                if (!response.ok || !data.ok) {
                    throw new Error(
                        data.error || "Could not update Watchlist."
                    );
                }

                updateHeart(data.in_watchlist);

                // Update Watchlist counters if they exist.
                document.querySelectorAll(
                    "[data-watchlist-count]"
                ).forEach((element) => {
                    element.textContent = data.watchlist_count;
                });

            } catch (error) {
                console.error(
                    "Watchlist update error:",
                    error
                );

                window.alert(
                    error.message ||
                    "Watchlist could not be updated. Please try again."
                );

            } finally {
                heartButton.dataset.busy = "false";
                heartButton.classList.remove("is-loading");
                heartButton.removeAttribute("aria-busy");
            }
        }
    );
}


    /* =========================================================
       TABS
    ========================================================= */

    const tabs = document.querySelectorAll('.oxygen-detail-tab');
    const panels = document.querySelectorAll('.oxygen-tab-panel');

    tabs.forEach(function (tab) {

        tab.addEventListener('click', function () {

            const targetId = this.dataset.tab;

            tabs.forEach(function (item) {
                item.classList.remove('active');
            });

            this.classList.add('active');

            panels.forEach(function (panel) {
                panel.classList.remove('active');
            });

            const targetPanel = document.getElementById(targetId);

            if (targetPanel) {
                targetPanel.classList.add('active');
            }

            const tabsSection =
                document.querySelector('.oxygen-detail-tabs');

            if (tabsSection) {

                tabsSection.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });

            }

        });

    });


    /* =========================================================
       SHARE BUTTON
    ========================================================= */

    const shareButton =
        document.getElementById('oxygenShareButton');

    if (shareButton) {

        shareButton.addEventListener('click', async function () {

            const currentUrl = window.location.href;

            const originalContent =
                shareButton.innerHTML;

            try {

                if (
                    navigator.clipboard &&
                    window.isSecureContext
                ) {

                    await navigator.clipboard.writeText(
                        currentUrl
                    );

                } else {

                    const temporaryTextarea =
                        document.createElement('textarea');

                    temporaryTextarea.value =
                        currentUrl;

                    temporaryTextarea.style.position =
                        'fixed';

                    temporaryTextarea.style.left =
                        '-9999px';

                    temporaryTextarea.style.top = '0';

                    document.body.appendChild(
                        temporaryTextarea
                    );

                    temporaryTextarea.focus();
                    temporaryTextarea.select();

                    document.execCommand('copy');

                    temporaryTextarea.remove();

                }

                shareButton.classList.add('is-copied');

                shareButton.innerHTML = `
                    <span class="oxygen-download-action-content">
                        <span>Copied!</span>
                    </span>
                `;

                setTimeout(function () {

                    shareButton.innerHTML =
                        originalContent;

                    shareButton.classList.remove(
                        'is-copied'
                    );

                }, 1800);

            } catch (error) {

                shareButton.innerHTML = `
                    <span class="oxygen-download-action-content">
                        <span>Copy Failed</span>
                    </span>
                `;

                setTimeout(function () {

                    shareButton.innerHTML =
                        originalContent;

                }, 1800);

            }

        });

    }


    /* =========================================================
       REPORT BROKEN LINK MODAL
    ========================================================= */

    const reportButton =
        document.getElementById('oxygenReportButton');

    const reportModal =
        document.getElementById('oxygenReportModal');

    const closeButton =
        document.getElementById('oxygenReportModalClose');

    const cancelButton =
        document.getElementById('oxygenReportCancel');

    const submitButton =
        document.getElementById('oxygenReportSubmit');

    const reasonInput =
        document.getElementById('oxygenReportReason');


    function openReportModal() {

        if (!reportModal) return;

        reportModal.classList.add('is-open');

        reportModal.setAttribute(
            'aria-hidden',
            'false'
        );

        document.body.classList.add(
            'oxygen-report-modal-open'
        );

        if (reasonInput) {

            reasonInput.value = '';

            setTimeout(function () {
                reasonInput.focus();
            }, 50);

        }

    }


    function closeReportModal() {

        if (!reportModal) return;

        reportModal.classList.remove('is-open');

        reportModal.setAttribute(
            'aria-hidden',
            'true'
        );

        document.body.classList.remove(
            'oxygen-report-modal-open'
        );

    }


    if (reportButton) {
        reportButton.addEventListener(
            'click',
            openReportModal
        );
    }


    if (closeButton) {
        closeButton.addEventListener(
            'click',
            closeReportModal
        );
    }


    if (cancelButton) {
        cancelButton.addEventListener(
            'click',
            closeReportModal
        );
    }


    if (reportModal) {

        reportModal.addEventListener(
            'click',
            function (event) {

                if (event.target === reportModal) {
                    closeReportModal();
                }

            }
        );

    }


    document.addEventListener(
        'keydown',
        function (event) {

            if (
                event.key === 'Escape' &&
                reportModal &&
                reportModal.classList.contains('is-open')
            ) {

                closeReportModal();

            }

        }
    );


    if (submitButton) {

        submitButton.addEventListener(
            'click',
            async function () {

                const reason =
                    reasonInput
                        ? reasonInput.value.trim()
                        : '';

                const movieId =
                    reportButton
                        ? reportButton.dataset.movieId
                        : '';

                const reportUrl =
                    reportButton
                        ? reportButton.dataset.reportUrl
                        : '';

                const csrfTokenElement =
                    reportModal
                        ? reportModal.querySelector(
                            '[name="csrfmiddlewaretoken"]'
                        )
                        : null;

                const csrfToken =
                    csrfTokenElement
                        ? csrfTokenElement.value
                        : '';


                if (!reason) {

                    if (reasonInput) {
                        reasonInput.focus();
                    }

                    return;

                }


                if (
                    !movieId ||
                    !reportUrl ||
                    !csrfToken
                ) {

                    console.error(
                        'Report configuration is incomplete.'
                    );

                    return;

                }


                const originalText =
                    submitButton.textContent;


                submitButton.disabled = true;

                submitButton.textContent =
                    'Submitting...';


                try {

                    const response =
                        await fetch(
                            reportUrl,
                            {
                                method: 'POST',

                                headers: {
                                    'Content-Type':
                                        'application/json',

                                    'X-CSRFToken':
                                        csrfToken,

                                    'X-Requested-With':
                                        'XMLHttpRequest'
                                },

                                body: JSON.stringify({
                                    movie_id: movieId,
                                    message: reason,
                                    page_url:
                                        window.location.href
                                })
                            }
                        );


                    const result =
                        await response.json();


                    if (
                        !response.ok ||
                        !result.success
                    ) {

                        throw new Error(
                            result.message ||
                            'Failed to submit report.'
                        );

                    }


                    submitButton.textContent =
                        'Submitted!';


                    setTimeout(function () {

                        closeReportModal();

                        submitButton.textContent =
                            originalText;

                        submitButton.disabled = false;

                    }, 1000);


                } catch (error) {

                    console.error(
                        'Report submission error:',
                        error
                    );

                    submitButton.textContent =
                        'Failed';


                    setTimeout(function () {

                        submitButton.textContent =
                            originalText;

                        submitButton.disabled = false;

                    }, 1800);

                }

            }
        );

    }


    /* =========================================================
       COMMENTS — APPROVED COMMENTS COUNT
    ========================================================= */

    const approvedCommentsCount =
        document.getElementById(
            'oxygenApprovedCommentsCount'
        );


    function updateApprovedCommentCount() {

        if (!approvedCommentsCount) return;


        const visibleComments =
            document.querySelectorAll(
                '.oxygen-comment-item'
            );


        const count =
            visibleComments.length;


        approvedCommentsCount.textContent =
            count === 1
                ? '1 Comment'
                : `${count} Comments`;

    }


    updateApprovedCommentCount();


    /* =========================================================
       COMMENTS — SPOILER BUTTON
    ========================================================= */

    document
        .querySelectorAll(
            '.oxygen-comment-spoiler-button'
        )
        .forEach(function (button) {

            button.addEventListener(
                'click',
                function () {

                    const content =
                        button.closest(
                            '.oxygen-comment-content'
                        );

                    if (!content) return;


                    content.classList.remove(
                        'oxygen-comment-content-spoiler'
                    );


                    const overlay =
                        button.closest(
                            '.oxygen-comment-spoiler-overlay'
                        );


                    if (overlay) {
                        overlay.remove();
                    }

                }
            );

        });


    /* =========================================================
       COMMENTS — SUBMIT COMMENT
    ========================================================= */

    const commentForm =
        document.getElementById(
            'oxygenCommentForm'
        );


    /*
       This variable stores the 60-second timer.
       Every successful submission clears the
       previous timer and starts a new one.
    */
    let commentMessageTimer = null;


    if (commentForm) {

        commentForm.addEventListener(
            'submit',
            async function (event) {

                event.preventDefault();


                const nameInput =
                    commentForm.querySelector(
                        '[name="name"]'
                    );

                const emailInput =
                    commentForm.querySelector(
                        '[name="email"]'
                    );

                const commentInput =
                    commentForm.querySelector(
                        '[name="comment"]'
                    );

                const spoilerInput =
                    commentForm.querySelector(
                        '[name="contains_spoiler"]'
                    );

                const movieIdInput =
                    commentForm.querySelector(
                        '[name="movie_id"]'
                    );

                const csrfTokenInput =
                    commentForm.querySelector(
                        '[name="csrfmiddlewaretoken"]'
                    );

                const submitCommentButton =
                    commentForm.querySelector(
                        '.oxygen-comment-submit'
                    );

                const statusMessage =
                    document.getElementById(
                        'oxygenCommentMessage'
                    );


                const name =
                    nameInput
                        ? nameInput.value.trim()
                        : '';

                const email =
                    emailInput
                        ? emailInput.value.trim()
                        : '';

                const message =
                    commentInput
                        ? commentInput.value.trim()
                        : '';

                const containsSpoiler =
                    spoilerInput
                        ? spoilerInput.checked
                        : false;

                const movieId =
                    movieIdInput
                        ? movieIdInput.value
                        : '';

                const csrfToken =
                    csrfTokenInput
                        ? csrfTokenInput.value
                        : '';

                const commentUrl =
                    commentForm.dataset.commentUrl;


                /* =====================================================
                   BASIC VALIDATION
                ===================================================== */

                if (!name) {

                    if (statusMessage) {

                        statusMessage.classList.remove(
                            'is-fading'
                        );

                        statusMessage.textContent =
                            'Please enter your name.';

                    }

                    if (nameInput) {
                        nameInput.focus();
                    }

                    return;

                }


                if (!email) {

                    if (statusMessage) {

                        statusMessage.classList.remove(
                            'is-fading'
                        );

                        statusMessage.textContent =
                            'Please enter your email.';

                    }

                    if (emailInput) {
                        emailInput.focus();
                    }

                    return;

                }


                if (!message) {

                    if (statusMessage) {

                        statusMessage.classList.remove(
                            'is-fading'
                        );

                        statusMessage.textContent =
                            'Please write your comment.';

                    }

                    if (commentInput) {
                        commentInput.focus();
                    }

                    return;

                }


                if (
                    !movieId ||
                    !csrfToken ||
                    !commentUrl
                ) {

                    console.error(
                        'Comment configuration is incomplete.'
                    );

                    if (statusMessage) {

                        statusMessage.classList.remove(
                            'is-fading'
                        );

                        statusMessage.textContent =
                            'Unable to submit your comment.';

                    }

                    return;

                }


                const originalButtonText =
                    submitCommentButton
                        ? submitCommentButton.textContent
                        : 'Submit Comment';


                if (submitCommentButton) {

                    submitCommentButton.disabled = true;

                    submitCommentButton.textContent =
                        'Submitting...';

                }


                if (statusMessage) {

                    statusMessage.classList.remove(
                        'is-fading'
                    );

                    statusMessage.textContent = '';

                }


                try {

                    const response =
                        await fetch(
                            commentUrl,
                            {
                                method: 'POST',

                                headers: {
                                    'Content-Type':
                                        'application/json',

                                    'X-CSRFToken':
                                        csrfToken,

                                    'X-Requested-With':
                                        'XMLHttpRequest'
                                },

                                body: JSON.stringify({
                                    movie_id: movieId,
                                    name: name,
                                    email: email,
                                    message: message,
                                    contains_spoiler:
                                        containsSpoiler
                                })
                            }
                        );


                    const result =
                        await response.json();


                    if (
                        !response.ok ||
                        !result.success
                    ) {

                        throw new Error(
                            result.message ||
                            'Failed to submit comment.'
                        );

                    }


                    /* =================================================
                       SUCCESS MESSAGE
                    ================================================= */

                    if (statusMessage) {

                        /*
                           Clear any previous 60-second timer.
                        */
                        if (commentMessageTimer) {

                            clearTimeout(
                                commentMessageTimer
                            );

                            commentMessageTimer = null;

                        }


                        /*
                           Remove fade state in case the
                           previous message was fading.
                        */
                        statusMessage.classList.remove(
                            'is-fading'
                        );


                        /*
                           Exact message requested.
                        */
                        statusMessage.textContent =
                            'Your comment has been submitted and is awaiting moderation.';


                        /*
                           Start a fresh 60-second timer.
                        */
                        commentMessageTimer =
                            setTimeout(
                                function () {

                                    statusMessage.classList.add(
                                        'is-fading'
                                    );


                                    /*
                                       Give the CSS fade
                                       animation time to finish.
                                    */
                                    setTimeout(
                                        function () {

                                            statusMessage.textContent =
                                                '';

                                            statusMessage.classList.remove(
                                                'is-fading'
                                            );

                                        },
                                        500
                                    );


                                    commentMessageTimer =
                                        null;

                                },
                                60000
                            );

                    }


                    /*
                       The submitted comment is pending moderation,
                       so it must NOT immediately increase the
                       approved comments counter.
                    */
                    commentForm.reset();


                    if (submitCommentButton) {

                        submitCommentButton.textContent =
                            'Submitted!';

                    }


                    setTimeout(
                        function () {

                            if (submitCommentButton) {

                                submitCommentButton.textContent =
                                    originalButtonText;

                                submitCommentButton.disabled =
                                    false;

                            }

                        },
                        1800
                    );


                } catch (error) {

                    console.error(
                        'Comment submission error:',
                        error
                    );


                    if (statusMessage) {

                        statusMessage.classList.remove(
                            'is-fading'
                        );

                        statusMessage.textContent =
                            error.message ||
                            'Failed to submit comment.';

                    }


                    if (submitCommentButton) {

                        submitCommentButton.textContent =
                            originalButtonText;

                        submitCommentButton.disabled =
                            false;

                    }

                }

            }
        );

    }


    
/* FAVORITES — MOVIE DETAIL BUTTON */

const favoriteButton = document.querySelector(
    "[data-favorite-toggle]"
);

if (favoriteButton) {
    const movieId = favoriteButton.dataset.movieId;
    const statusUrl = favoriteButton.dataset.statusUrl;
    const toggleUrl = favoriteButton.dataset.toggleUrl;
    const isAuthenticated =
        favoriteButton.dataset.authenticated === "true";

    const favoriteLabel = favoriteButton.querySelector(
        "[data-favorite-label]"
    );

    function updateFavoriteButton(isFavorite) {
        favoriteButton.classList.toggle(
            "is-favorite",
            isFavorite
        );

        favoriteButton.setAttribute(
            "aria-pressed",
            String(isFavorite)
        );

        favoriteButton.setAttribute(
            "aria-label",
            isFavorite ? "Remove from favorites" : "Add to favorites"
        );

        if (favoriteLabel) {
            favoriteLabel.textContent = isFavorite
                ? "Added to favorites"
                : "Add to favorites";
        }

        favoriteButton.title = isFavorite
            ? "Remove from favorites"
            : "Add to favorites";
    }

    function getCsrfToken() {
        const formToken = document.querySelector(
            "[name=csrfmiddlewaretoken]"
        );

        if (formToken && formToken.value) {
            return formToken.value;
        }

        const cookie = document.cookie
            .split("; ")
            .find((item) => item.startsWith("csrftoken="));

        return cookie
            ? decodeURIComponent(cookie.split("=").slice(1).join("="))
            : "";
    }

    async function loadFavoriteStatus() {
        try {
            const url = new URL(statusUrl, window.location.origin);
            url.searchParams.set("movie_id", movieId);

            const response = await fetch(url.toString(), {
                credentials: "same-origin",
                headers: { "X-Requested-With": "XMLHttpRequest" },
            });

            if (!response.ok) return;

            const data = await response.json();

            if (data.ok) {
                updateFavoriteButton(data.is_favorite);
            }
        } catch (error) {
            console.error("Could not load favorite status:", error);
        }
    }

    favoriteButton.addEventListener("click", async function (event) {
        event.preventDefault();

        if (!isAuthenticated) {
            const next = encodeURIComponent(
                window.location.pathname + window.location.search
            );
            window.location.href = `/login/?next=${next}`;
            return;
        }

        if (favoriteButton.classList.contains("is-loading")) return;

        favoriteButton.classList.add("is-loading");

        try {
            const response = await fetch(toggleUrl, {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": getCsrfToken(),
                    "X-Requested-With": "XMLHttpRequest",
                },
                body: JSON.stringify({
                    movie_id: movieId,
                }),
            });

            const data = await response.json();

            if (!response.ok || !data.ok) {
                throw new Error(data.error || "Unable to update favorites.");
            }

            updateFavoriteButton(data.is_favorite);
        } catch (error) {
            console.error("Could not update favorites:", error);
        } finally {
            favoriteButton.classList.remove("is-loading");
        }
    });

    loadFavoriteStatus();
}



    // =========================================================
    // PERSONAL MOVIE RATING
    // =========================================================
    const personalRatingContainer = document.getElementById('personal-rating');
    const personalRatingForm = document.getElementById('personal-rating-form');

    if (personalRatingContainer && personalRatingForm) {
        const ratingMessage = document.getElementById('personal-rating-message');
        const ratingSubmitButton = document.getElementById('personal-rating-submit');

        personalRatingForm.addEventListener('submit', async function (event) {
            event.preventDefault();

            const selectedRating = personalRatingForm.querySelector(
                'input[name="rating"]:checked'
            );

            if (!selectedRating) {
                ratingMessage.textContent = 'Please choose a rating from 1 to 10.';
                ratingMessage.classList.add('is-error');
                ratingMessage.classList.remove('is-success');
                return;
            }

            const csrfInput = personalRatingForm.querySelector(
                '[name="csrfmiddlewaretoken"]'
            );

            if (!csrfInput) {
                ratingMessage.textContent = 'Please refresh the page and try again.';
                ratingMessage.classList.add('is-error');
                ratingMessage.classList.remove('is-success');
                return;
            }

            const originalButtonText = ratingSubmitButton.textContent;

            ratingSubmitButton.disabled = true;
            ratingSubmitButton.textContent = 'Saving...';
            ratingMessage.textContent = 'Saving your rating...';
            ratingMessage.classList.remove('is-error', 'is-success');

            try {
                const response = await fetch(
                    personalRatingContainer.dataset.ratingUrl,
                    {
                        method: 'POST',
                        credentials: 'same-origin',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': csrfInput.value,
                            'X-Requested-With': 'XMLHttpRequest'
                        },
                        body: JSON.stringify({
                            movie_id: Number(personalRatingContainer.dataset.movieId),
                            rating: Number(selectedRating.value)
                        })
                    }
                );

                const data = await response.json();

                if (!response.ok || !data.success) {
                    throw new Error(
                        data.message || 'Unable to save your rating.'
                    );
                }

                ratingMessage.textContent = data.message;
                ratingMessage.classList.add('is-success');
                ratingMessage.classList.remove('is-error');

                ratingSubmitButton.textContent = 'Update Rating';

            } catch (error) {
                ratingMessage.textContent =
                    error.message || 'Something went wrong. Please try again.';

                ratingMessage.classList.add('is-error');
                ratingMessage.classList.remove('is-success');

                ratingSubmitButton.textContent = originalButtonText;

            } finally {
                ratingSubmitButton.disabled = false;
            }
        });
    }

});

