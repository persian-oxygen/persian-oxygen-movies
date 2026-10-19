
document.addEventListener("DOMContentLoaded", () => {
    const searchInput = document.getElementById("commentSearch");
    const statusSelect = document.getElementById("commentStatus");
    const cards = Array.from(document.querySelectorAll(".user-comment"));
    const noResults = document.getElementById("commentsNoResults");

    if (!searchInput || !statusSelect || !noResults) {
        return;
    }

    function filterComments() {
        const query = searchInput.value.trim().toLocaleLowerCase();
        const selectedStatus = statusSelect.value;
        let visibleCount = 0;

        cards.forEach((card) => {
            const searchableText =
                (card.dataset.search || "").toLocaleLowerCase();

            const cardStatus = (card.dataset.status || "").toLowerCase();

            const matchesSearch = searchableText.includes(query);
            const matchesStatus =
                selectedStatus === "all" || cardStatus === selectedStatus;

            const isVisible = matchesSearch && matchesStatus;

            card.hidden = !isVisible;

            if (isVisible) {
                visibleCount++;
            }
        });

        noResults.hidden = cards.length === 0 || visibleCount > 0;
    }

    searchInput.addEventListener("input", filterComments);
    statusSelect.addEventListener("change", filterComments);
});
