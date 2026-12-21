
// ============================================
// NUMBER GUESSING GAME
// Frontend: HTML + CSS + JavaScript
// Storage: localStorage
// Mode: Fully Offline
// ============================================


// 1. HTML ELEMENTS

const loginContainer = document.getElementById("loginContainer");
const usernameInput = document.getElementById("usernameInput");
const registerButton = document.getElementById("registerButton");
const loginMessage = document.getElementById("loginMessage");

const gameContainer = document.getElementById("gameContainer");
const difficulty = document.getElementById("difficulty");
const guessInput = document.getElementById("guessInput");
const guessButton = document.getElementById("guessButton");
const restartButton = document.getElementById("restartButton");

const message = document.getElementById("message");
const attemptsDisplay = document.getElementById("attempts");
const scoreDisplay = document.getElementById("score");


// 2. GAME VARIABLES

let username = localStorage.getItem("username");

let maxNumber = 10;
let maxAttempts = 5;
let attemptsLeft = 0;

let secretNumber = 0;
let gameOver = true;
let roundScore = 0;


// 3. LOCAL STORAGE HELPERS

function getTotalScore() {
    return Number(localStorage.getItem("total_score")) || 0;
}

function saveTotalScore(score) {
    localStorage.setItem("total_score", score);
}

function getHistory() {
    return JSON.parse(localStorage.getItem("game_history")) || [];
}

function saveGame(result) {

    const history = getHistory();

    history.push({
        username: username,
        difficulty: difficulty.value,
        secretNumber: secretNumber,
        attemptsUsed: maxAttempts - attemptsLeft,
        result: result,
        score: roundScore,
        date: new Date().toLocaleString()
    });

    localStorage.setItem("game_history", JSON.stringify(history));
}


// 4. REGISTER PLAYER

function registerPlayer() {

    const enteredUsername = usernameInput.value.trim();

    if (!enteredUsername) {
        loginMessage.textContent = "Please enter a username!";
        return;
    }

    username = enteredUsername;

    localStorage.setItem("username", username);

    showGame();

    startGame();
}


// 5. SHOW GAME SCREEN

function showGame() {

    loginContainer.hidden = true;
    gameContainer.hidden = false;

    message.textContent = `Welcome, ${username}! 🎯`;
}


// 6. LOGOUT PLAYER

function logoutPlayer() {

    localStorage.removeItem("username");

    username = null;
    gameOver = true;

    gameContainer.hidden = true;
    loginContainer.hidden = false;

    usernameInput.value = "";
    loginMessage.textContent = "Please enter your username.";
}


// 7. CHECK REMEMBERED PLAYER

function checkRememberedPlayer() {

    if (username) {

        showGame();
        startGame();

    } else {

        loginContainer.hidden = false;
        gameContainer.hidden = true;

    }
}


// 8. START GAME

function startGame() {

    if (!username) {
        message.textContent = "Please register first!";
        return;
    }

    const selectedDifficulty = difficulty.value;

    // Set difficulty

    if (selectedDifficulty === "easy") {

        maxNumber = 10;
        maxAttempts = 5;

    } else if (selectedDifficulty === "medium") {

        maxNumber = 50;
        maxAttempts = 7;

    } else if (selectedDifficulty === "hard") {

        maxNumber = 100;
        maxAttempts = 10;

    }

    // Generate secret number

    secretNumber = Math.floor(Math.random() * maxNumber) + 1;

    // Reset game variables

    attemptsLeft = maxAttempts;
    gameOver = false;
    roundScore = 0;

    // Update screen

    attemptsDisplay.textContent = attemptsLeft;
    scoreDisplay.textContent = getTotalScore();

    message.textContent =
        `Guess a number between 1 and ${maxNumber}!`;

    guessInput.value = "";
    guessInput.min = 1;
    guessInput.max = maxNumber;

    guessInput.disabled = false;
    guessButton.disabled = false;

    restartButton.hidden = true;

    guessInput.focus();
}


// 9. CHECK GUESS

