document.addEventListener('DOMContentLoaded', () => {
    const toggleBtn = document.getElementById('chat-toggle-btn');
    const chatContainer = document.getElementById('chatbot-container');
    const userInput = document.getElementById('user-input');

    if (toggleBtn) {
        toggleBtn.addEventListener('click', () => {
            chatContainer.classList.toggle('active');
            if(chatContainer.classList.contains('active')) {
                userInput.focus();
            }
        });
    }

    if (userInput) {
        userInput.addEventListener('keypress', (event) => {
            if (event.key === "Enter") {
                sendMessage();
            }
        });
    }
});

function sendMessage() {
    var userMessage = document.getElementById("user-input").value;
    if (userMessage.trim() === "") return;
    displayUserMessage(userMessage);
    document.getElementById("user-input").value = "";
    fetch('/get?msg=' + encodeURIComponent(userMessage))
        .then(response => response.text())
        .then(data => displayBotMessage(data))
        .catch(error => console.error('Error:', error));
}

function sendPresetMessage(message) {
    displayUserMessage(message);
    fetch('/get?msg=' + encodeURIComponent(message))
        .then(response => response.text())
        .then(data => displayBotMessage(data))
        .catch(error => console.error('Error:', error));
}

function displayUserMessage(message) {
    var chatDisplay = document.getElementById("chat-display");
    chatDisplay.appendChild(createChatMessage(message, "user-message"));
    chatDisplay.scrollTop = chatDisplay.scrollHeight;
}

function displayBotMessage(message) {
    var chatDisplay = document.getElementById("chat-display");
    var lines = message.split('\n');
    lines.forEach(line => {
        if(line.trim() !== "") {
            chatDisplay.appendChild(createChatMessage(line, "bot-message"));
        }
    });
    chatDisplay.scrollTop = chatDisplay.scrollHeight;
}

function createChatMessage(message, className) {
    const element = document.createElement("div");
    element.className = className;
    element.textContent = message;
    return element;
}
