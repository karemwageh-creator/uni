#include <iostream>
#include<unordered_map>
using namespace std;
enum fuel
{
    gas,
    disel,
    electerc,
    hyperd
};
enum transmission
{
    automatic,
    manual,
    cvt
};
enum status
{
    sold,
    available
};
enum color
{
    black,
    white,
    red,
    gray,
    blue
};

struct date
{
    int day;
    int month;
    int year;
};

struct dimeisions
{

    int width;
    int hight;
    int length;
    int weight;
};

struct engine
{
    int hp;
    int cc;

    fuel type;
};

struct record
{
    date arr;
    string sta;
};

// record setRecord(){
//     cout<<"What is the record of this car\n";
// }
unordered_map<char,int> money;

int m(string x){

    money['k']=1000;
    money['K']=1000;
    money['m']=1000000;
    money['M']=1000000;
    int p=0,mul=1;

    for(int i=0;i<x.length();i++){
        if(x[i]<'A'){
            p+=10*i +(x[i]-'0');
        }else mul=money[x[i]];
    }
    return p;
}
class vehicle
{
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
        
        void set_fuel(engine &x)
        {
            cout << "Choose fuel (0: Gas, 1: Diesel, 2: Electric, 3: Hybrid): ";
            int choice;
            cin >> choice;
            if (choice >= 0 && choice <= 3)
            {
                x.type = fuel(choice);
                cout << "\nYou selected -> " << fuel(choice) << " as a fuel type for this car\n";
            }
            else
            {
                cout << "\nInvalid choice.";
                set_fuel(x);
            }
        }
        record setRecord()
        {
            record l;
        
            cout << "Enter the date of the production of this car :\nYear : ";
            cin >> l.arr.year;
            cout << "\nMonth : ";
            cin >> l.arr.month;
            cout << "\nDay : ";
            cin >> l.arr.day;
            cout << "\nEnter the description of the status of the car : ";
            getline(cin , l.sta);
            cout<<"\n";
            return l;
        }
        
        virtual engine setEngine()
        {
            engine x;
            cout << "Enter engine horse power : ";
            cin >> x.hp;
            cout << "\nEnter engine cc : ";
            cin >> x.cc;
            cout << "\n";
        
            set_fuel(x);
        
            return x;
        }
        void setColor(){
            int x;
            cout<<"choose the color -> 0 for black,1 for white,2 for red,3 for gray and 4 for blue : ";
            cin >> x;
            c=color(x);
        }





    public:
        vehicle()
        {
            
            totalCount++;
            availableCount++;
            av = status(1);

        }
        virtual int sell()
        {
            if(av==status::available){

                availableCount--;
                av = status(0);
                return price;
            }else return 0;
        }



    virtual void set(){
        cout<<"Enter the name of the car : ";string x;getline(cin,x);

        cout<<"Enter the price of the car : ";string q;cin>>q;
        price=m(q);


    }
    virtual void get(void) = 0;
    // virtual string is_nat(void) = 0;
    virtual ~vehicle() = default;



};

class sedan : public vehicle
{

private:
    float trunk_size;
    static int count;

public:
    void set_sp()
    {
        cout<<"what is the trunk size : \n";float ts;cin>>ts;
        trunk_size = ts;
    }
};

class sport : public vehicle
{
private:
    float oToH;
    float top_speed;
    int turbo_count;
    bool natural;
    static int count;
    

public:
    
    sport(){
        count++;
        
    }
    engine setEngine() override
    {

        engine x = vehicle::setEngine();
        cout << "Enter how many turbos are there : ";
        int q;
        cin >> q;

        turbo_count = q;
        return x;
    }
};

class truck : public vehicle
{
    private:
        float trunk_size;
        int doors;
        static int count;

    


};





int vehicle::availableCount=0;
int vehicle::totalCount = 0;
int sport::count = 0;
int sedan::count= 0;
int truck::count= 0;

int main()
{
}