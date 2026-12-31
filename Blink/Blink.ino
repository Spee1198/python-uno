const unsigned long BAUD_RATE = 9600;
const unsigned long BLINK_INTERVAL_MS = 1000;

void setLight(bool isOn) {
  digitalWrite(LED_BUILTIN, isOn ? HIGH : LOW);
  Serial.println(isOn ? "LED on" : "LED off");
  delay(BLINK_INTERVAL_MS);
}

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(BAUD_RATE);
  Serial.println("Uno ready");
}

void loop() {
  setLight(true);
  setLight(false);
}