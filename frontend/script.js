"use strict";

const fileInput = document.getElementById("fileInput");
const fileName = document.getElementById("fileName");
const preview = document.getElementById("preview");
const previewShell = document.getElementById("previewShell");
const analyzeBtn = document.getElementById("analyzeBtn");
const analyzeText = document.getElementById("analyzeText");
const resetBtn = document.getElementById("resetBtn");
const result = document.getElementById("result");
const reportEmpty = document.getElementById("reportEmpty");
const dropZone = document.getElementById("dropZone");
const systemStatus = document.getElementById("systemStatus");
const statusText = document.getElementById("statusText");

// Keep the team's agreed API contract unchanged.
const API_URL = window.location.port === "5500"
    ? "http://127.0.0.1:8000/predict"
    : "/predict";

const MAX_FILE_SIZE = 50 * 1024 * 1024;
const ALLOWED_TYPES = new Set(["image/jpeg", "image/png", "video/mp4"]);
let selectedFile = null;
let previewURL = null;
let busy = false;
let dragDepth = 0;

function setStatus(state, message) {
    systemStatus.dataset.state = state;
    statusText.textContent = message;
}

function clearPreview() {
    preview.replaceChildren();
    previewShell.hidden = true;
    if (previewURL) {
        URL.revokeObjectURL(previewURL);
        previewURL = null;
    }
}

function hideReport() {
    result.hidden = true;
    result.replaceChildren();
    reportEmpty.hidden = false;
}

function resetSelection() {
    if (busy) return;
    selectedFile = null;
    fileInput.value = "";
    analyzeBtn.disabled = true;
    resetBtn.disabled = true;
    fileName.textContent = "No file selected";
    fileName.classList.remove("invalid");
    clearPreview();
    hideReport();
    setStatus("idle", "INTERFACE READY");
}

function rejectFile(message) {
    fileInput.value = "";
    fileName.textContent = message;
    fileName.classList.add("invalid");
    resetBtn.disabled = false;
    setStatus("error", "INVALID FILE");
}

function selectFile(file) {
    if (busy) return;
    resetSelection();
    if (!file) return;
    if (!ALLOWED_TYPES.has(file.type)) {
        rejectFile("Unsupported file format. Choose JPG, PNG or MP4.");
        return;
    }
    if (file.size === 0) {
        rejectFile("Empty file. Choose a non-empty file.");
        return;
    }
    if (file.size > MAX_FILE_SIZE) {
        rejectFile("File exceeds 50 MB.");
        return;
    }
    selectedFile = file;
    fileName.textContent = `${file.name} | ${(file.size / (1024 * 1024)).toFixed(2)} MB`;
    previewURL = URL.createObjectURL(file);
    const media = document.createElement(file.type === "video/mp4" ? "video" : "img");
    media.src = previewURL;
    if (media.tagName === "VIDEO") {
        media.controls = true;
        media.preload = "metadata";
        media.playsInline = true;
    } else {
        media.alt = "Uploaded image preview";
    }
    preview.appendChild(media);
    previewShell.hidden = false;
    analyzeBtn.disabled = false;
    resetBtn.disabled = false;
    setStatus("idle", "MEDIA SELECTED");
}

fileInput.addEventListener("change", () => selectFile(fileInput.files[0]));
resetBtn.addEventListener("click", resetSelection);

// Prevent the browser from navigating to a file dropped onto the page.
for (const eventName of ["dragover", "drop"]) {
    document.addEventListener(eventName, event => {
        if (Array.from(event.dataTransfer?.types || []).includes("Files")) event.preventDefault();
    });
}
dropZone.addEventListener("dragenter", event => {
    event.preventDefault();
    if (!busy) {
        dragDepth++;
        dropZone.classList.add("dragging");
    }
});
dropZone.addEventListener("dragover", event => {
    event.preventDefault();
    if (event.dataTransfer) event.dataTransfer.dropEffect = busy ? "none" : "copy";
});
dropZone.addEventListener("dragleave", event => {
    event.preventDefault();
    dragDepth = Math.max(0, dragDepth - 1);
    if (!dragDepth) dropZone.classList.remove("dragging");
});
dropZone.addEventListener("drop", event => {
    event.preventDefault();
    dragDepth = 0;
    dropZone.classList.remove("dragging");
    if (!busy && event.dataTransfer?.files.length) selectFile(event.dataTransfer.files[0]);
});

function showReport(element) {
    reportEmpty.hidden = true;
    result.hidden = false;
    result.replaceChildren(element);
}

function node(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
}

function showLoading() {
    const card = node("div", "loading-card");
    const spinner = node("div", "spinner");
    spinner.setAttribute("aria-hidden", "true");
    const track = node("div", "loading-track");
    track.setAttribute("aria-hidden", "true");
    track.append(node("span"));
    card.append(spinner, node("h3", "", "Analysis in progress"),
        node("p", "", "Sending media and awaiting the backend response..."), track);
    showReport(card);
}

