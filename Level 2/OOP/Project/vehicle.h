#pragma once
#include "unordered_map"
#include <iostream>
#include <string>
using namespace std;
enum fuel { gas, disel, electric, hyperd };
enum transmission { automatic, manual, cvt };
enum status { sold, available };
enum color { black, white, red, gray, blue };
struct date {
  int day, month, year;
};
struct dimensions {
  int width, height, length, weight;
};
struct engine {
  int hp, cc;
  fuel type;
};
struct record {
  date arr;
  string sta;
};
int m(string x);
// record setRecord();
class vehicle {
private:
  static int totalCount;
  static int availableCount;

protected:
  color c;
  int price;
  string name;
  // date produced;
  engine e;
  record rec;
  status av;
  void set_fuel(engine &x);
  record setRecord();
  virtual engine setEngine();
  void setColor();

public:
  vehicle();
  virtual int sell();
  virtual void set();
  virtual void get() = 0;
  //  virtual void is_nat() = 0;
  virtual ~vehicle();
};
