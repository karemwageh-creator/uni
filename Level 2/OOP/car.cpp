#include<iostream>
using namespace std;
enum fuel {gas,disel,electerc,hyperd};
enum transmission {automatic,manual,cvt};
enum status {sold,hold,available};
enum color {black,white,red,gray,blue};

struct date
{
    int day;
    int month;
    int year;
};

struct dimeisions{

    int width;
    int hight;
    int length;
    int weight;
};

struct engine{
    int hp;
    int cc;
    dimeisions ds;
    fuel type;
};

struct record
{
    date arr;
    string sta;

};



class vehicle{
    private:
        static int totalCount;
        static int availableCount;

    protected:
        color c;
        int price;
        string name;
        date produced;
    
        engine e;
        record rec;
        status av;
    public:
        vehicle(int p,string n, date da,int co,engine en,record r){
            price=p;name=n;produced=da;c=color(co);e=en;rec=r;
            totalCount++;
            availableCount++;
            av=status(2);
        }
        int sell(){
            availableCount--;
            av=status(0);
            return price;
        }
        void hold(){
            av=status (1);
            availableCount--;
        }
        void hold_re(){
            av=status(2);
            availableCount++;
        }
        
        virtual void set_sp(void)=0;
        virtual void get(void)=0;
        virtual string is_nat(void)=0;
        virtual ~vehicle()=default;

        

};

class sedan:public vehicle{

    private:
        float trunk_size;
    public:
        void set_sp(float ts ){
            trunk_size=ts;
        }

};

class sport:public vehicle{
    private:
        float oToH;
        float top_speed;
        int turbo_count;
        bool natural;
    
    public:
        void set_sp(){

        }


};








int vehicle::totalCount=0;

int main(){


    
}