#include <Arduino.h>

const int RED_PIN = 7;
const int GREEN_PIN = 2;
const int BLUE_PIN = 4;
const int SENSOR_PIN = 12;
bool prev = false;

void ledoff();

int blinkPin = -1;              // 깜빡일 핀 (-1이면 깜빡임 없음)
unsigned long blinkInterval = 0;
unsigned long lastToggle = 0;
bool blinkState = false;
bool blinkAll = false;

void setup() {
  Serial.begin(9600);
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
  pinMode(SENSOR_PIN, INPUT_PULLUP);
}

void loop() {
  bool now = (digitalRead(SENSOR_PIN) == LOW);   // 감지되면 LOW

  if (now && !prev)  Serial.println("DETECT");    // 막 감지된 순간 한 번
  if (!now && prev)  
  {
    Serial.println("CLEAR");
    ledoff();
  }     // 물체가 빠진 순간
  prev = now;
  delay(5);
  if(Serial.available() > 0)
  {
    String msg = Serial.readStringUntil('\n');
    msg.trim();

    if(prev && msg == "X")
    {
      blinkAll = true;
      blinkInterval = 100;
    }
    else if (prev && msg.length() == 1 && msg[0] >= '0' && msg[0] <= '5')
    {
      switch (msg.toInt())
      {
      case 0:                       // A_ok: 노랑(빨강) 켜짐
        digitalWrite(RED_PIN, HIGH);
        break;
      case 1:                       // A_ng: 노랑(빨강) 깜빡임
        blinkPin = RED_PIN;
        blinkInterval = 300;
        break;
      case 2:                       // B_ok: 초록 켜짐
        digitalWrite(GREEN_PIN, HIGH);
        break;
      case 3:                       // B_ng: 초록 깜빡임
        blinkPin = GREEN_PIN;
        blinkInterval = 300;
        break;
      case 4:                       // C_ok: 파랑 켜짐
        digitalWrite(BLUE_PIN, HIGH);
        break;
      case 5:                       // C_ng: 파랑 깜빡임
        blinkPin = BLUE_PIN;
        blinkInterval = 300;
        break;
      default:
        break;
      }
    }
  }
  if (blinkPin >= 0 && millis() - lastToggle >= blinkInterval)
  {
    lastToggle = millis();
    blinkState = !blinkState;
    digitalWrite(blinkPin, blinkState);
  }
  if ((blinkAll || blinkPin >= 0) && millis() - lastToggle >= blinkInterval)
  {
    lastToggle = millis();
    blinkState = !blinkState;

    if (blinkAll)
    {
      digitalWrite(RED_PIN, blinkState);
      digitalWrite(GREEN_PIN, blinkState);
      digitalWrite(BLUE_PIN, blinkState);
    }
    else
    {
      digitalWrite(blinkPin, blinkState);
    }
  }
}

void ledoff()
{
  digitalWrite(RED_PIN, LOW);
  digitalWrite(GREEN_PIN, LOW);
  digitalWrite(BLUE_PIN, LOW);
  blinkPin = -1;
  blinkState = false;
  blinkAll = false;
  blinkState = false;
}