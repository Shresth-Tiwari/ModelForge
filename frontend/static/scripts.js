const addBtn = document.getElementById("addBtn");
const form = document.getElementById("datasetForm");

// Toggle form visibility
addBtn.addEventListener("click", () => {
    const isHidden = form.style.display === "none";

    form.style.display = isHidden ? "block" : "none";
    addBtn.textContent = isHidden ? "×" : "+";
});


// Form submission
form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const submitBtn = form.querySelector(".submit-btn");
    const fileInput = form.querySelector('input[name="file"]');

    try {
        submitBtn.disabled = true;
        submitBtn.textContent = "Uploading...";

        // 1. Get uploaded file
        const file = fileInput.files[0];

        if (!file) {
            throw new Error("Please select a dataset.");
        }

        // 2. Upload dataset
        const uploadData = new FormData();
        uploadData.append("file", file);

        const uploadResponse = await fetch("/Upload", {
            method: "POST",
            body: uploadData
        });

        const uploadResult = await uploadResponse.json();

        if (!uploadResponse.ok) {
            throw new Error(uploadResult.detail || "File upload failed.");
        }

        // 3. Collect configuration
        submitBtn.textContent = "Processing...";

        const columnsToSkipInput =
            form.querySelector('[name="columns_to_skip"]').value;

        const columnsToSkip = columnsToSkipInput.trim()
            ? columnsToSkipInput.split(",").map(col => Number(col.trim()))
            : [];

        if (columnsToSkip.some(col => !Number.isInteger(col) || col < 0)) {
            throw new Error("Invalid columns to skip.");
        }

        const userInputs = {
            model_type: form.querySelector('[name="model_type"]').value,
            encoding: form.querySelector('[name="encoding"]').value,
            scaling: form.querySelector('[name="scaling"]').value,
            target_col: Number(form.querySelector('[name="target_col"]').value),
            columns_to_skip: columnsToSkip
        };

        // 4. Send configuration
        const modelResponse = await fetch("/model_selection", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(userInputs)
        });

        const modelResult = await modelResponse.json();

        if (!modelResponse.ok) {
            throw new Error(modelResult.detail || "Configuration failed.");
        }

        alert("Dataset uploaded and configuration submitted successfully!");

        console.log("Upload:", uploadResult);
        console.log("Model Configuration:", modelResult);

    } catch (error) {
        alert(error.message);
        console.error(error);

    } finally {
        submitBtn.disabled = false;
        submitBtn.textContent = "Start Experiment →";
    }
});