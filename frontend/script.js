const authPanel = document.getElementById("authPanel");
const chatPanel = document.getElementById("chatPanel");
const authMessage = document.getElementById("authMessage");
const chatMessage = document.getElementById("chatMessage");
const chatStream = document.getElementById("chatStream");
const usernameLabel = document.getElementById("usernameLabel");
const avatarFace = document.getElementById("avatarFace");
const avatarLabel = document.getElementById("avatarLabel");
const avatarHint = document.getElementById("avatarHint");
const messageInput = document.getElementById("messageInput");

const emotionMap = {
    happy: {
        label: "Cheering you on",
        hint: "Buddy is glowing with you and inviting you to stay in the good moment a little longer.",
    },
    sad: {
        label: "Soft and caring",
        hint: "Buddy is slowing down, listening gently, and making space for your feelings.",
    },
    angry: {
        label: "Grounded and steady",
        hint: "Buddy is helping you cool the heat and put words around what happened.",
    },
    neutral: {
        label: "Calm and ready",
        hint: "Buddy is here, open-hearted, and ready to listen without pressure.",
    },
};

document.querySelectorAll(".tab").forEach((tab) => {
    tab.addEventListener("click", () => {
        document.querySelectorAll(".tab").forEach((button) => button.classList.remove("active"));
        document.querySelectorAll(".auth-form").forEach((form) => form.classList.remove("active"));
        tab.classList.add("active");
        document.getElementById(`${tab.dataset.tab}Form`).classList.add("active");
        authMessage.textContent = "";
    });
});

document.getElementById("signupForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    await handleAuth("/api/signup", new FormData(event.currentTarget));
});

document.getElementById("loginForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    await handleAuth("/api/login", new FormData(event.currentTarget));
});

document.getElementById("guestButton").addEventListener("click", async () => {
    await startGuestSession();
});

async function startGuestSession() {
    authMessage.textContent = "Opening Buddy for you...";
    try {
        const response = await fetch("/api/guest", { method: "POST" });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Could not start guest session.");
        }
        authMessage.textContent = data.message;
        await initializeChat(data.user);
    } catch (error) {
        authMessage.textContent = error.message;
    }
}

document.getElementById("logoutButton").addEventListener("click", async () => {
    const response = await fetch("/api/logout", { method: "POST" });
    if (response.ok) {
        toggleApp(false);
        chatStream.innerHTML = "";
        chatMessage.textContent = "";
    }
});

document.getElementById("chatForm").addEventListener("submit", async (event) => {
    event.preventDefault();
    const input = document.getElementById("messageInput");
    const message = input.value.trim();

    if (!message) {
        return;
    }

    appendMessage("user", message, new Date().toISOString());
    input.value = "";
    chatMessage.textContent = "Thinking...";

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message }),
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to send message.");
        }

        appendMessage("bot", data.reply, data.timestamp, data.emotion);
        updateAvatar(data.emotion);
        chatMessage.textContent = "";
    } catch (error) {
        chatMessage.textContent = error.message;
    }
});

async function handleAuth(endpoint, formData) {
    authMessage.textContent = "Please wait...";

    const payload = {
        username: formData.get("username"),
        password: formData.get("password"),
    };

    try {
        const response = await fetch(endpoint, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Authentication failed.");
        }

        authMessage.textContent = data.message;
        await initializeChat(data.user);
    } catch (error) {
        authMessage.textContent = error.message;
    }
}

async function initializeChat(user) {
    usernameLabel.textContent = user.guest ? `${user.username} in guest mode` : user.username;
    toggleApp(true);
    chatStream.innerHTML = "";
    updateAvatar("neutral");
    await loadHistory();
}

function toggleApp(isAuthenticated) {
    authPanel.classList.toggle("hidden", isAuthenticated);
    chatPanel.classList.toggle("hidden", !isAuthenticated);
}

async function loadHistory() {
    chatMessage.textContent = "Loading chat history...";
    try {
        const response = await fetch("/api/history");
        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Could not load history.");
        }

        data.messages.forEach((item) => {
            appendMessage("user", item.user_message, item.timestamp);
            appendMessage("bot", item.bot_response, item.timestamp, item.emotion);
            updateAvatar(item.emotion);
        });

        if (data.messages.length === 0) {
            chatMessage.textContent = "Buddy is here. Start with whatever feels easiest to say.";
            appendWelcomeMessage();
        } else {
            chatMessage.textContent = "";
        }
    } catch (error) {
        chatMessage.textContent = error.message;
    }
}

function appendMessage(type, text, timestamp, emotion = null) {
    const wrapper = document.createElement("article");
    wrapper.className = `message ${type}`;

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = text;

    const meta = document.createElement("div");
    meta.className = "meta";
    meta.textContent = formatTimestamp(timestamp);

    wrapper.appendChild(bubble);

    if (type === "bot" && emotion) {
        const badge = document.createElement("div");
        badge.className = "emotion-badge";
        badge.textContent = emotionMap[emotion].label;
        wrapper.appendChild(badge);
    }

    wrapper.appendChild(meta);
    chatStream.appendChild(wrapper);
    chatStream.scrollTop = chatStream.scrollHeight;
}

function updateAvatar(emotion) {
    const state = emotionMap[emotion] || emotionMap.neutral;
    avatarFace.dataset.mood = emotion;
    avatarLabel.textContent = state.label;
    avatarHint.textContent = state.hint;
}

function formatTimestamp(rawTimestamp) {
    const date = new Date(rawTimestamp);
    if (Number.isNaN(date.getTime())) {
        return rawTimestamp;
    }
    return date.toLocaleString([], {
        day: "2-digit",
        month: "short",
        hour: "2-digit",
        minute: "2-digit",
    });
}

async function restoreSession() {
    try {
        const response = await fetch("/api/session");
        const data = await response.json();
        if (data.authenticated) {
            await initializeChat(data.user);
        }
    } catch (error) {
        authMessage.textContent = "Unable to restore session.";
    }
}

function appendWelcomeMessage() {
    const existingWelcome = chatStream.querySelector(".message.bot.welcome");
    if (existingWelcome) {
        return;
    }

    const wrapper = document.createElement("article");
    wrapper.className = "message bot welcome";

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.textContent = "Hi, I am Buddy. You can vent, celebrate, or just sit here with me for a minute. What feels most true right now?";

    wrapper.appendChild(bubble);
    chatStream.appendChild(wrapper);
}

document.querySelectorAll(".starter-chip").forEach((button) => {
    button.addEventListener("click", async () => {
        if (!chatPanel.classList.contains("hidden")) {
            messageInput.value = button.dataset.message;
            messageInput.focus();
            return;
        }

        await startGuestSession();
        messageInput.value = button.dataset.message;
        messageInput.focus();
    });
});

restoreSession();
