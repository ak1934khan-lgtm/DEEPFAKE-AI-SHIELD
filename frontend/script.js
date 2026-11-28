
const fileInput = document.getElementById("fileInput");
const fileName = document.getElementById("fileName");
const preview = document.getElementById("preview");
const analyzeBtn = document.getElementById("analyzeBtn");
const result = document.getElementById("result");

const API_URL = "http://127.0.0.1:8000/api/analyze";

let selectedFile = null;
let previewURL = null;

fileInput.accept = ".jpg,.jpeg,.png";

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
        "image/png"
    ];

    if (!allowedTypes.includes(file.type)) {
        fileName.textContent =
            "Please upload a JPG or PNG image.";
        return;
    }

    if (file.size > 50 * 1024 * 1024) {
        fileName.textContent = "File exceeds 50 MB";
        return;
    }

    selectedFile = file;
    fileName.textContent = file.name;

    previewURL = URL.createObjectURL(file);

    const image = document.createElement("img");
    image.src = previewURL;
    image.alt = "Uploaded image preview";

    preview.appendChild(image);
    analyzeBtn.disabled = false;
});


analyzeBtn.addEventListener("click", async function () {

    if (!selectedFile) return;

    analyzeBtn.disabled = true;
    fileInput.disabled = true;

    analyzeBtn.textContent = "Analyzing...";
    result.hidden = false;
    result.textContent = "AI is analyzing your image...";

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {

        const response = await fetch(API_URL, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(
                typeof data.detail === "string"
                ? data.detail
                : "Analysis failed"
            );
        }

        if (!data.model_loaded || !data.model) {
            throw new Error("AI model is unavailable");
        }

        result.replaceChildren();

        function addText(tag, value, color) {

            const element = document.createElement(tag);
            element.textContent = value;

            if (color) {
                element.style.color = color;
            }

            result.appendChild(element);
        }

        const label = data.model.raw_label;

        const color =
            label.toLowerCase() === "human"
            ? "#4ade80"
            : label.toLowerCase() === "ai-generated"
            ? "#f87171"
            : "#fbbf24";

        addText("h3", "ANALYSIS COMPLETE", "#22d3ee");

        addText("h2", data.model.display_label, color);

        addText(
            "h1",
            Number(data.model.score).toFixed(1) + "%",
            color
        );

        addText("p", "AI Model Score");

        const divider = document.createElement("hr");
        divider.style.margin = "20px 0";
        result.appendChild(divider);

        addText("h3", "Detailed Analysis");

        addText("p", "Filename: " + data.filename);

        addText(
            "p",
            "Resolution: " + data.width + " × " + data.height
        );

        addText("p", "Format: " + data.format);

        addText(
            "p",
            "File size: " +
            (data.bytes / 1048576).toFixed(2) + " MiB"
        );

        addText(
            "p",
            "Metadata present: " +
            (data.metadata_present ? "Yes" : "No")
        );

        addText("p", "ELA score: " + data.ela_mean);

        addText("h3", "Model Predictions");

        for (const item of data.model.alternatives || []) {

            addText(
                "p",
                item.label + ": " + item.score + "%"
            );
        }

        addText("p", "Model: " + data.model_id);

        addText(
            "p",
            "Assessment: " + data.assessment_status,
            "#fbbf24"
        );

        addText(
            "p",
            data.notice ||
            "AI predictions are not proof of authenticity.",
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

