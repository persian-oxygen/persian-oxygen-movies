/* =========================================================
   PERSIAN OXYGEN
   ADMIN DOWNLOAD LINKS
   RESIZABLE COLUMNS
   BOTTOM HORIZONTAL SCROLLBAR ONLY
   ========================================================= */

(function () {

    "use strict";


    /* =====================================================
       SETTINGS
       ===================================================== */

    const STORAGE_KEY =
        "persian_oxygen_download_link_column_widths";

    const MIN_COLUMN_WIDTH = 75;


    /* =====================================================
       DEFAULT COLUMN WIDTHS
       ===================================================== */

    const DEFAULT_WIDTHS = [
        100,  // Quality
        105,  // Source
        115,  // Encoder
        230,  // Download URL
        250,  // Video File
        230,  // Online Streaming URL
        250,  // Generated Download Link
        155,  // Demo
        75,   // Order
        75    // Active
    ];


    /* =====================================================
       FIND DOWNLOAD LINKS INLINE
       ===================================================== */

    function getDownloadLinksInline() {

        const heading =
            document.querySelector(
                "#download_links-heading"
            );

        if (!heading) {
            return null;
        }

        const inlineGroup =
            heading.closest(".inline-group");

        if (!inlineGroup) {
            return null;
        }

        return inlineGroup;
    }


    /* =====================================================
       FIND / CREATE SCROLL WRAPPER
       ===================================================== */

    function getScrollWrapper(inlineGroup) {

        let wrapper =
            inlineGroup.querySelector(
                ".oxygen-download-scroll"
            );


        if (wrapper) {
            return wrapper;
        }


        const tabular =
            inlineGroup.querySelector(
                ".tabular"
            );


        if (!tabular) {
            return null;
        }


        wrapper =
            document.createElement("div");


        wrapper.className =
            "oxygen-download-scroll";


        tabular.parentNode.insertBefore(
            wrapper,
            tabular
        );


        wrapper.appendChild(
            tabular
        );


        return wrapper;
    }


    /* =====================================================
       FORCE HORIZONTAL SCROLL
       ===================================================== */

    function configureScroll(wrapper) {

        if (!wrapper) {
            return;
        }


        wrapper.style.display =
            "block";


        wrapper.style.width =
            "100%";


        wrapper.style.maxWidth =
            "100%";


        /*
         * IMPORTANT:
         * This is the actual horizontal scrollbar.
         */

        wrapper.style.overflowX =
            "scroll";


        wrapper.style.overflowY =
            "hidden";


        wrapper.style.boxSizing =
            "border-box";


        wrapper.style.paddingBottom =
            "12px";
    }


    /* =====================================================
       FIND TABLE
       ===================================================== */

    function getTable(wrapper) {

        if (!wrapper) {
            return null;
        }


        return wrapper.querySelector(
            "table"
        );
    }


    /* =====================================================
       FORCE TABLE TO BE WIDER THAN SCREEN
       ===================================================== */

    function configureTable(table) {

        if (!table) {
            return;
        }


        /*
         * The table must be wider than the
         * visible container in order for the
         * horizontal scrollbar to appear.
         */

        table.style.display =
            "table";


        table.style.width =
            "max-content";


        table.style.minWidth =
            "1900px";


        table.style.maxWidth =
            "none";


        table.style.tableLayout =
            "fixed";
    }


    /* =====================================================
       GET HEADER CELLS
       ===================================================== */

    function getHeaderCells(table) {

        const headerRow =
            table.querySelector(
                "thead tr"
            );


        if (!headerRow) {
            return [];
        }


        return Array.from(
            headerRow.children
        );
    }


    /* =====================================================
       CREATE / GET COLGROUP
       ===================================================== */

    function getColgroup(table) {

        let colgroup =
            table.querySelector(
                ":scope > colgroup"
            );


        if (!colgroup) {

            colgroup =
                document.createElement(
                    "colgroup"
                );


            table.insertBefore(
                colgroup,
                table.firstChild
            );
        }


        return colgroup;
    }


    /* =====================================================
       LOAD SAVED WIDTHS
       ===================================================== */

    function loadSavedWidths() {

        try {

            const stored =
                localStorage.getItem(
                    STORAGE_KEY
                );


            if (!stored) {
                return {};
            }


            const parsed =
                JSON.parse(stored);


            if (
                parsed &&
                typeof parsed === "object"
            ) {

                return parsed;
            }

        } catch (error) {

            console.warn(
                "Persian Oxygen: Could not load saved column widths.",
                error
            );
        }


        return {};
    }


    /* =====================================================
       CREATE COLUMNS
       ===================================================== */

    function createColumns(
        table,
        headers
    ) {

        const colgroup =
            getColgroup(table);


        const savedWidths =
            loadSavedWidths();


        /*
         * Clear old columns.
         */

        colgroup.innerHTML = "";


        headers.forEach(
            function (header, index) {

                const col =
                    document.createElement(
                        "col"
                    );


                const savedWidth =
                    Number(
                        savedWidths[index]
                    );


                const defaultWidth =
                    DEFAULT_WIDTHS[index] ||
                    150;


                let width =
                    defaultWidth;


                if (
                    Number.isFinite(
                        savedWidth
                    ) &&
                    savedWidth >=
                    MIN_COLUMN_WIDTH
                ) {

                    width =
                        savedWidth;
                }


                applyWidth(
                    col,
                    width
                );


                colgroup.appendChild(
                    col
                );
            }
        );


        return colgroup;
    }


    /* =====================================================
       APPLY COLUMN WIDTH
       ===================================================== */

    function applyWidth(
        col,
        width
    ) {

        const finalWidth =
            Math.max(
                MIN_COLUMN_WIDTH,
                Math.round(width)
            );


        col.style.width =
            finalWidth + "px";


        col.style.minWidth =
            finalWidth + "px";


        col.style.maxWidth =
            finalWidth + "px";
    }


    /* =====================================================
       SAVE COLUMN WIDTHS
       ===================================================== */

    function saveWidths(colgroup) {

        const widths = {};


        const columns =
            Array.from(
                colgroup.children
            );


        columns.forEach(
            function (col, index) {

                const width =
                    parseFloat(
                        col.style.width
                    );


                if (
                    Number.isFinite(width)
                ) {

                    widths[index] =
                        Math.round(width);
                }
            }
        );


        try {

            localStorage.setItem(
                STORAGE_KEY,
                JSON.stringify(widths)
            );

        } catch (error) {

            console.warn(
                "Persian Oxygen: Could not save column widths.",
                error
            );
        }
    }


    /* =====================================================
       REMOVE OLD RESIZERS
       ===================================================== */

    function removeOldResizers(headers) {

        headers.forEach(
            function (header) {

                const oldResizer =
                    header.querySelector(
                        ".oxygen-column-resizer"
                    );


                if (oldResizer) {
                    oldResizer.remove();
                }
            }
        );
    }


    /* =====================================================
       CREATE COLUMN RESIZERS
       ===================================================== */

    function createResizers(
        table,
        headers,
        colgroup
    ) {

        removeOldResizers(
            headers
        );


        headers.forEach(
            function (header, index) {

                /*
                 * No resize handle on
                 * the last column.
                 */

                if (
                    index >=
                    headers.length - 1
                ) {
                    return;
                }


                const resizer =
                    document.createElement(
                        "span"
                    );


                resizer.className =
                    "oxygen-column-resizer";


                resizer.setAttribute(
                    "aria-hidden",
                    "true"
                );


                header.appendChild(
                    resizer
                );


                /* =========================================
                   START RESIZE
                   ========================================= */

                resizer.addEventListener(
                    "mousedown",
                    function (event) {

                        event.preventDefault();

                        event.stopPropagation();


                        startResize(
                            event,
                            table,
                            colgroup,
                            index,
                            header
                        );
                    }
                );


                /* =========================================
                   DOUBLE CLICK = RESET COLUMN
                   ========================================= */

                resizer.addEventListener(
                    "dblclick",
                    function (event) {

                        event.preventDefault();

                        event.stopPropagation();


                        resetColumn(
                            table,
                            colgroup,
                            index
                        );
                    }
                );
            }
        );
    }


    /* =====================================================
       START RESIZE
       ===================================================== */

    function startResize(
        event,
        table,
        colgroup,
        index,
        header
    ) {

        const columns =
            Array.from(
                colgroup.children
            );


        const column =
            columns[index];


        if (!column) {
            return;
        }


        const startX =
            event.clientX;


        const startWidth =
            parseFloat(
                column.style.width
            ) ||
            column.getBoundingClientRect()
                .width;


        document.body.classList.add(
            "oxygen-column-resizing"
        );


        header.classList.add(
            "oxygen-column-resizing-header"
        );


        function onMouseMove(
            moveEvent
        ) {

            const difference =
                moveEvent.clientX -
                startX;


            let newWidth =
                startWidth +
                difference;


            if (
                newWidth <
                MIN_COLUMN_WIDTH
            ) {

                newWidth =
                    MIN_COLUMN_WIDTH;
            }


            applyWidth(
                column,
                newWidth
            );


            /*
             * Keep the table wide.
             */

            table.style.width =
                "max-content";


            table.style.minWidth =
                "1900px";
        }


        function onMouseUp() {

            document.body.classList.remove(
                "oxygen-column-resizing"
            );


            header.classList.remove(
                "oxygen-column-resizing-header"
            );


            document.removeEventListener(
                "mousemove",
                onMouseMove
            );


            document.removeEventListener(
                "mouseup",
                onMouseUp
            );


            saveWidths(
                colgroup
            );
        }


        document.addEventListener(
            "mousemove",
            onMouseMove
        );


        document.addEventListener(
            "mouseup",
            onMouseUp
        );
    }


    /* =====================================================
       RESET ONE COLUMN
       ===================================================== */

    function resetColumn(
        table,
        colgroup,
        index
    ) {

        const columns =
            Array.from(
                colgroup.children
            );


        const column =
            columns[index];


        if (!column) {
            return;
        }


        const defaultWidth =
            DEFAULT_WIDTHS[index] ||
            150;


        applyWidth(
            column,
            defaultWidth
        );


        table.style.width =
            "max-content";


        table.style.minWidth =
            "1900px";


        saveWidths(
            colgroup
        );
    }


    /* =====================================================
       INITIALIZE TABLE
       ===================================================== */

    function initialize() {

        const inlineGroup =
            getDownloadLinksInline();


        if (!inlineGroup) {
            return;
        }


        const wrapper =
            getScrollWrapper(
                inlineGroup
            );


        if (!wrapper) {
            return;
        }


        configureScroll(
            wrapper
        );


        const table =
            getTable(
                wrapper
            );


        if (!table) {
            return;
        }


        configureTable(
            table
        );


        const headers =
            getHeaderCells(
                table
            );


        if (!headers.length) {
            return;
        }


        const colgroup =
            createColumns(
                table,
                headers
            );


        createResizers(
            table,
            headers,
            colgroup
        );


        /*
         * Force the browser to recalculate
         * the scrollable width.
         */

        void wrapper.offsetWidth;


        /*
         * Make absolutely sure the table
         * remains wider than the container.
         */

        table.style.width =
            "max-content";


        table.style.minWidth =
            "1900px";
    }


    /* =====================================================
       INITIAL LOAD
       ===================================================== */

    function init() {

        initialize();


        /*
         * Django Admin sometimes creates
         * inline elements slightly later.
         */

        setTimeout(
            initialize,
            300
        );


        setTimeout(
            initialize,
            1000
        );


        setTimeout(
            initialize,
            2000
        );
    }


    /* =====================================================
       DOM READY
       ===================================================== */

    if (
        document.readyState ===
        "loading"
    ) {

        document.addEventListener(
            "DOMContentLoaded",
            init
        );

    } else {

        init();
    }


    /* =====================================================
       WATCH FOR DJANGO ADMIN CHANGES
       ===================================================== */

    const observer =
        new MutationObserver(
            function () {

                const inlineGroup =
                    getDownloadLinksInline();


                if (!inlineGroup) {
                    return;
                }


                const wrapper =
                    inlineGroup.querySelector(
                        ".oxygen-download-scroll"
                    );


                if (!wrapper) {
                    initialize();
                    return;
                }


                const table =
                    wrapper.querySelector(
                        "table"
                    );


                if (!table) {
                    initialize();
                }
            }
        );


    observer.observe(
        document.body,
        {
            childList: true,
            subtree: true
        }
    );


})();

