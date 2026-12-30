#pragma once
#include "vehicle.h"
class truck : public vehicle {
private:
  float trunk_size;
  int doors;
  static int count;
};
