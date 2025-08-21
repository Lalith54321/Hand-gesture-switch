int pin1 = 2;  // LED/relay for Gesture 1
int pin2 = 3;  // LED/relay for Gesture 2
int pin3 = 4;  // LED/relay for Gesture 3
int pin5 = 5;  // LED/relay for Gesture 5

// State variables to store ON/OFF status
bool state1 = false;
bool state2 = false;
bool state3 = false;
bool state5 = false;

void setup() {
  Serial.begin(9600);
  pinMode(pin1, OUTPUT);
  pinMode(pin2, OUTPUT);
  pinMode(pin3, OUTPUT);
  pinMode(pin5, OUTPUT);

  // Start all lights OFF
  digitalWrite(pin1, LOW);
  digitalWrite(pin2, LOW);
  digitalWrite(pin3, LOW);
  digitalWrite(pin5, LOW);
}

void loop() {
  if (Serial.available() > 0) {
    int gesture = Serial.read();  // Read gesture from Python

    if (gesture == 1) {
      state1 = !state1;  // Toggle
      digitalWrite(pin1, state1 ? HIGH : LOW);
    }
    else if (gesture == 2) {
      state2 = !state2;
      digitalWrite(pin2, state2 ? HIGH : LOW);
    }
    else if (gesture == 3) {
      state3 = !state3;
      digitalWrite(pin3, state3 ? HIGH : LOW);
    }
    else if (gesture == 5) {
      state5 = !state5;
      digitalWrite(pin5, state5 ? HIGH : LOW);
    }
  }
}
