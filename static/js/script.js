
async function loadDashboard() {

    try {

        const studentResponse = await fetch("/api/students");
        const studentData = await studentResponse.json();

        document.getElementById("totalStudents").textContent =
            studentData.total_students;

        const attendanceResponse = await fetch("/api/attendance");
        const attendanceData = await attendanceResponse.json();

        document.getElementById("presentToday").textContent =
            attendanceData.present_today;

        const table = document.getElementById("attendanceTable");

        if (attendanceData.records.length === 0) {

            table.innerHTML = `
                <tr>
                    <td colspan="5">No attendance records found.</td>
                </tr>`;

        } else {

            table.innerHTML = attendanceData.records.map(record => `
                <tr>
                    <td>${record["Student ID"]}</td>
                    <td>${record["Student Name"]}</td>
                    <td>${record["Date"]}</td>
                    <td>${record["Time"]}</td>
                    <td>Present</td>
                </tr>
            `).join("");
        }

    } catch (error) {
        console.error("Dashboard error:", error);
    }
}


const startBtn = document.getElementById("startBtn");
const stopBtn = document.getElementById("stopBtn");

const cameraFeed = document.getElementById("cameraFeed");
const cameraMessage = document.getElementById("cameraMessage");


startBtn.addEventListener("click", async function () {

    startBtn.disabled = true;

    try {

        const response = await fetch("/start_recognition", {
            method: "POST"
        });

        if (!response.ok) {
            throw new Error("Could not start recognition.");
        }

        cameraMessage.style.display = "none";
        cameraFeed.style.display = "block";

        cameraFeed.src = "/video_feed?t=" + Date.now();

        startBtn.style.display = "none";
        stopBtn.style.display = "inline-block";

    } catch (error) {

        alert(error.message);
        startBtn.disabled = false;

    }

});


stopBtn.addEventListener("click", async function () {

    try {

        await fetch("/stop_recognition", {
            method: "POST"
        });

        cameraFeed.src = "";
        cameraFeed.style.display = "none";

        cameraMessage.style.display = "flex";

        startBtn.style.display = "inline-block";
        startBtn.disabled = false;

        stopBtn.style.display = "none";

        loadDashboard();

    } catch (error) {

        alert("Could not stop recognition.");

    }

});


document.addEventListener("DOMContentLoaded", loadDashboard);
