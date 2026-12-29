const ALGORITHMS = {
    classification: [
        { key: "random_forest", label: "Random Forest" },
        { key: "logistic_regression", label: "Logistic Regression" },
        { key: "decision_tree", label: "Decision Tree" },
        { key: "knn", label: "K-Nearest Neighbors" },
        { key: "svm", label: "SVM" },
        { key: "naive_bayes", label: "Naive Bayes" },
        { key: "gradient_boosting", label: "Gradient Boosting" },
        { key: "extra_trees", label: "Extra Trees" },
        { key: "adaboost", label: "AdaBoost" },
        { key: "sgd", label: "SGD Classifier" },
        { key: "xgboost", label: "XGBoost" },
        { key: "lightgbm", label: "LightGBM" },
    ],
    regression: [
        { key: "linear_regression", label: "Linear Regression" },
        { key: "ridge", label: "Ridge Regression" },
        { key: "lasso", label: "Lasso Regression" },
        { key: "elastic_net", label: "Elastic Net" },
        { key: "decision_tree", label: "Decision Tree" },
        { key: "random_forest", label: "Random Forest" },
        { key: "gradient_boosting", label: "Gradient Boosting" },
        { key: "knn", label: "K-Nearest Neighbors" },
        { key: "svm", label: "Support Vector Regressor" },
        { key: "xgboost", label: "XGBoost" },
        { key: "lightgbm", label: "LightGBM" },
    ],
};

const MODEL_LABELS = {
    linear_regression: "Linear Regression",
    ridge: "Ridge Regression",
    lasso: "Lasso Regression",
    elastic_net: "Elastic Net",
    decision_tree: "Decision Tree",
    random_forest: "Random Forest",
    gradient_boosting: "Gradient Boosting",
    knn: "K-Nearest Neighbors",
    svm: "SVM",
    xgboost: "XGBoost",
    lightgbm: "LightGBM",
    logistic_regression: "Logistic Regression",
    naive_bayes: "Naive Bayes",
    extra_trees: "Extra Trees",
    adaboost: "AdaBoost",
    sgd: "SGD Classifier",
};

const state = {
    datasetInfo: null,
    excludedCols: new Set(),
    selectedAlgos: new Set(),
    resultsData: null,
    sortKey: null,
    sortDesc: true,
    previewOpen: true,
};

const el = {
    healthBadge: document.getElementById("healthBadge"),
    healthText: document.getElementById("healthText"),
    resetBtn: document.getElementById("resetBtn"),
    dropzone: document.getElementById("dropzone"),
    fileInput: document.getElementById("fileInput"),
    browseBtn: document.getElementById("browseBtn"),
    uploadStatus: document.getElementById("uploadStatus"),
    uploadedFileName: document.getElementById("uploadedFileName"),
    uploadedFileMeta: document.getElementById("uploadedFileMeta"),
    changeFileBtn: document.getElementById("changeFileBtn"),
    previewSection: document.getElementById("previewSection"),
    togglePreviewBtn: document.getElementById("togglePreviewBtn"),
    datasetStats: document.getElementById("datasetStats"),
    previewTableWrap: document.getElementById("previewTableWrap"),
    previewTable: document.getElementById("previewTable"),
    configSection: document.getElementById("configSection"),
    configForm: document.getElementById("configForm"),
    targetSelect: document.getElementById("targetSelect"),
    testSizeSelect: document.getElementById("testSizeSelect"),
    excludeList: document.getElementById("excludeList"),
    algorithmList: document.getElementById("algorithmList"),
    selectAllAlgoBtn: document.getElementById("selectAllAlgoBtn"),
    clearAlgoBtn: document.getElementById("clearAlgoBtn"),
    trainBtn: document.getElementById("trainBtn"),
    trainSpinner: document.getElementById("trainSpinner"),
    trainBtnText: document.getElementById("trainBtnText"),
    resultsSection: document.getElementById("resultsSection"),
    resultsSubtitle: document.getElementById("resultsSubtitle"),
    bestSummary: document.getElementById("bestSummary"),
    bestModelName: document.getElementById("bestModelName"),
    bestModelMeta: document.getElementById("bestModelMeta"),
    bestMetricLabel: document.getElementById("bestMetricLabel"),
    bestMetricValue: document.getElementById("bestMetricValue"),
    downloadBestBtn: document.getElementById("downloadBestBtn"),
    resultsTable: document.getElementById("resultsTable"),
    exportCsvBtn: document.getElementById("exportCsvBtn"),
    toastContainer: document.getElementById("toastContainer"),
};

