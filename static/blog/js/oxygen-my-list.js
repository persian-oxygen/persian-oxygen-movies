/* =========================================================
   PERSIAN OXYGEN
   MY LIST LOGIN MODAL
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    const overlay = document.getElementById(
        "oxygenMyListOverlay"
    );

    const modal = document.getElementById(
        "oxygenMyListModal"
    );

    const triggers = document.querySelectorAll(
        ".oxygen-my-list-trigger"
    );


    if (!overlay || !modal || !triggers.length) {
        return;
    }


    /* =====================================================
       OPEN
       ===================================================== */

    function openMyListModal(event) {

        if (event) {
            event.preventDefault();
        }

        overlay.hidden = false;

        document.body.classList.add(
            "oxygen-my-list-modal-open"
        );

    }


    /* =====================================================
       CLOSE
       ===================================================== */

    function closeMyListModal() {

        overlay.hidden = true;

        document.body.classList.remove(
            "oxygen-my-list-modal-open"
        );

    }


    /* =====================================================
       TRIGGERS
       ===================================================== */

    triggers.forEach(function (trigger) {

        trigger.addEventListener(
            "click",
            openMyListModal
        );

    });


    /* =====================================================
       CLICK OUTSIDE
       ===================================================== */

    overlay.addEventListener(
        "click",
        function (event) {

            if (
                event.target === overlay
            ) {

                closeMyListModal();

            }

        }
    );


    /* =====================================================
       ESCAPE
       ===================================================== */

    document.addEventListener(
        "keydown",
        function (event) {

            if (
                event.key === "Escape" &&
                !overlay.hidden
            ) {

                closeMyListModal();

            }

        }
    );


    /* =====================================================
       PREVENT MODAL CLICK FROM CLOSING
       ===================================================== */

    modal.addEventListener(
        "click",
        function (event) {

            event.stopPropagation();

        }
    );

});


