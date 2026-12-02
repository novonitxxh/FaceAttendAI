
const video = document.getElementById("camera");
const canvas = document.getElementById("canvas");

const startCamera = document.getElementById("startCamera");
const captureBtn = document.getElementById("captureBtn");

const captureStatus = document.getElementById("captureStatus");
const message = document.getElementById("message");

let stream = null;
let capturedImages = [];

startCamera.addEventListener("click", async () => {

    try {
        stream = await navigator.mediaDevices.getUserMedia({
            video: true
        });

        video.srcObject = stream;

        message.textContent = "Camera started successfully.";

    } catch (error) {
        message.textContent = "Could not access webcam. Check camera permissions.";
    }

});

captureBtn.addEventListener("click", () => {

    if (!stream) {
        alert("Please start the camera first.");
        return;
    }

    if (capturedImages.length >= 5) {
        alert("You have already captured 5 images.");
        return;
    }

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    const context = canvas.getContext("2d");

    context.drawImage(video, 0, 0);

    canvas.toBlob(blob => {

        capturedImages.push(blob);

        captureStatus.textContent =
            `Captured images: ${capturedImages.length} / 5`;

    }, "image/jpeg");

});


document.getElementById("registrationForm")
.addEventListener("submit", async (event) => {

    event.preventDefault();

    const studentId = document.getElementById("studentId").value.trim();
    const studentName = document.getElementById("studentName").value.trim();
    const consent = document.getElementById("consent").checked;

    if (!consent) {
        alert("Student consent is required.");
        return;
    }

    if (capturedImages.length !== 5) {
        alert("Please capture all 5 face images.");
        return;
    }

    const formData = new FormData();

    formData.append("student_id", studentId);
    formData.append("student_name", studentName);

    capturedImages.forEach((image, index) => {
        formData.append("images", image, `face_${index + 1}.jpg`);
    });

    message.textContent = "Registering student. Please wait...";

    try {

        const response = await fetch("/api/register_student", {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Registration failed.");
        }

        message.textContent = result.message;

        capturedImages = [];

        captureStatus.textContent = "Captured images: 0 / 5";

    } catch (error) {

        message.textContent = error.message;

    }

});


window.addEventListener("beforeunload", () => {

    if (stream) {
        stream.getTracks().forEach(track => track.stop());
    }

});
