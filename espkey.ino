const uint8_t PINS[6] = {5, 4, 14, 12, 13, 0};
const char* CMDS[6] = {"VOL_UP", "VOL_DOWN", "MUTE", "NEXT", "PLAY_PAUSE", "PREV"};
const unsigned long DEBOUNCE_MS = 30;
const unsigned long REPEAT_MS = 120;

bool lastState[6];
unsigned long lastChange[6];
unsigned long lastRepeat[6];

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 6; i++) {
    pinMode(PINS[i], INPUT_PULLUP);
    lastState[i] = HIGH;
  }
}

void loop() {
  unsigned long now = millis();
  for (int i = 0; i < 6; i++) {
    bool state = digitalRead(PINS[i]);
    if (state != lastState[i] && now - lastChange[i] > DEBOUNCE_MS) {
      lastChange[i] = now;
      lastState[i] = state;
      if (state == LOW) {
        Serial.println(CMDS[i]);
        lastRepeat[i] = now;
      }
    }
    // auto-repeat for volume buttons only
    if (i < 2 && state == LOW && now - lastRepeat[i] > REPEAT_MS + 300) {
      Serial.println(CMDS[i]);
      lastRepeat[i] = now - 300;
    }
  }
}
