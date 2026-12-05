#include <iostream>
#include <string>
using namespace std;

int main() {
    int L;
    int N;
    int Total;

    cout << "Ingresa el primer valor total";
    cin >> L;
    cout << "Ingresa el segundo valor total";
    cin >> N;
    if (Total == 10) goto salto1;
    cout << "Tu numero no es 10";
    goto salto2;
  salto1:
    cout << "El resultado es menor a 10";
  salto2:
    ;
    return 0;
}