function detail(label, value) {
    const cell = node("div", "detail-cell");
    cell.append(node("span", "", label), node("strong", "", value));
    return cell;
}

function confidenceMeter(confidence) {
    const meter = node("div", "meter");
    const ns = "http://www.w3.org/2000/svg";
    const svg = document.createElementNS(ns, "svg");
    svg.setAttribute("viewBox", "0 0 120 120");
    svg.setAttribute("aria-hidden", "true");
    function circle(className) {
        const circle = document.createElementNS(ns, "circle");
        for (const [key, value] of Object.entries({cx:60, cy:60, r:52, pathLength:100})) {
            circle.setAttribute(key, value);
        }
        circle.setAttribute("class", className);
        return circle;
    }
    const fill = circle("meter-fill");
    svg.append(circle("meter-track"), fill);
    meter.append(svg, node("span", "meter-value", `${(confidence * 100).toFixed(1)}%`));
    // Only the graphical arc animates; the number always shows the actual API score.
    requestAnimationFrame(() => requestAnimationFrame(() => {
        fill.style.strokeDashoffset = String(100 - confidence * 100);
        if (confidence === 0) fill.style.visibility = "hidden";
    }));
    return meter;
}

function showPrediction(data) {
    const card = node("div", "result-card");
    card.dataset.prediction = data.prediction;
    const badge = node("div", `result-badge${data.simulated ? " simulated" : ""}`,
        data.simulated ? "SIMULATED RESULT" : "UNVERIFIED MODEL ESTIMATE");
    const main = node("div", "result-main");
    const summary = node("div");
    summary.append(node("p", "result-kicker", "PREDICTION"),
        node("h3", "verdict-title", data.prediction.toUpperCase()),
        node("p", "meter-caption", data.simulated ? "Simulated confidence score" : "Model confidence score"));
    main.append(summary, confidenceMeter(data.confidence));
    const details = node("div", "result-details");
    details.append(detail("FILE TYPE", data.file_type.toUpperCase()),
        detail("MODE", data.simulated ? "Simulation" : "Model estimate"));
    const warning = node("p", "result-warning", data.simulated
        ? "Demo prediction. Actual AI model is not connected yet."
        : "AI predictions are estimates, not proof of authenticity. Do not use this result as the sole basis for accusations or consequential decisions.");
    card.append(badge, main, details, warning);
    showReport(card);
}

function showError(message) {
    const card = node("div", "error-card");
    const symbol = node("span", "error-symbol", "!");
    symbol.setAttribute("aria-hidden", "true");
    card.append(symbol, node("h3", "", "Analysis failed"), node("p", "", message));
    showReport(card);
    setStatus("error", "REQUEST FAILED");
}

function validResponse(data) {
    return data && data.status === "success" &&
        ["real", "fake", "uncertain"].includes(data.prediction) &&
        typeof data.confidence === "number" && Number.isFinite(data.confidence) &&
        data.confidence >= 0 && data.confidence <= 1 &&
        ["image", "video"].includes(data.file_type) &&
        typeof data.simulated === "boolean";
}

function backendMessage(data, status) {
    if (typeof data?.message === "string" && data.message.trim()) return data.message;
    if (typeof data?.detail === "string" && data.detail.trim()) return data.detail;
    if (Array.isArray(data?.detail)) {
        const messages = data.detail.map(item => item?.msg).filter(message => typeof message === "string");
        if (messages.length) return messages.join("; ");
    }
    return `Analysis failed (HTTP ${status}).`;
}

analyzeBtn.addEventListener("click", async () => {
    if (!selectedFile || busy) return;
    busy = true;
    analyzeBtn.disabled = fileInput.disabled = resetBtn.disabled = true;
    analyzeText.textContent = "Analyzing...";
    dropZone.classList.remove("dragging");
    dropZone.classList.add("locked");
    previewShell.classList.add("scanning");
    setStatus("busy", "ANALYSIS ACTIVE");
    showLoading();
    const formData = new FormData();
    formData.append("file", selectedFile);
    try {
        const response = await fetch(API_URL, {method:"POST", body:formData});
        const data = await response.json().catch(() => null);
        if (!response.ok || data?.status === "error") {
            throw new Error(backendMessage(data, response.status));
        }
        if (!validResponse(data)) throw new Error("Invalid API response. Check the agreed response fields.");
        showPrediction(data);
        setStatus("done", data.simulated ? "SIMULATION COMPLETE" : "ANALYSIS COMPLETE");
    } catch (error) {
        showError(error instanceof TypeError
            ? "Cannot reach the backend. Check that Uvicorn is running on port 8000 and CORS permits this frontend."
            : (error.message || "Unexpected analysis error."));
    } finally {
        busy = false;
        fileInput.disabled = false;
        analyzeBtn.disabled = resetBtn.disabled = !selectedFile;
        analyzeText.textContent = "Analyze Media";
        dropZone.classList.remove("locked");
        previewShell.classList.remove("scanning");
    }
});
