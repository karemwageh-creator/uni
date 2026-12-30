#pragma once
#include "vehicle.h"
class sedan : public vehicle {
private:
  float trunk_size;
  static int count;

public:
  void set_sp();
};
