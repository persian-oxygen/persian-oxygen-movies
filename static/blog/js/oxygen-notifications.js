
/* =========================================================
   PERSIAN OXYGEN
   NOTIFICATION SYSTEM
   ========================================================= */

document.addEventListener("DOMContentLoaded", function () {

    /* -----------------------------------------------------
       ELEMENTS
       ----------------------------------------------------- */

    const notificationButton =
        document.getElementById("oxygenNotificationButton");

    const notificationBadge =
        document.getElementById("oxygenNotificationBadge");

    const notificationPanel =
        document.getElementById("oxygenNotificationPanel");

    const notificationList =
        document.getElementById("oxygenNotificationList");

    const notificationEmpty =
        document.getElementById("oxygenNotificationEmpty");

    const notificationHeaderCount =
        document.getElementById("oxygenNotificationHeaderCount");

    const notificationMarkRead =
        document.getElementById("oxygenNotificationMarkRead");


    /* -----------------------------------------------------
       SAFETY CHECK
       ----------------------------------------------------- */

    if (
        !notificationButton ||
        !notificationBadge ||
        !notificationPanel ||
        !notificationList ||
        !notificationEmpty ||
        !notificationHeaderCount ||
        !notificationMarkRead
    ) {
        return;
    }


    /* -----------------------------------------------------
       CONFIGURATION
       ----------------------------------------------------- */

    const STORAGE_KEY = "persianOxygenNotificationReads";

    /*
     * The backend endpoint that returns notifications.
     *
     * We will connect this to the Django view that we already
     * created for the notification system.
     */
    const NOTIFICATION_API_URL = "/notifications/";


    /* -----------------------------------------------------
       NOTIFICATION TYPE ICONS
       ----------------------------------------------------- */

    const notificationIcons = {

        "movie": {
            icon: "fas fa-film",
            label: "New Movie"
        },

        "episode": {
            icon: "fas fa-tv",
            label: "New Episode"
        },

        "series": {
            icon: "fas fa-star",
            label: "New Series"
        },

        "update": {
            icon: "fas fa-sync-alt",
            label: "Content Update"
        },

        "download": {
            icon: "fas fa-download",
            label: "Download Update"
        },

        "announcement": {
            icon: "fas fa-bullhorn",
            label: "Site Announcement"
        }

    };


    /* -----------------------------------------------------
       LOCAL STORAGE
       ----------------------------------------------------- */

    function getReadNotifications() {

        try {

            const stored =
                localStorage.getItem(STORAGE_KEY);

            if (!stored) {
                return [];
            }

            const parsed = JSON.parse(stored);

            return Array.isArray(parsed)
                ? parsed
                : [];

        } catch (error) {

            console.error(
                "Persian Oxygen notification storage error:",
                error
            );

            return [];
        }
    }


    function saveReadNotifications(readIds) {

        try {

            localStorage.setItem(
                STORAGE_KEY,
                JSON.stringify(readIds)
            );

        } catch (error) {

            console.error(
                "Persian Oxygen could not save notification state:",
                error
            );
        }
    }


    function isNotificationRead(notificationId) {

        const readIds = getReadNotifications();

        return readIds.includes(String(notificationId));
    }


    function markNotificationAsRead(notificationId) {

        const id = String(notificationId);

        const readIds = getReadNotifications();

        if (!readIds.includes(id)) {

            readIds.push(id);

            saveReadNotifications(readIds);
        }
    }


    function markAllNotificationsAsRead(notifications) {

        const readIds = getReadNotifications();

        notifications.forEach(function (notification) {

            const id = String(notification.id);

            if (!readIds.includes(id)) {
                readIds.push(id);
            }

        });

        saveReadNotifications(readIds);
    }


    /* -----------------------------------------------------
       DATE / TIME
       ----------------------------------------------------- */

    function formatNotificationTime(dateValue) {

        if (!dateValue) {
            return "";
        }

        const date = new Date(dateValue);

        if (Number.isNaN(date.getTime())) {
            return "";
        }

        const now = new Date();

        const difference =
            Math.floor((now - date) / 1000);

        if (difference < 60) {
            return "Just now";
        }

        if (difference < 3600) {

            const minutes =
                Math.floor(difference / 60);

            return minutes === 1
                ? "1 minute ago"
                : `${minutes} minutes ago`;
        }

        if (difference < 86400) {

            const hours =
                Math.floor(difference / 3600);

            return hours === 1
                ? "1 hour ago"
                : `${hours} hours ago`;
        }

        if (difference < 604800) {

            const days =
                Math.floor(difference / 86400);

            return days === 1
                ? "1 day ago"
                : `${days} days ago`;
        }

        return date.toLocaleDateString(
            "en-US",
            {
                year: "numeric",
                month: "short",
                day: "numeric"
            }
        );
    }


    /* -----------------------------------------------------
       GET ICON
       ----------------------------------------------------- */

    function getNotificationIcon(type) {

        const notificationType =
            notificationIcons[type];

        if (!notificationType) {

            return {
                icon: "far fa-bell",
                label: "Notification"
            };
        }

        return notificationType;
    }


    /* -----------------------------------------------------
       RENDER NOTIFICATION
       ----------------------------------------------------- */

    function createNotificationElement(notification) {

        const item =
            document.createElement("div");

        item.className =
            "oxygen-notification";

        const isRead =
            isNotificationRead(notification.id);

        if (!isRead) {

            item.classList.add(
                "oxygen-notification-unread"
            );
        }

        item.dataset.notificationId =
            String(notification.id);


        /* ICON */

        const iconWrapper =
            document.createElement("div");

        iconWrapper.className =
            "oxygen-notification-icon";


        const icon =
            document.createElement("i");

        const iconData =
            getNotificationIcon(
                notification.type
            );

        icon.className =
            iconData.icon;

        icon.setAttribute(
            "aria-hidden",
            "true"
        );

        iconWrapper.appendChild(icon);


        /* CONTENT */

        const content =
            document.createElement("div");

        content.className =
            "oxygen-notification-content";


        const title =
            document.createElement("h4");

        title.className =
            "oxygen-notification-title";

        title.textContent =
            notification.title || "";


        const message =
            document.createElement("p");

        message.className =
            "oxygen-notification-message";

        message.textContent =
            notification.message || "";


        const time =
            document.createElement("span");

        time.className =
            "oxygen-notification-time";

        time.textContent =
            formatNotificationTime(
                notification.created
            );


        content.appendChild(title);
        content.appendChild(message);
        content.appendChild(time);


        /* UNREAD DOT */

        if (!isRead) {

            const unreadDot =
                document.createElement("span");

            unreadDot.className =
                "oxygen-notification-unread-dot";

            unreadDot.setAttribute(
                "aria-label",
                "Unread notification"
            );

            item.appendChild(unreadDot);
        }


        item.appendChild(iconWrapper);
        item.appendChild(content);


        /* -------------------------------------------------
           CLICK NOTIFICATION
           ------------------------------------------------- */

        item.addEventListener(
            "click",
            function () {

                markNotificationAsRead(
                    notification.id
                );

                item.classList.remove(
                    "oxygen-notification-unread"
                );

                const dot =
                    item.querySelector(
                        ".oxygen-notification-unread-dot"
                    );

                if (dot) {
                    dot.remove();
                }

                updateBadge();
            }
        );


        return item;
    }


    /* -----------------------------------------------------
       UPDATE BADGE
       ----------------------------------------------------- */

    function updateBadge(notifications) {

        if (!notifications) {
            notifications =
                window.oxygenNotifications || [];
        }

        let unreadCount = 0;

        notifications.forEach(
            function (notification) {

                if (
                    !isNotificationRead(
                        notification.id
                    )
                ) {

                    unreadCount++;
                }
            }
        );


        if (unreadCount > 0) {

            notificationBadge.hidden = false;

            notificationBadge.textContent =
                unreadCount > 99
                    ? "99+"
                    : String(unreadCount);

        } else {

            notificationBadge.hidden = true;

            notificationBadge.textContent = "0";
        }


        /* Header count */

        const totalCount =
            notifications.length;

        notificationHeaderCount.textContent =
            totalCount === 1
                ? "1 notification"
                : `${totalCount} notifications`;
    }


    /* -----------------------------------------------------
       RENDER LIST
       ----------------------------------------------------- */

    function renderNotifications(notifications) {

        window.oxygenNotifications =
            notifications;

        notificationList.innerHTML = "";


        if (!notifications.length) {

            notificationList.hidden = true;

            notificationEmpty.hidden = false;

            updateBadge([]);

            return;
        }


        notificationList.hidden = false;

        notificationEmpty.hidden = true;


        notifications.forEach(
            function (notification) {

                const element =
                    createNotificationElement(
                        notification
                    );

                notificationList.appendChild(
                    element
                );
            }
        );


        updateBadge(notifications);
    }


    /* -----------------------------------------------------
       LOAD NOTIFICATIONS
       ----------------------------------------------------- */

    async function loadNotifications() {

        try {

            const response =
                await fetch(
                    NOTIFICATION_API_URL,
                    {
                        method: "GET",
                        headers: {
                            "X-Requested-With":
                                "XMLHttpRequest"
                        },
                        cache: "no-store"
                    }
                );


            if (!response.ok) {

                throw new Error(
                    `HTTP ${response.status}`
                );
            }


            const data =
                await response.json();


            /*
             * Supports both:
             *
             * [
             *   {...},
             *   {...}
             * ]
             *
             * and:
             *
             * {
             *   notifications: [...]
             * }
             */

            const notifications =
                Array.isArray(data)
                    ? data
                    : (
                        Array.isArray(
                            data.notifications
                        )
                            ? data.notifications
                            : []
                    );


            renderNotifications(
                notifications
            );

        } catch (error) {

            console.error(
                "Persian Oxygen notifications could not be loaded:",
                error
            );

            window.oxygenNotifications = [];

            notificationList.innerHTML = "";

            notificationList.hidden = true;

            notificationEmpty.hidden = false;

            notificationHeaderCount.textContent =
                "0 notifications";

            updateBadge([]);
        }
    }


    /* -----------------------------------------------------
       OPEN PANEL
       ----------------------------------------------------- */

    function openNotificationPanel() {

        notificationPanel.hidden = false;

        notificationButton.setAttribute(
            "aria-expanded",
            "true"
        );

        /*
         * Refresh notifications when the panel opens.
         * This lets new admin-created notifications appear
         * without a full page refresh.
         */

        loadNotifications();
    }


    /* -----------------------------------------------------
       CLOSE PANEL
       ----------------------------------------------------- */

    function closeNotificationPanel() {

        notificationPanel.hidden = true;

        notificationButton.setAttribute(
            "aria-expanded",
            "false"
        );
    }


    /* -----------------------------------------------------
       TOGGLE PANEL
       ----------------------------------------------------- */

    notificationButton.addEventListener(
        "click",
        function (event) {

            event.stopPropagation();

            if (notificationPanel.hidden) {

                openNotificationPanel();

            } else {

                closeNotificationPanel();
            }
        }
    );


    /* -----------------------------------------------------
       CLICK OUTSIDE
       ----------------------------------------------------- */

    document.addEventListener(
        "click",
        function (event) {

            if (
                !notificationPanel.hidden &&
                !notificationPanel.contains(event.target) &&
                !notificationButton.contains(event.target)
            ) {

                closeNotificationPanel();
            }
        }
    );


    /* -----------------------------------------------------
       PREVENT PANEL CLICK FROM CLOSING
       ----------------------------------------------------- */

    notificationPanel.addEventListener(
        "click",
        function (event) {

            event.stopPropagation();
        }
    );


    /* -----------------------------------------------------
       MARK ALL AS READ
       ----------------------------------------------------- */

    notificationMarkRead.addEventListener(
        "click",
        function () {

            const notifications =
                window.oxygenNotifications || [];


            if (!notifications.length) {
                return;
            }


            markAllNotificationsAsRead(
                notifications
            );


            /*
             * Re-render the list so all unread
             * styling disappears immediately.
             */

            renderNotifications(
                notifications
            );
        }
    );


    /* -----------------------------------------------------
       INITIAL LOAD
       ----------------------------------------------------- */

    loadNotifications();


    /* -----------------------------------------------------
       PERIODIC REFRESH
       ----------------------------------------------------- */

    /*
     * Check for newly created notifications every
     * 60 seconds without reloading the page.
     */

    setInterval(
        function () {

            loadNotifications();

        },
        60000
    );


    /* -----------------------------------------------------
       EXPOSE OPTIONAL PUBLIC METHODS
       ----------------------------------------------------- */

    window.oxygenNotificationSystem = {

        refresh: loadNotifications,

        open: openNotificationPanel,

        close: closeNotificationPanel

    };

});

