int altura = 150;
int pulso_cardiaco = 70;
int temperatura_corporal = 37;

void setup() {
  Serial.begin(9600);
}

void loop() {
  //altura = random(60, 190);
  //temperatura_corporal = random(34, 41);
  //pulso_cardiaco = random(60, 100);

  
    // Formatear los datos en una cadena: <val1,val2,val3>
  Serial.print("<");
  Serial.print(altura);
  Serial.print(",");
  Serial.print(pulso_cardiaco);
  Serial.print(",");
  Serial.print(temperatura_corporal);
  Serial.println(">"); // println añade un salto de línea al final

  delay(250); // Pequeña pausa para evitar saturar el puerto serial
}