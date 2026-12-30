#pragma once
#include "vehicle.h"
class sport : public vehicle {
private:
  float oToH;
  float top_speed;
  int turbo_count;
  bool natural;
  static int count;

public:
  sport();
  engine setEngine() override;
};
