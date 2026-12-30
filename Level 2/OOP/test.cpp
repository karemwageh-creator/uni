#include <bits/stdc++.h>
using namespace std;
class binary{
   private:
      int x,y;
   public:


   binary(int xx=0,int yy=0):x(xx),y(yy){}


   friend binary operator+(int x,binary y){
   binary c;
   c.x=y.x+x;c.y=y.y+x;
   return c;
}

   void dis(){
      cout<<this->x<<' '<<this->y;
   }

};

// binary operator+(int x,binary y){
//    binary c;
//    c.x=y.x+x;c.y=y.y+x;
//    return c;
// } 



int main()
{
binary l(5,4),k;

k=5+l;
 
k.dis();
}