#include <bits/stdc++.h>
using namespace std;

template <class t, class r>

class sum
{
public:
   sum(t x, r f)
   {

      cout << x + f;
   }
};

template <>

class sum<char, string>
{

public:
   sum(char x, string y)
   {
      cout << "those are not numbers\n";
      cout << x << y << "\n";
   }
};

int main()
{

   sum <char,string> ob('f',"karem");
}