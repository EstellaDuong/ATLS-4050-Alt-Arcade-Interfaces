#define TRIG_PIN 9 //purple
#define ECHO_PIN 10 //gray
#define HOLD_PIN A0 

long duration;
float distance;

int HOLD_THRESHOLD = 200; // Threshold for deciding if the handle is being held

void setup() {
  Serial.begin(9600);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
}

void loop() {
  digitalWrite(TRIG_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(TRIG_PIN, HIGH);
  delayMicroseconds(10);
  digitalWrite(TRIG_PIN, LOW);

  duration = pulseIn(ECHO_PIN, HIGH);
  distance = duration * 0.034 / 2.0;

  int holdValue = analogRead(HOLD_PIN);
  bool holding = holdValue > HOLD_THRESHOLD;

  Serial.print(distance);
  Serial.print(",");
  Serial.println(holding ? 1 : 0);

  delay(20); 
}
