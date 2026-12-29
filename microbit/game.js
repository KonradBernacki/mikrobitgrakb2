radio.setGroup(67)

let playerId = "001"
let paddleX = 2
let ballX = 2
let ballY = 0
let dx = 1
let dy = 1
let score = 0
let gameOver = false
let sent = false

input.onButtonPressed(Button.A, function () {
    paddleX = Math.max(0, paddleX - 1)
})

input.onButtonPressed(Button.B, function () {
    paddleX = Math.min(3, paddleX + 1)
})

function sendResultOnce() {
    if (sent) {
        return
    }
    let cleanId = playerId.replace("|", "").replace("\n", "").replace("\r", "").trim()
    if (cleanId.length == 0) {
        cleanId = "001"
    }
    let scoreText = score.toString()
    let msg = cleanId + "|" + scoreText
    if (msg.length > 19) {
        let maxIdLen = Math.max(1, 19 - (scoreText.length + 1))
        msg = cleanId.substr(0, maxIdLen) + "|" + scoreText
    }
    radio.sendString(msg)
    serial.writeLine(msg)
    sent = true
}

basic.forever(function () {
    if (gameOver) {
        return
    }

    basic.clearScreen()

    // Platforma (2 piksele na dole)
    led.plot(paddleX, 4)
    led.plot(paddleX + 1, 4)

    // Piłka
    led.plot(ballX, ballY)

    ballX += dx
    ballY += dy

    if (ballX <= 0 || ballX >= 4) {
        dx = -dx
    }
    if (ballY <= 0) {
        dy = -dy
    }

    // Odbicie od platformy
    if (ballY == 3 && (ballX == paddleX || ballX == paddleX + 1)) {
        dy = -dy
        score += 1
    }

    // Przegrana
    if (ballY >= 4) {
        gameOver = true
        sendResultOnce()
        basic.showNumber(score)
    }

    basic.pause(350)
})