#include <iostream>
#include <string>
using namespace std;

int main() {
    int total;
    int contador;
    string msg;
    int i;
    int T1;
    int T2;
    int T3;
    int T4;

    total = 0;
    contador = 3;
    i = 1;
  salto1:
    if (i <= 5) goto salto2;
    goto salto3;
  salto2:
    T1 = total + i;
    total = T1;
    T2 = i + 1;
    i = T2;
    goto salto1;
  salto3:
    ;
  salto4:
    if (contador > 0) goto salto5;
    goto salto6;
  salto5:
    T3 = total + contador;
    total = T3;
    T4 = contador - 1;
    contador = T4;
    goto salto4;
  salto6:
    ;
    if (total > 15) goto salto7;
    cout << "Sigue intentando: ";
    goto salto8;
  salto7:
    cout << "Puntaje alto: ";
  salto8:
    ;
    msg = to_string(total);
    cout << msg;
    cout << " puntos";
    return 0;
}