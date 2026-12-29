radio.setGroup(67)

radio.onReceivedString(function (receivedString) {
    serial.writeLine(receivedString)
})