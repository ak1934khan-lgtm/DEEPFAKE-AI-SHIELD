
const fileInput = document.getElementById("fileInput");
const fileName = document.getElementById("fileName");
const preview = document.getElementById("preview");
const analyzeBtn = document.getElementById("analyzeBtn");
const result = document.getElementById("result");

let selectedFile = null;
let previewURL = null;

fileInput.addEventListener("change", function () {

    selectedFile = null;
    analyzeBtn.disabled = true;
    result.hidden = true;
    preview.innerHTML = "";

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

    if (file.size > 50 * 1024 * 1024) {
        fileName.textContent = "File exceeds 50 MB";
        return;
    }

    selectedFile = file;
    fileName.textContent = file.name;
    previewURL = URL.createObjectURL(file);

    const media = document.createElement(
        file.type.startsWith("image/") ? "img" : "video"
    );

    media.src = previewURL;

    if (media.tagName === "VIDEO") {
        media.controls = true;
    }

    preview.appendChild(media);
    analyzeBtn.disabled = false;
});

analyzeBtn.addEventListener("click", function () {

    if (!selectedFile) return;

    result.hidden = false;

    result.innerHTML = `
        <h3>DEMO RESULT</h3>
        <h2>Potential Deepfake</h2>
        <h1 style="color:#f87171">94%</h1>
        <p>Example confidence score</p>
        <p>Simulated prediction. AI model is not connected yet.</p>
    `;
});