// Helpers
function escapeHtml(value) {
    return String(value ?? "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
}

function formatBytes(bytes) {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function formatLabel(key, isReg) {
    if (isReg && key === "svm") return "Support Vector Regressor";
    if (MODEL_LABELS[key]) return MODEL_LABELS[key];
    return key
        .split("_")
        .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
        .join(" ");
}

function formatMetric(value, isPercent = false) {
    if (value === null || value === undefined || Number.isNaN(value)) return "—";
    if (isPercent) return `${(value * 100).toFixed(2)}%`;
    return Number(value).toFixed(4);
}

function getSelectedTask() {
    const checked = el.configForm.querySelector('input[name="model_type"]:checked');
    return checked ? checked.value : "classification";
}

function showToast(message, type = "info") {
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.textContent = message;
    el.toastContainer.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
}

// Health check
async function checkHealth() {
    try {
        const res = await fetch("/health");
        if (res.ok) {
            el.healthBadge.className = "api-status online";
            el.healthText.textContent = "API online";
            return;
        }
    } catch (_) {
        // offline
    }
    el.healthBadge.className = "api-status offline";
    el.healthText.textContent = "API offline";
}

// File upload
async function uploadFile(file) {
    if (!file) return;
    const ext = file.name.split(".").pop().toLowerCase();
    if (!["csv", "xlsx", "xls", "json"].includes(ext)) {
        showToast("Unsupported format. Use CSV, XLSX, XLS, or JSON.", "error");
        return;
    }

    try {
        const formData = new FormData();
        formData.append("file", file);

        const res = await fetch("/Upload", { method: "POST", body: formData });
        const data = await res.json();
        if (!res.ok) {
            throw new Error(data.detail || "Upload failed.");
        }

        state.datasetInfo = data.dataset_info;
        state.excludedCols.clear();
        state.resultsData = null;
        state.previewOpen = true;

        el.dropzone.hidden = true;
        el.uploadStatus.hidden = false;
        el.uploadedFileName.textContent = data.filename;
        el.uploadedFileMeta.textContent =
            `${data.dataset_info.rows} rows · ${data.dataset_info.columns} columns · ${formatBytes(file.size)}`;
        el.resetBtn.hidden = false;
        el.resultsSection.hidden = true;

        renderDatasetOverview(data.dataset_info);
        renderConfig(data.dataset_info);
        showToast("Dataset loaded.", "success");
    } catch (err) {
        showToast(err.message, "error");
    }
}

// Dataset overview & preview
function renderDatasetOverview(info) {
    const numericCount = info.column_info.filter((c) => c.kind === "numeric").length;
    const catCount = info.column_info.length - numericCount;

    el.datasetStats.innerHTML = `
        <div class="stat-item"><span class="stat-label">Rows</span><span class="stat-value">${info.rows}</span></div>
        <div class="stat-item"><span class="stat-label">Columns</span><span class="stat-value">${info.columns}</span></div>
        <div class="stat-item"><span class="stat-label">Numeric</span><span class="stat-value">${numericCount}</span></div>
        <div class="stat-item"><span class="stat-label">Categorical</span><span class="stat-value">${catCount}</span></div>
        <div class="stat-item"><span class="stat-label">Missing</span><span class="stat-value">${info.missing_total}</span></div>
    `;

    const thead = `
        <thead>
            <tr>
                ${info.column_info.map((col) => `
                    <th>
                        <span>${escapeHtml(col.name)}</span>
                        <span class="th-sub">#${col.index} · ${col.kind}${col.missing > 0 ? ` · ${col.missing} null` : ""}</span>
                    </th>
                `).join("")}
            </tr>
        </thead>
    `;

    const tbody = `
        <tbody>
            ${info.preview.map((row) => `
                <tr>
                    ${info.column_names.map((name) => {
                        const val = row[name];
                        if (val === null || val === undefined) {
                            return `<td class="null-cell">null</td>`;
                        }
                        return `<td>${escapeHtml(val)}</td>`;
                    }).join("")}
                </tr>
            `).join("")}
        </tbody>
    `;

    el.previewTable.innerHTML = thead + tbody;
    el.previewTableWrap.hidden = false;
    el.togglePreviewBtn.textContent = "Hide preview";
    el.previewSection.hidden = false;
}

// Configuration
function renderConfig(info) {
    const defaultTarget = info.column_info.length - 1;
    el.targetSelect.innerHTML = info.column_info
        .map((col) => `
            <option value="${col.index}" ${col.index === defaultTarget ? "selected" : ""}>
                #${col.index} — ${escapeHtml(col.name)} (${col.kind}, ${col.unique} unique)
            </option>
        `)
        .join("");

    suggestTask(info.column_info[defaultTarget]);
    renderExcludeCheckboxes(info);
    renderAlgorithmCheckboxes();
    el.configSection.hidden = false;
}

function suggestTask(col) {
    if (!col) return;
    const suggested = col.kind === "numeric" && col.unique > 15 ? "regression" : "classification";
    const radio = el.configForm.querySelector(`input[name="model_type"][value="${suggested}"]`);
    if (radio) radio.checked = true;
}

function renderExcludeCheckboxes(info) {
    const targetIdx = Number(el.targetSelect.value);
    state.excludedCols.delete(targetIdx);

    el.excludeList.innerHTML = info.column_info
        .map((col) => {
            const isTarget = col.index === targetIdx;
            const checked = !isTarget && state.excludedCols.has(col.index);
            return `
                <label class="check-item ${isTarget ? "is-disabled" : ""}">
                    <input type="checkbox" data-col-idx="${col.index}" ${checked ? "checked" : ""} ${isTarget ? "disabled" : ""}>
                    <span class="check-text">${escapeHtml(col.name)}</span>
                    <span class="check-meta">${isTarget ? "target" : `#${col.index}`}</span>
                </label>
            `;
        })
        .join("");

    el.excludeList.querySelectorAll('input[type="checkbox"]').forEach((input) => {
        input.addEventListener("change", () => {
            const idx = Number(input.dataset.colIdx);
            if (input.checked) state.excludedCols.add(idx);
            else state.excludedCols.delete(idx);
        });
    });
}

function renderAlgorithmCheckboxes(keepSelection = false) {
    const task = getSelectedTask();
    const list = ALGORITHMS[task] || [];

    if (!keepSelection) {
        state.selectedAlgos = new Set(list.map((a) => a.key));
    }

    el.algorithmList.innerHTML = list
        .map((algo) => `
            <label class="check-item">
                <input type="checkbox" data-algo-key="${algo.key}" ${state.selectedAlgos.has(algo.key) ? "checked" : ""}>
                <span class="check-text">${escapeHtml(algo.label)}</span>
            </label>
        `)
        .join("");

    el.algorithmList.querySelectorAll('input[type="checkbox"]').forEach((input) => {
        input.addEventListener("change", () => {
            const key = input.dataset.algoKey;
            if (input.checked) state.selectedAlgos.add(key);
            else state.selectedAlgos.delete(key);
            if (state.resultsData && state.resultsData.model_type === getSelectedTask()) {
                renderResults(state.resultsData);
            }
        });
    });
}

// Normalize backend /accuracies response (supports both flat dict and structured object)
function normalizeResults(raw, payload) {
    if (raw && Array.isArray(raw.results)) {
        return raw;
    }

    const isReg = payload.model_type === "regression";
    const primary = isReg ? "r2" : "accuracy";

    const results = Object.entries(raw || {}).map(([key, value]) => {
        let metrics;
        if (isReg && value && typeof value === "object") {
            const mse = typeof value.mse === "number" ? value.mse : null;
            const rmse = mse !== null && mse >= 0 ? Math.sqrt(mse) : null;
            metrics = {
                r2: typeof value.r2 === "number" ? value.r2 : null,
                rmse: rmse !== null ? Number(rmse.toFixed(4)) : null,
                mae: typeof value.mae === "number" ? value.mae : null,
                mse: mse !== null ? Number(mse.toFixed(4)) : null,
                train_time_ms: value.train_time_ms ?? null,
            };
        } else {
            const acc = typeof value === "number" ? value : value?.accuracy ?? null;
            metrics = {
                accuracy: acc,
                precision: value?.precision ?? null,
                recall: value?.recall ?? null,
                f1: value?.f1 ?? null,
                train_time_ms: value?.train_time_ms ?? null,
            };
        }

        return {
            model: key,
            label: formatLabel(key, isReg),
            metrics,
            download_url: `/download/${key}`,
            error: null,
        };
    });

    const info = state.datasetInfo;
    const totalRows = info ? info.rows : 0;
    const testCount = Math.round(totalRows * payload.test_size);
    const trainCount = Math.max(0, totalRows - testCount);
    const targetCol = info?.column_info?.[payload.target_col];
    const featureCount = (info?.column_info || []).filter(
        (c) => c.index !== payload.target_col && !state.excludedCols.has(c.index)
    ).length;

    return {
        model_type: payload.model_type,
        primary_metric: primary,
        target_name: targetCol ? targetCol.name : `#${payload.target_col}`,
        samples: { total: totalRows, train: trainCount, test: testCount },
        feature_count: featureCount,
        results,
    };
}

// Run experiment
async function runExperiment(event) {
    event.preventDefault();
    if (!state.datasetInfo) {
        showToast("Upload a dataset first.", "error");
        return;
    }
    if (state.selectedAlgos.size === 0) {
        showToast("Select at least one algorithm to compare.", "error");
        return;
    }

    const payload = {
        model_type: getSelectedTask(),
        encoding: el.configForm.querySelector('[name="encoding"]').value,
        scaling: el.configForm.querySelector('[name="scaling"]').value,
        target_col: Number(el.targetSelect.value),
        columns_to_skip: Array.from(state.excludedCols).sort((a, b) => a - b),
        test_size: Number(el.testSizeSelect.value),
        random_state: Number(el.configForm.querySelector('[name="random_state"]').value) || 42,
    };

    setLoading(true);
    try {
        const cfgRes = await fetch("/model_selection", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const cfgData = await cfgRes.json();
        if (!cfgRes.ok) {
            throw new Error(cfgData.detail || "Invalid configuration.");
        }

        el.trainBtnText.textContent = "Training models...";
        const accRes = await fetch("/accuracies");
        const accData = await accRes.json();
        if (!accRes.ok) {
            throw new Error(accData.detail || "Training failed.");
        }

        const normalized = normalizeResults(accData, payload);
        state.resultsData = normalized;
        state.sortKey = normalized.primary_metric;
        state.sortDesc = true;

        renderResults(normalized);
        showToast("Experiment complete.", "success");
        el.resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (err) {
        showToast(err.message, "error");
    } finally {
        setLoading(false);
    }
}

function setLoading(loading) {
    el.trainBtn.disabled = loading;
    el.trainSpinner.hidden = !loading;
    el.trainBtnText.textContent = loading ? "Validating..." : "Run experiment";
}

// Render results
function renderResults(data) {
    const isReg = data.model_type === "regression";
    const primary = data.primary_metric;

    const filtered = data.results.filter((r) => state.selectedAlgos.has(r.model));
    const ranked = [...filtered].sort((a, b) => {
        if (a.error && !b.error) return 1;
        if (!a.error && b.error) return -1;
        const av = a.metrics?.[primary];
        const bv = b.metrics?.[primary];
        if (av === null || av === undefined) return 1;
        if (bv === null || bv === undefined) return -1;
        return bv - av;
    });

    const best = ranked.find((r) => !r.error && r.metrics && r.metrics[primary] !== null);
    const featureCount = data.feature_count
        ?? ((data.features?.numeric?.length || 0) + (data.features?.categorical?.length || 0));

    el.resultsSubtitle.textContent =
        `${isReg ? "Regression" : "Classification"} · Target: ${data.target_name} · ${data.samples.train} train / ${data.samples.test} test · ${featureCount} features`;

    if (best) {
        el.bestSummary.hidden = false;
        el.bestModelName.textContent = best.label;
        el.bestModelMeta.textContent = `Ranked #1 of ${filtered.length} selected model${filtered.length === 1 ? "" : "s"}`;
        el.bestMetricLabel.textContent = isReg ? "R² score" : "Accuracy";
        el.bestMetricValue.textContent = isReg
            ? formatMetric(best.metrics.r2, false)
            : formatMetric(best.metrics.accuracy, true);
        el.downloadBestBtn.href = best.download_url;
        el.downloadBestBtn.hidden = false;
    } else {
        el.bestSummary.hidden = true;
    }

    const allCols = isReg
        ? [
              { key: "r2", label: "R² score", pct: false, bar: true },
              { key: "rmse", label: "RMSE", pct: false },
              { key: "mae", label: "MAE", pct: false },
              { key: "mse", label: "MSE", pct: false },
              { key: "train_time_ms", label: "Time (ms)", pct: false, raw: true },
          ]
        : [
              { key: "accuracy", label: "Accuracy", pct: true, bar: true },
              { key: "precision", label: "Precision", pct: true },
              { key: "recall", label: "Recall", pct: true },
              { key: "f1", label: "F1 score", pct: true },
              { key: "train_time_ms", label: "Time (ms)", pct: false, raw: true },
          ];

    const cols = allCols.filter((c) =>
        filtered.some((r) => r.metrics && r.metrics[c.key] !== null && r.metrics[c.key] !== undefined)
    );

    const sorted = [...filtered].sort((a, b) => {
        if (a.error && !b.error) return 1;
        if (!a.error && b.error) return -1;
        const av = a.metrics?.[state.sortKey];
        const bv = b.metrics?.[state.sortKey];
        if (av === null || av === undefined) return 1;
        if (bv === null || bv === undefined) return -1;
        return state.sortDesc ? bv - av : av - bv;
    });

    const thead = `
        <thead>
            <tr>
                <th>Model</th>
                ${cols.map((c) => {
                    const arrow = state.sortKey === c.key ? (state.sortDesc ? " ↓" : " ↑") : "";
                    return `<th class="sortable" data-sort-key="${c.key}">${c.label}${arrow}</th>`;
                }).join("")}
                <th>Artifact</th>
            </tr>
        </thead>
    `;

    const tbody = sorted.length === 0
        ? `<tbody><tr><td class="empty-row" colspan="${cols.length + 2}">No algorithms selected. Check one or more above to view results.</td></tr></tbody>`
        : `
            <tbody>
                ${sorted.map((item) => {
                    const isBest = best && item.model === best.model;
                    if (item.error) {
                        return `
                            <tr>
                                <td><span class="model-name-cell">${escapeHtml(item.label)}</span></td>
                                <td colspan="${cols.length}"><span class="error-text">${escapeHtml(item.error)}</span></td>
                                <td>—</td>
                            </tr>
                        `;
                    }
                    return `
                        <tr class="${isBest ? "is-best" : ""}">
                            <td>
                                <span class="model-name-cell">
                                    ${escapeHtml(item.label)}
                                    ${isBest ? '<span class="best-tag">Best</span>' : ""}
                                </span>
                            </td>
                            ${cols.map((c) => {
                                const val = item.metrics?.[c.key];
                                const text = c.raw ? `${val ?? "—"}` : formatMetric(val, c.pct);
                                if (c.bar && val !== null && val !== undefined) {
                                    const width = Math.max(2, Math.min(100, Math.abs(val) * 100));
                                    return `
                                        <td class="num-cell">
                                            <span class="score-cell">
                                                <span class="mini-track"><span class="mini-fill ${val < 0 ? "neg" : ""}" style="width: ${width.toFixed(1)}%"></span></span>
                                                <span>${text}</span>
                                            </span>
                                        </td>
                                    `;
                                }
                                return `<td class="num-cell">${text}</td>`;
                            }).join("")}
                            <td><a href="${item.download_url}" class="btn btn-secondary btn-table">Download</a></td>
                        </tr>
                    `;
                }).join("")}
            </tbody>
        `;

    el.resultsTable.innerHTML = thead + tbody;
    el.resultsTable.querySelectorAll("th.sortable").forEach((th) => {
        th.addEventListener("click", () => {
            const key = th.dataset.sortKey;
            if (state.sortKey === key) {
                state.sortDesc = !state.sortDesc;
            } else {
                state.sortKey = key;
                state.sortDesc = !["rmse", "mae", "mse", "train_time_ms"].includes(key);
            }
            renderResults(data);
        });
    });

    el.resultsSection.hidden = false;
}

function exportCsv() {
    const data = state.resultsData;
    if (!data) return;
    const isReg = data.model_type === "regression";
    const metricKeys = isReg
        ? ["r2", "rmse", "mae", "mse", "train_time_ms"]
        : ["accuracy", "precision", "recall", "f1", "train_time_ms"];

    const filtered = data.results.filter((r) => state.selectedAlgos.has(r.model));
    const header = ["model", "label", ...metricKeys, "error"].join(",");
    const rows = filtered.map((r) => [
        r.model,
        `"${r.label}"`,
        ...metricKeys.map((k) => (r.metrics ? r.metrics[k] ?? "" : "")),
        `"${(r.error || "").replace(/"/g, '""')}"`,
    ].join(","));

    const blob = new Blob([[header, ...rows].join("\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `modelforge_${data.model_type}_results.csv`;
    a.click();
    URL.revokeObjectURL(url);
}

function resetExperiment() {
    state.datasetInfo = null;
    state.excludedCols.clear();
    state.resultsData = null;
    el.fileInput.value = "";
    el.dropzone.hidden = false;
    el.uploadStatus.hidden = true;
    el.previewSection.hidden = true;
    el.configSection.hidden = true;
    el.resultsSection.hidden = true;
    el.resetBtn.hidden = true;
    window.scrollTo({ top: 0, behavior: "smooth" });
}

// Events
el.browseBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    el.fileInput.click();
});
el.dropzone.addEventListener("click", () => el.fileInput.click());
el.dropzone.addEventListener("keydown", (e) => {
    if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        el.fileInput.click();
    }
});
el.dropzone.addEventListener("dragover", (e) => {
    e.preventDefault();
    el.dropzone.classList.add("dragover");
});
el.dropzone.addEventListener("dragleave", () => el.dropzone.classList.remove("dragover"));
el.dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    el.dropzone.classList.remove("dragover");
    uploadFile(e.dataTransfer.files[0]);
});
el.fileInput.addEventListener("change", (e) => uploadFile(e.target.files[0]));
el.changeFileBtn.addEventListener("click", () => el.fileInput.click());

el.togglePreviewBtn.addEventListener("click", () => {
    state.previewOpen = !state.previewOpen;
    el.previewTableWrap.hidden = !state.previewOpen;
    el.togglePreviewBtn.textContent = state.previewOpen ? "Hide preview" : "Show preview";
});

el.targetSelect.addEventListener("change", () => {
    if (!state.datasetInfo) return;
    suggestTask(state.datasetInfo.column_info[Number(el.targetSelect.value)]);
    renderExcludeCheckboxes(state.datasetInfo);
    renderAlgorithmCheckboxes();
});

el.configForm.querySelectorAll('input[name="model_type"]').forEach((radio) => {
    radio.addEventListener("change", () => renderAlgorithmCheckboxes());
});

el.selectAllAlgoBtn.addEventListener("click", () => {
    const task = getSelectedTask();
    state.selectedAlgos = new Set(ALGORITHMS[task].map((a) => a.key));
    renderAlgorithmCheckboxes(true);
    if (state.resultsData && state.resultsData.model_type === task) renderResults(state.resultsData);
});

el.clearAlgoBtn.addEventListener("click", () => {
    state.selectedAlgos.clear();
    renderAlgorithmCheckboxes(true);
    if (state.resultsData && state.resultsData.model_type === getSelectedTask()) renderResults(state.resultsData);
});

el.configForm.addEventListener("submit", runExperiment);
el.exportCsvBtn.addEventListener("click", exportCsv);
el.resetBtn.addEventListener("click", resetExperiment);

// Init
checkHealth();