function checkGuess() {

    if (gameOver) {
        return;
    }

    const value = guessInput.value.trim();

    if (value === "") {

        message.textContent = "Please enter a number!";
        return;

    }

    const guess = Number(value);

    // Validate input

    if (
        !Number.isInteger(guess) ||
        guess < 1 ||
        guess > maxNumber
    ) {

        message.textContent =
            `Enter a whole number between 1 and ${maxNumber}!`;

        return;

    }

    // Reduce attempts

    attemptsLeft--;

    attemptsDisplay.textContent = attemptsLeft;

    // PLAYER WINS

    if (guess === secretNumber) {

        const basePoints = {
            easy: 10,
            medium: 20,
            hard: 30
        };

        roundScore =
            basePoints[difficulty.value] + (attemptsLeft * 2);

        const totalScore = getTotalScore() + roundScore;

        saveTotalScore(totalScore);

        scoreDisplay.textContent = totalScore;

        message.textContent =
            `🎉 YOU WON! 🏆 The number was ${secretNumber}. ` +
            `You earned ${roundScore} points!`;

        saveGame("won");

        endGame();

    }

    // PLAYER GUESSES TOO LOW

    else if (guess < secretNumber && attemptsLeft > 0) {

        message.textContent = "📉 Too low! Try a higher number.";

    }

    // PLAYER GUESSES TOO HIGH

    else if (guess > secretNumber && attemptsLeft > 0) {

        message.textContent = "📈 Too high! Try a lower number.";

    }

    // PLAYER LOSES

    if (guess !== secretNumber && attemptsLeft === 0) {

        roundScore = 0;

        message.textContent =
            `😢 GAME OVER! The correct number was ${secretNumber}.`;

        saveGame("lost");

        endGame();

    }

    // Prepare next guess

    if (!gameOver) {

        guessInput.value = "";
        guessInput.focus();

    }

}


// 10. END GAME

function endGame() {

    gameOver = true;

    guessInput.disabled = true;
    guessButton.disabled = true;

    restartButton.hidden = false;

}


// 11. BUTTON EVENTS

registerButton.addEventListener("click", registerPlayer);

guessButton.addEventListener("click", checkGuess);

restartButton.addEventListener("click", startGame);

difficulty.addEventListener("change", startGame);

guessInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        checkGuess();
    }

});

usernameInput.addEventListener("keydown", function(event) {

    if (event.key === "Enter") {
        registerPlayer();
    }

});


// 12. INITIALIZE GAME

checkRememberedPlayer();


// 13. PROGRESSIVE WEB APP INSTALLATION
const installButton = document.getElementById("installButton");
const installMessage = document.getElementById("installMessage");
let installPrompt = null;

const isIOS = /iphone|ipad|ipod/i.test(window.navigator.userAgent);
const isInStandaloneMode =
    window.matchMedia("(display-mode: standalone)").matches ||
    window.navigator.standalone === true;

if (isInStandaloneMode) {
    installButton.hidden = true;
} else if (isIOS) {
    installButton.hidden = false;
    installButton.addEventListener("click", () => {
        installMessage.textContent =
            "To install: tap Share in Safari, then choose 'Add to Home Screen'.";
    });
}

window.addEventListener("beforeinstallprompt", event => {
    event.preventDefault();
    installPrompt = event;
    installButton.hidden = false;
});

installButton.addEventListener("click", async () => {
    if (!installPrompt) {
        if (!isIOS) {
            installMessage.textContent =
                "To install, open your browser menu and choose 'Install app' or 'Add to Home screen'.";
        }
        return;
    }

    installPrompt.prompt();
    const choice = await installPrompt.userChoice;

    installMessage.textContent = choice.outcome === "accepted"
        ? "Installing Number Guessing Game..."
        : "Installation cancelled. You can install it later.";

    installPrompt = null;
    installButton.hidden = true;
});

window.addEventListener("appinstalled", () => {
    installButton.hidden = true;
    installMessage.textContent = "Number Guessing Game installed successfully!";
});
