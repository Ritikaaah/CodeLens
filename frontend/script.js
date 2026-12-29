// =====================================
// CODELENS - FRONTEND LOGIC
// =====================================

// Get the important HTML elements.
const codeInput = document.getElementById("code-input");
const reviewButton = document.getElementById("review-button");
const resultsContent = document.getElementById("results-content");


// =====================================
// HELPER: CREATE AN HTML ELEMENT
// =====================================

function createElement(tag, className, text = "") {
    const element = document.createElement(tag);

    if (className) {
        element.className = className;
    }

    element.textContent = text;

    return element;
}


// =====================================
// DISPLAY AN ERROR
// =====================================

function showError(message) {
    resultsContent.className = "results-content";
    resultsContent.replaceChildren();

    const heading = createElement(
        "h3",
        "error-heading",
        "Review could not be completed"
    );

    const description = createElement(
        "p",
        "error-message",
        message
    );

    resultsContent.append(heading, description);
}


// =====================================
// DISPLAY REVIEW RESULTS
// =====================================

function displayResults(result) {
    resultsContent.className = "results-content";
    resultsContent.replaceChildren();

    // Summary statistics.
    const summary = createElement("div", "review-summary");

    const stats = [
        {
            label: "Total Issues",
            value: result.total_issues ?? 0
        },
        {
            label: "Code Quality",
            value: result.findings.filter(
                item => item.tool === "ruff"
            ).length
        },
        {
            label: "Security",
            value: result.tool_errors?.some(
                error => error.tool === "bandit"
            )
                ? "N/A"
                : result.findings.filter(
                    item => item.tool === "bandit"
                ).length
        },
        {
            label: "AI Observations",
            value: result.ai_findings?.length ?? 0
        }
    ];

    stats.forEach(stat => {
        const card = createElement("div", "stat-card");

        card.append(
            createElement("span", "stat-value", String(stat.value)),
            createElement("span", "stat-label", stat.label)
        );

        summary.appendChild(card);
    });

    resultsContent.appendChild(summary);

    // Analyzer errors.
    if (result.tool_errors?.length > 0) {
        const errorSection = createElement(
            "div",
            "analysis-warning"
        );

        const warningHeading = createElement(
            "h4",
            "",
            "Partial Analysis"
        );

        const warningMessage = createElement(
            "p",
            "",
            "Some analysis tools could not complete their checks:"
        );

        errorSection.append(warningHeading, warningMessage);

        result.tool_errors.forEach(error => {
            const errorMessage = createElement(
                "p",
                "",
                `${error.tool.toUpperCase()}: ${
                    error.tool === "bandit"
                        ? "Could not analyze the file because it contains invalid Python syntax."
                        : "Could not complete the analysis. Please try again."
                }`
            );

            errorSection.appendChild(errorMessage);
        });

        resultsContent.appendChild(errorSection);
    }

    
    // Static analysis findings.
    const findingsHeading = createElement(
        "h3",
        "result-heading",
        "Static Analysis Findings"
    );

    resultsContent.appendChild(findingsHeading);

    if (result.findings.length === 0) {
        resultsContent.appendChild(
            createElement(
                "p",
                "no-issues",
                "No issues were detected by the static analysis tools."
            )
        );
    } else {
        result.findings.forEach(finding => {

            // Create an expandable card.
            const card = createElement("details", "finding-card");

            // Create the clickable heading.
            const summary = createElement("summary", "finding-summary");

            const title = createElement(
                "h4",
                "finding-title",
                `${finding.tool.toUpperCase()} · ${finding.issue}`
            );

            const severityLevel = finding.severity.toLowerCase();

            const severity = createElement(
                "span",
                `severity-tag severity-${severityLevel}`,
                finding.severity
            );

            summary.append(title, severity);

            // Information visible after expanding.
            const details = createElement("div", "finding-details");

            const description = createElement(
                "p",
                "finding-description",
                finding.description
            );

            const line = createElement(
                "span",
                "finding-line",
                `Line ${finding.line}`
            );

            details.append(description, line);

            card.append(summary, details);
            resultsContent.appendChild(card);
        });
    }

    // Structured AI observations.
    const aiFindingsHeading = createElement(
        "h3",
        "result-heading",
        "AI Observations"
    );

    resultsContent.appendChild(aiFindingsHeading);

    if (result.ai_findings?.length > 0) {
        result.ai_findings.forEach(finding => {
            const card = createElement("div", "finding-card ai-observation-card");

            const title = createElement(
                "h4",
                "finding-title",
                finding.title
            );

            const category = createElement(
                "span",
                "severity-tag",
                finding.category.replaceAll("_", " ")
            );

            const description = createElement(
                "p",
                "finding-description",
                finding.description
            );

            card.append(title, category, description);
            resultsContent.appendChild(card);
        });
    } else {
        resultsContent.appendChild(
            createElement(
                "p",
                "no-issues",
                "No additional AI observations."
            )
        );
    }

    // Gemini AI review.
    const aiHeading = createElement(
        "h3",
        "result-heading ai-heading",
        "AI Code Review"
    );

    const aiCard = createElement("div", "ai-review-card");

    const aiAvailable = result.ai_review_status === "completed";

    const aiLabel = createElement(
        "span",
        `ai-label ${aiAvailable ? "ai-status-success" : "ai-status-warning"}`,
        aiAvailable
            ? "Gemini review completed"
            : "Gemini temporarily unavailable"
    );

    const aiText = createElement("div", "ai-review-text");

    const reviewMarkdown =
        result.ai_review ||
        result.ai_review_message ||
        "No AI review was returned.";

    if (window.marked && window.DOMPurify) {
    aiText.innerHTML = DOMPurify.sanitize(
        marked.parse(reviewMarkdown)
        );
    } else {
        aiText.textContent = reviewMarkdown;
}

aiCard.append(aiLabel, aiText);

    resultsContent.append(aiHeading, aiCard);
}


// =====================================
// REVIEW CODE BUTTON
// =====================================

reviewButton.addEventListener("click", async () => {

    const code = codeInput.value;

    // Prevent empty submissions.
    if (!code.trim()) {
        showError("Please enter some Python code before reviewing.");
        return;
    }

    // Show loading state.
    reviewButton.disabled = true;
    reviewButton.textContent = "Analyzing...";

    resultsContent.replaceChildren(
        createElement(
            "p",
            "loading-message",
            "Analyzing your code with Ruff, Bandit and Gemini..."
        )
    );

    try {

        // Send code to the FastAPI backend.
        const response = await fetch(
            "http://127.0.0.1:8000/review",
            {
                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({
                    code: code
                })
            }
        );

        const result = await response.json();

        // Handle backend errors.
        if (!response.ok) {
            throw new Error(
                result.detail || "Something went wrong."
            );
        }

        // Display the returned review.
        displayResults(result);

    } catch (error) {

        console.error("CodeLens review error:", error);

        showError(
            error.message || "Unable to connect to the CodeLens API."
        );

    } finally {

        // Restore the button.
        reviewButton.disabled = false;
        reviewButton.textContent = "Review Code →";
    }
});
