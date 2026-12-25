const actionMessage = document.getElementById("action-message");

function showMessage(message, isError = false) {
    if (!actionMessage) {
        return;
    }

    actionMessage.textContent = message;
    actionMessage.classList.toggle("error-message", isError);
}

async function sendRequest(url, options = {}) {
    const response = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Не удалось выполнить операцию");
    }

    return data;
}

document.querySelectorAll(".start-session").forEach((button) => {
    button.addEventListener("click", async () => {
        button.disabled = true;

        try {
            await sendRequest("/api/sessions/start", {
                method: "POST",
                body: JSON.stringify({ tariff_id: button.dataset.tariffId }),
            });
            window.location.reload();
        } catch (error) {
            showMessage(error.message, true);
            button.disabled = false;
        }
    });
});

const topUpButton = document.getElementById("top-up-balance");
if (topUpButton) {
    topUpButton.addEventListener("click", async () => {
        const amount = prompt("Введите сумму пополнения в рублях:", "1000");
        if (amount === null) {
            return;
        }

        try {
            const data = await sendRequest("/api/balance/top-up", {
                method: "POST",
                body: JSON.stringify({ amount }),
            });
            showMessage(`Баланс пополнен. Сейчас: ${data.balance.toFixed(2)} ₽`);
            window.location.reload();
        } catch (error) {
            showMessage(error.message, true);
        }
    });
}

const endSessionButton = document.getElementById("end-session");
if (endSessionButton) {
    endSessionButton.addEventListener("click", async () => {
        if (!confirm("Вы действительно хотите завершить сессию?")) {
            return;
        }

        try {
            await sendRequest(`/api/sessions/${endSessionButton.dataset.sessionId}/end`, {
                method: "POST",
            });
            window.location.reload();
        } catch (error) {
            showMessage(error.message, true);
        }
    });
}

const extendSessionButton = document.getElementById("extend-session");
if (extendSessionButton) {
    extendSessionButton.addEventListener("click", async () => {
        const tariff = document.getElementById("extend-tariff");

        try {
            await sendRequest(`/api/sessions/${extendSessionButton.dataset.sessionId}/extend`, {
                method: "POST",
                body: JSON.stringify({ tariff_id: tariff.value }),
            });
            window.location.reload();
        } catch (error) {
            showMessage(error.message, true);
        }
    });
}

const timer = document.getElementById("session-timer");
if (timer) {
    const endAt = new Date(timer.dataset.endAt).getTime();

    function updateTimer() {
        const remaining = Math.max(0, endAt - Date.now());
        const totalSeconds = Math.floor(remaining / 1000);
        const hours = String(Math.floor(totalSeconds / 3600)).padStart(2, "0");
        const minutes = String(Math.floor((totalSeconds % 3600) / 60)).padStart(2, "0");
        const seconds = String(totalSeconds % 60).padStart(2, "0");
        timer.textContent = `${hours}:${minutes}:${seconds}`;

        if (remaining === 0) {
            showMessage("Время сессии закончилось. Завершите её.", true);
        }
    }

    updateTimer();
    setInterval(updateTimer, 1000);
}
