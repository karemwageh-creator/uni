#pragma once
#include "vehicle.h"
#include <iostream>
#include <unordered_map>
using namespace std;
// record setRecord(){
//     cout<<"What is the record of this car\n";
unordered_map<char, int> money;

int m(string x) {

  money['k'] = 1000;
  money['K'] = 1000;
  money['m'] = 1000000;
  money['M'] = 1000000;
  int p = 0, mul = 1;

  for (int i = 0; i < x.length(); i++) {
    if (x[i] < 'A') {
      p += 10 * i + (x[i] - '0');
    } else
      mul = money[x[i]];
  }
  return p;
}
void vehicle::set_fuel(engine &x) {
  cout << "Choose fuel (0: Gas, 1: Diesel, 2: Electric, 3: Hybrid): ";
  int choice;
  cin >> choice;
  if (choice >= 0 && choice <= 3) {
    x.type = fuel(choice);
    cout << "\nYou selected -> " << fuel(choice)
         << " as a fuel type for this car\n";
  } else {
    cout << "\nInvalid choice.";
    set_fuel(x);
  }
}
record vehicle::setRecord() {
  record l;

  cout << "Enter the date of the production of this car :\nYear : ";
  cin >> l.arr.year;
  cout << "\nMonth : ";
  cin >> l.arr.month;
  cout << "\nDay : ";
  cin >> l.arr.day;
  cout << "\nEnter the description of the status of the car : ";
  getline(cin, l.sta);
  cout << "\n";
  return l;
}

engine vehicle::setEngine() {
  engine x;
  cout << "Enter engine horse power : ";
  cin >> x.hp;
  cout << "\nEnter engine cc : ";
  cin >> x.cc;
  cout << "\n";

  set_fuel(x);

  return x;
}
void vehicle::setColor() {
  int x;
  cout << "choose the color -> 0 for black,1 for white,2 for red,3 for gray "
          "and 4 for blue : ";
  cin >> x;
  c = color(x);
}

vehicle::vehicle() {

  totalCount++;
  availableCount++;
  av = status(1);
}
int vehicle::sell() {
  if (av == status::available) {

    availableCount--;
    av = status(0);
    return price;
  } else
    return 0;
}

void vehicle::set() {
  cout << "Enter the name of the car : ";
  string x;
  getline(cin, x);

  cout << "Enter the price of the car : ";
  string q;
  cin >> q;
  price = m(q);
}
//  string vehicle::is_nat(void) = 0;
vehicle::~vehicle() = default;

int vehicle::availableCount = 0;
int vehicle::totalCount = 0;
