
/* =========================================================
   PERSIAN OXYGEN - LANGUAGE SELECTOR
   First Visit + Navbar Language Switcher
   ========================================================= */

(function () {
    "use strict";

    const STORAGE_KEY = "oxygen_language_selected";

    function getStoredLanguage() {
        try {
            return localStorage.getItem(STORAGE_KEY);
        } catch (error) {
            return null;
        }
    }

    function saveLanguage(language) {
        try {
            localStorage.setItem(STORAGE_KEY, language);
        } catch (error) {
            // Django also stores the selected language.
        }
    }

    function getCookie(name) {
        const prefix = name + "=";

        const item = document.cookie
            .split(";")
            .map(value => value.trim())
            .find(value => value.startsWith(prefix));

        return item
            ? decodeURIComponent(item.slice(prefix.length))
            : null;
    }

    function initializeLanguageSelector() {
        const overlay = document.getElementById(
            "oxygenLanguageOverlay"
        );

        const form = document.getElementById(
            "oxygenLanguageForm"
        );

        const switcher = document.getElementById(
            "oxygenLanguageSwitcher"
        );

        if (!overlay || !form) {
            console.warn(
                "Persian Oxygen: Language modal not found."
            );
            return;
        }

        const buttons = Array.from(
            form.querySelectorAll(
                'button[name="language"]'
            )
        );

        function openLanguageModal() {
            overlay.hidden = false;

            document.body.classList.add(
                "oxygen-language-open"
            );

            buttons.forEach(button => {
                button.disabled = false;
            });

            if (buttons.length) {
                buttons[0].focus({
                    preventScroll: true
                });
            }
        }

        function closeLanguageModal() {
            overlay.hidden = true;

            document.body.classList.remove(
                "oxygen-language-open"
            );
        }

        // ================================================
        // FIRST VISIT
        // ================================================

        const storedLanguage = getStoredLanguage();
        const djangoLanguage = getCookie("django_language");

        if (
            djangoLanguage === "fa" ||
            djangoLanguage === "en"
        ) {
            saveLanguage(djangoLanguage);
        } else if (
            storedLanguage !== "fa" &&
            storedLanguage !== "en"
        ) {
            openLanguageModal();
        }

        // ================================================
        // NAVBAR LANGUAGE BUTTON
        // ================================================

        if (switcher) {
            switcher.addEventListener(
                "click",
                function (event) {
                    event.preventDefault();
                    openLanguageModal();
                }
            );
        }

        // ================================================
        // SELECT LANGUAGE
        // ================================================

        form.addEventListener(
            "submit",
            function (event) {
                const submitter = event.submitter;

                if (!submitter) {
                    event.preventDefault();
                    return;
                }

                const language = submitter.value;

                if (
                    language !== "fa" &&
                    language !== "en"
                ) {
                    event.preventDefault();
                    return;
                }

                saveLanguage(language);

                buttons.forEach(button => {
                    if (button !== submitter) {
                        button.disabled = true;
                    }
                });

                // Django handles the POST and redirect.
            }
        );

        // ================================================
        // KEYBOARD ACCESSIBILITY
        // ================================================

        overlay.addEventListener(
            "keydown",
            function (event) {
                if (event.key !== "Tab") {
                    return;
                }

                const enabledButtons = buttons.filter(
                    button => !button.disabled
                );

                if (!enabledButtons.length) {
                    return;
                }

                const first = enabledButtons[0];
                const last = enabledButtons[
                    enabledButtons.length - 1
                ];

                if (
                    event.shiftKey &&
                    document.activeElement === first
                ) {
                    event.preventDefault();
                    last.focus();
                } else if (
                    !event.shiftKey &&
                    document.activeElement === last
                ) {
                    event.preventDefault();
                    first.focus();
                }
            }
        );

        // ================================================
        // ESC KEY - ONLY FOR RETURNING VISITORS
        // ================================================

        document.addEventListener(
            "keydown",
            function (event) {
                if (
                    event.key === "Escape" &&
                    getStoredLanguage()
                ) {
                    closeLanguageModal();

                    if (switcher) {
                        switcher.focus();
                    }
                }
            }
        );
    }

    // =====================================================
    // INITIALIZE
    // =====================================================

    if (document.readyState === "loading") {
        document.addEventListener(
            "DOMContentLoaded",
            initializeLanguageSelector
        );
    } else {
        initializeLanguageSelector();
    }

})();
