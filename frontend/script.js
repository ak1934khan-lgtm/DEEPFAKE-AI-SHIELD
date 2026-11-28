
const fileInput = document.getElementById("fileInput");
const fileName = document.getElementById("fileName");
const preview = document.getElementById("preview");
const analyzeBtn = document.getElementById("analyzeBtn");
const result = document.getElementById("result");

const API_URL = window.location.port === "5500"
    ? "http://127.0.0.1:8000/predict"
    : "/predict";

let selectedFile = null;
let previewURL = null;

fileInput.accept = ".jpg,.jpeg,.png,.mp4";

fileInput.addEventListener("change", function () {

    selectedFile = null;
    analyzeBtn.disabled = true;
    result.hidden = true;
    preview.replaceChildren();

    if (previewURL) {
        URL.revokeObjectURL(previewURL);
        previewURL = null;
    }

    const file = fileInput.files[0];

    if (!file) {
        fileName.textContent = "No file selected";
        return;
    }

    const allowedTypes = [
        "image/jpeg",
        "image/png",
        "video/mp4"
    ];

    if (!allowedTypes.includes(file.type)) {
        fileName.textContent = "Unsupported file format";
        return;
    }

    if (file.size === 0) {
        fileName.textContent = "Empty file";
        return;
    }

    if (file.size > 50 * 1024 * 1024) {
        fileName.textContent = "File exceeds 50 MB";
        return;
    }

    selectedFile = file;
    fileName.textContent = file.name;

    previewURL = URL.createObjectURL(file);

    const media = document.createElement(
        file.type.startsWith("video/") ? "video" : "img"
    );

    media.src = previewURL;

    if (media.tagName === "VIDEO") {
        media.controls = true;
    } else {
        media.alt = "Uploaded image preview";
    }

    preview.appendChild(media);
    analyzeBtn.disabled = false;
});


analyzeBtn.addEventListener("click", async function () {

    if (!selectedFile) return;

    analyzeBtn.disabled = true;
    fileInput.disabled = true;
    analyzeBtn.textContent = "Analyzing...";

    result.hidden = false;
    result.textContent = "Analyzing your media...";

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {

        const response = await fetch(API_URL, {
            method: "POST",
            body: formData
        });

        const data = await response.json().catch(() => ({}));

        if (!response.ok || data.status !== "success") {
            throw new Error(
                data.message ||
                (typeof data.detail === "string"
                    ? data.detail
                    : `Analysis failed (HTTP ${response.status})`)
            );
        }

        if (
            !["real", "fake", "uncertain"].includes(data.prediction) ||
            typeof data.confidence !== "number" ||
            !Number.isFinite(data.confidence) ||
            data.confidence < 0 ||
            data.confidence > 1 ||
            !["image", "video"].includes(data.file_type) ||
            typeof data.simulated !== "boolean"
        ) {
            throw new Error("Invalid API response");
        }

        const prediction = data.prediction.toUpperCase();
        const confidence = (data.confidence * 100).toFixed(1);

        const color =
            prediction === "FAKE" ? "#f87171" :
            prediction === "REAL" ? "#4ade80" :
            "#fbbf24";

        result.replaceChildren();

        function addText(tag, value, textColor) {
            const element = document.createElement(tag);
            element.textContent = value;

            if (textColor) {
                element.style.color = textColor;
            }

            result.appendChild(element);
        }

        addText(
            "h3",
            data.simulated
                ? "SIMULATED RESULT"
                : "ANALYSIS COMPLETE",
            "#22d3ee"
        );

        addText("h2", prediction, color);
        addText("h1", confidence + "%", color);

        addText(
            "p",
            data.simulated
                ? "Simulated confidence score"
                : "Model confidence score"
        );

        addText("p", "File type: " + data.file_type);

        addText(
            "p",
            data.simulated
                ? "Demo prediction. Actual AI model is not connected yet."
                : "AI predictions are not proof of authenticity.",
            "#fbbf24"
        );

    } catch (error) {

        result.textContent = "Error: " + error.message;

    } finally {

        analyzeBtn.disabled = false;
        fileInput.disabled = false;
        analyzeBtn.textContent = "Analyze Media";

    }
});
