#include <iostream>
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
    hold,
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

public:
    vehicle()
    {
        rec=setRecord();
        totalCount++;
        availableCount++;
        av = status(2);
    }
    int sell()
    {
        availableCount--;
        av = status(0);
        return price;
    }
    void hold()
    {
        av = status(1);
        availableCount--;
    }
    void hold_re()
    {
        av = status(2);
        availableCount++;
    }

    virtual void set_sp(void) = 0;
    virtual void get(void) = 0;
    virtual string is_nat(void) = 0;
    virtual ~vehicle() = default;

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
        cin >> l.sta;

        return l;
    }

    engine setEngine(){
        engine x;
        cout<<"Enter engine horse power : ";cin>>x.hp;
        cout<<"\nEnter engine cc : ";cin>>x.cc;
        cout<<"\n";
        void set_fuel(engine& x);{
            cout << "Choose fuel (0: Gas, 1: Diesel, 2: Electric, 3: Hybrid): ";int choice;cin>>choice;
            if(choice>=0 && choice <3){
                x.type=fuel(choice);
                cout<<"\nYou selected -> "<<fuel(choice)<<" as a fuel type for this car\n";
            }else {
                cout<<"\nInvalid choice.";
                set_fuel(x);
            }
            
        }
        set_fuel(x);
    }
};

class sedan : public vehicle
{

private:
    float trunk_size;

public:
    void set_sp(float ts)
    {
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

public:
    void set_sp()
    {
    }
};

class truck : public vehicle
{
private:
    float trunk_size;
    int doors;
    
};

int vehicle::totalCount = 0;







int main()
{


}