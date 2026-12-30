#include "sport.h"
sport::sport() { count++; }
engine sport::setEngine() {

  engine x = vehicle::setEngine();
  cout << "Enter how many turbos are there : ";
  int q;
  cin >> q;

  turbo_count = q;
  return x;
};
int sport::count = 0;
