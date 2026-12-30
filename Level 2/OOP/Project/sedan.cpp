#include "sedan.h"
using namespace std;
void sedan::set_sp() {
  cout << "What is the trunk size : \n";
  float ts;
  cin >> ts;
  sedan::trunk_size = ts;
}
int sedan::count = 0;
