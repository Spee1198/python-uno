#define DISABLE_COMPLEX_FUNCTIONS  // Only linear moves are used, which saves flash.
#include <ServoEasing.hpp>

const unsigned long BAUD_RATE = 115200;
const byte FIRST_PIN = 2;  // Pins 0 and 1 carry the USB link.
const byte LAST_DIGITAL_PIN = 13;
const byte LAST_PIN = A5;
const byte LINE_LENGTH = 40;
const unsigned long ECHO_TIMEOUT_US = 30000;
const unsigned int TRIGGER_PULSE_US = 10;
const unsigned long GLIDE_MS = 60;  // Longer than the gap between commands, so motion does not stall.
const char READY_MESSAGE[] = "ready uno-python 2";

ServoEasing servos[LAST_DIGITAL_PIN - FIRST_PIN + 1];
bool hasUsedServo = false;
char line[LINE_LENGTH];
byte lineLength = 0;
bool isLineTooLong = false;

bool isUsablePin(long pin) { return pin >= FIRST_PIN && pin <= LAST_PIN; }

void replyOk(long value) {
  Serial.print("ok ");
  Serial.println(value);
}

void replyError(const char *message) {
  Serial.print("err ");
  Serial.println(message);
}

void writePwm(long pin, long level) {
  if (!digitalPinHasPWM(pin)) return replyError("pin has no PWM, use 3, 5, 6, 9, 10 or 11");
  // The Servo library takes over the timer behind pins 9 and 10.
  if (hasUsedServo && (pin == 9 || pin == 10)) return replyError("no PWM on 9 or 10 while using a servo");
  pinMode(pin, OUTPUT);
  analogWrite(pin, level);
  replyOk(0);
}

void writeServo(long pin, long angle) {
  if (pin > LAST_DIGITAL_PIN) return replyError("servo needs a pin from 2 to 13");
  ServoEasing &servo = servos[pin - FIRST_PIN];
  if (!servo.attached()) {
    servo.attach(pin, (int)angle);
  } else {
    servo.stop();
    servo.write((int)angle);
  }
  hasUsedServo = true;
  replyOk(0);
}

void glideServo(long pin, long pulseUs) {
  if (pin > LAST_DIGITAL_PIN) return replyError("servo needs a pin from 2 to 13");
  if (pulseUs < MIN_PULSE_WIDTH || pulseUs > MAX_PULSE_WIDTH) return replyError("bad pulse width");
  ServoEasing &servo = servos[pin - FIRST_PIN];
  if (!servo.attached()) {
    servo.attach(pin, (int)pulseUs);
  } else {
    servo.startEaseToD((int)pulseUs, GLIDE_MS);
  }
  hasUsedServo = true;
  replyOk(0);
}

void readAnalog(long pin) {
  if (pin < A0) return replyError("analog needs a pin from A0 to A5");
  replyOk(analogRead(pin));
}

void readEcho(long triggerPin, long echoPin) {
  if (!isUsablePin(echoPin)) return replyError("bad echo pin");
  pinMode(triggerPin, OUTPUT);
  pinMode(echoPin, INPUT);
  digitalWrite(triggerPin, HIGH);
  delayMicroseconds(TRIGGER_PULSE_US);
  digitalWrite(triggerPin, LOW);
  replyOk(pulseIn(echoPin, HIGH, ECHO_TIMEOUT_US));
}

void releasePins() {
  for (ServoEasing &servo : servos) {
    servo.stop();
    servo.detach();
  }
  for (byte pin = FIRST_PIN; pin <= LAST_PIN; pin++) {
    noTone(pin);
    digitalWrite(pin, LOW);
    pinMode(pin, INPUT);
  }
  replyOk(0);
}

void runPinCommand(char command, long pin, long first, long second) {
  if (!isUsablePin(pin)) return replyError("bad pin");
  switch (command) {
    case 'M': pinMode(pin, first); return replyOk(0);
    case 'W': digitalWrite(pin, first); return replyOk(0);
    case 'R': return replyOk(digitalRead(pin));
    case 'P': return writePwm(pin, first);
    case 'A': return readAnalog(pin);
    case 'S': return writeServo(pin, first);
    case 'G': return glideServo(pin, first);
    case 'T': tone(pin, first, second); return replyOk(0);
    case 'U': return readEcho(pin, first);
    default: return replyError("unknown command");
  }
}

void runLine() {
  char command = 0;
  long pin = -1, first = 0, second = 0;
  sscanf(line, "%c %ld %ld %ld", &command, &pin, &first, &second);
  if (command == 'X') return releasePins();
  runPinCommand(command, pin, first, second);
}

void setup() {
  Serial.begin(BAUD_RATE);
  Serial.println();
  Serial.println(READY_MESSAGE);
}

void loop() {
  if (!Serial.available()) return;
  char received = Serial.read();
  if (received != '\n') {
    if (lineLength < LINE_LENGTH - 1) line[lineLength++] = received;
    else isLineTooLong = true;
    return;
  }
  line[lineLength] = '\0';
  if (isLineTooLong) replyError("line too long");
  else runLine();
  lineLength = 0;
  isLineTooLong = false;
}