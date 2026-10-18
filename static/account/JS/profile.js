
/* =========================================================
   PERSIAN OXYGEN — PROFILE PAGE
   ========================================================= */

"use strict";

document.addEventListener("DOMContentLoaded", () => {
    const uploadForm = document.querySelector(
        '.profile-upload-box form'
    );

    if (!uploadForm) {
        return;
    }

    const fileInput = uploadForm.querySelector(
        'input[type="file"]'
    );

    if (!fileInput) {
        return;
    }

    const uploadButton = uploadForm.querySelector(
        'button[name="upload_photo"]'
    );

    const previewContainer = document.querySelector(
        "[data-profile-photo-preview]"
    );

    const previewImage = previewContainer
        ? previewContainer.querySelector("img")
        : null;

    const previewLabel = document.querySelector(
        "[data-profile-photo-filename]"
    );

    let previewUrl = null;

    fileInput.addEventListener("change", () => {
        const file = fileInput.files?.[0];

        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
            previewUrl = null;
        }

        if (!file) {
            if (previewContainer) {
                previewContainer.hidden = true;
            }

            if (previewLabel) {
                previewLabel.textContent = "";
            }

            return;
        }

        const allowedTypes = [
            "image/jpeg",
            "image/png",
            "image/webp",
            "image/gif",
        ];

        if (!allowedTypes.includes(file.type)) {
            fileInput.setCustomValidity(
                "Please select a JPEG, PNG, WEBP, or GIF image."
            );
            fileInput.reportValidity();
            fileInput.value = "";
            return;
        }

        if (file.size > 5 * 1024 * 1024) {
            fileInput.setCustomValidity(
                "The image must be smaller than 5 MB."
            );
            fileInput.reportValidity();
            fileInput.value = "";
            return;
        }

        fileInput.setCustomValidity("");

        if (previewLabel) {
            previewLabel.textContent = file.name;
        }

        if (previewImage && previewContainer) {
            previewUrl = URL.createObjectURL(file);
            previewImage.src = previewUrl;
            previewContainer.hidden = false;
        }
    });

    uploadForm.addEventListener("submit", (event) => {
        if (
            uploadButton &&
            event.submitter === uploadButton &&
            !fileInput.files.length
        ) {
            event.preventDefault();
            fileInput.setCustomValidity(
                "Please choose a photo before uploading."
            );
            fileInput.reportValidity();
            return;
        }

        fileInput.setCustomValidity("");
    });

    document.querySelectorAll(
        'form button[name="delete_photo"]'
    ).forEach((button) => {
        button.addEventListener("click", (event) => {
            const confirmed = window.confirm(
                "Delete this photo permanently?"
            );

            if (!confirmed) {
                event.preventDefault();
            }
        });
    });

    window.addEventListener("beforeunload", () => {
        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
        }
    });
});
