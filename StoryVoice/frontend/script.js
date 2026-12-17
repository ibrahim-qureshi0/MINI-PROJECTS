
const API_URL = "https://qfs7wtgzy7.execute-api.ap-southeast-2.amazonaws.com";

const form = document.getElementById("story-form");
const message = document.getElementById("message");
const audioSection = document.getElementById("audio-section");
const audioPlayer = document.getElementById("audio-player");
const downloadLink = document.getElementById("download-link");
const generateButton = document.getElementById("generate-btn");

form.addEventListener("submit", async function(event) {
    event.preventDefault();

    const title = document.getElementById("title").value.trim();
    const language = document.getElementById("language").value;
    const story = document.getElementById("story").value.trim();

    generateButton.disabled = true;
    generateButton.textContent = "Generating Audio...";
    message.textContent = "Please wait while your audio is generated.";
    message.style.color = "#6854d9";

    audioSection.hidden = true;
    audioPlayer.removeAttribute("src");
    downloadLink.removeAttribute("href");

    try {
        // Step 1: Save the story
        const saveResponse = await fetch(`${API_URL}/stories`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                title,
                language,
                story
            })
        });

        const savedStory = await saveResponse.json();

        if (!saveResponse.ok) {
            throw new Error(savedStory.error || "Could not save story.");
        }

        const storyId = savedStory.storyId;

        if (!storyId) {
            throw new Error("Story saved, but no story ID was returned.");
        }

        // Step 2: Generate audio
        const audioResponse = await fetch(
            `${API_URL}/stories/${encodeURIComponent(storyId)}/audio`,
            {
                method: "POST"
            }
        );

        const audioResult = await audioResponse.json();

        if (!audioResponse.ok) {
            throw new Error(audioResult.error || "Audio generation failed.");
        }

        // Step 3: Get the audio playback URL
        const urlResponse = await fetch(
            `${API_URL}/stories/${encodeURIComponent(storyId)}/audio`
        );

        const urlResult = await urlResponse.json();

        if (!urlResponse.ok || !urlResult.audioUrl) {
            throw new Error(urlResult.error || "Could not retrieve audio.");
        }

        audioPlayer.src = urlResult.audioUrl;
        downloadLink.href = urlResult.audioUrl;

        audioSection.hidden = false;
        message.textContent = "Your story audio is ready!";
        message.style.color = "green";

    } catch (error) {
        message.textContent = "Sorry, something went wrong. Please try again.";
        message.style.color = "#d64545";

    } finally {
        generateButton.disabled = false;
        generateButton.textContent = "Generate Audio";
    }
});
