#include <Arduino.h>

float aci1 = 90.0;
float aci2 = 0.0;
float hedef1 = 120.0;
float hedef2 = 45.0;

void setup() {
  Serial.begin(115200);
}

void loop() {
  aci1 += (hedef1 - aci1) * 0.08;
  aci2 += (hedef2 - aci2) * 0.08;

  if (hedef1 - aci1 > -2.0 && hedef1 - aci1 < 2.0) {
    hedef1 = random(20, 161);
  }
  if (hedef2 - aci2 > -2.0 && hedef2 - aci2 < 2.0) {
    hedef2 = random(-90, 91);
  }

  Serial.print((int)aci1);
  Serial.print(",");
  Serial.println((int)aci2);

  delay(30);
}