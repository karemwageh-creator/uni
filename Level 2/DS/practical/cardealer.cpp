#include <iostream>
#include <string>
using namespace std;

class Car
{
public:
    int id;
    string year;
    string price;
    string make;
    string model;
};

class Node
{
public:
    Car carData;
    Node *next;
    Node *prev; // will be ignored when node used in stack
};

// Doubly Linked List
class CarsList
{ // will have one obj availableCars
public:
    Node *head;
    int cnt;

    CarsList()
    { // default constructor
        head = NULL;
        cnt = 0;
    }

    bool IsEmpty()
    {
        if (head == NULL)
        {
            return true;
        }
        else
        {
            return false;
        }
    }

    void insertLast(Car newCar)
    {
        Node *newNode = new Node;
        newNode->carData = newCar;

        if (IsEmpty())
        {
            head = newNode;
            newNode->prev = NULL;
            newNode->next = NULL;
        }
        else
        {
            Node *last = head;

            while (last->next != NULL)
            {
                last = last->next;
            }
            last->next = newNode;
            newNode->prev = last;
            newNode->next = NULL;
        }
        cnt++;
    }

    void deleteAll()
    {
        Node *temp = head;
        while (temp != NULL)
        {
            head = head->next;
            delete temp;
            temp = head;
        }
        cnt = 0; // reset count back to 0 since all cars were deleted
    }

    void display()
    {
        if (IsEmpty())
        {
            cout << "List is empty! \n";
        }
        else
        {
            cout << "Cars in stock: " << cnt << "\n";
            Node *current = head;
            while (current != NULL)
            {
                cout << "\n------------\n";
                cout << "Car ID: " << current->carData.id << "\n"
                                                             "Make: "
                     << current->carData.make << "\n"
                                                 "Model: "
                     << current->carData.model << "\n"
                                                  "Year: "
                     << current->carData.year << "\n"
                                                 "Price: "
                     << current->carData.price << "\n";
                cout << "------------\n";
                cout << "\n";
                current = current->next;
            }
            int choice;
            cout << "1).Delete all  2).Back to menu \n";
            cout << ">> ";
            cin >> choice;
            if (choice == 1)
            {
                deleteAll();
                cout << "Data base cleared.";
            }
        }
    }

    void deleteById(int idToDelete)
    {
        if (IsEmpty())
        {
            cout << "List is empty! \n";
            return;
        }
        Node *current = head;

        // end loop if_> reached the end of list without finding id or found car with id to delete
        while (current != NULL && current->carData.id != idToDelete)
        { // traverse and only end when you find node with the id we want to delete (find node with the id i want to delete and put it in current)
            current = current->next;
        }
        // if the loop ended bcoz it couldnt find the id
        if (current == NULL)
        { // reached the end of list without finding id
            cout << "ID not found. \n";
            return;
        }

        // if otherwise then it found the id and will delete it
        if (current == head)
        { // if the node to delete is the first node (head)
            head = current->next;
            if (head != NULL)
            {
                head->prev = NULL;
            }
        }
        else
        {
            current->prev->next = current->next;
            if (current->next != NULL)
            { // if the node deleted is the last node avoid this step (to prevent crash) (safety)
                current->next->prev = current->prev;
            }
        }

        delete current;
        cnt--;
    }

    void searchByMake(string make)
    {
        int cnt = 0; // count of cars with the make im searching for
        Node *current = head;
        cout << "Search result for '" << make << "'...\n";

        while (current != NULL)
        {
            // end loop if you dont find any cars with the make your looking for or when you find cars
            if (current->carData.make == make)
            { // if the car has the make im searching for
                cnt++;
                cout << "\n------------\n";
                cout << "Car ID: " << current->carData.id << "\n"
                                                             "Make: "
                     << current->carData.make << "\n"
                                                 "Model: "
                     << current->carData.model << "\n"
                                                  "Year: "
                     << current->carData.year << "\n"
                                                 "Price: "
                     << current->carData.price << "\n";
                cout << "------------\n";
                cout << "\n";
            }
            current = current->next;
        }
        if (cnt == 0)
        { // no cars were found since cnt wasnt incremented
            cout << "No cars found..\n";
        }

        cout << "Cars Found: " << cnt << "\n";
    }
};

// DO NOT STUDY this this is extra!!!!!!
// void seedCars(CarsList& list, int& autonum) {
//   Car sampleCars[] = {
//     {++autonum, "2020", "18,500$", "Toyota", "Corolla"},
//     {++autonum, "2009", "42,000$", "Toyota", "Land Cruiser"},
//     {++autonum, "2016", "14,200$", "Hyundai", "Elantra"},
//     {++autonum, "2021", "23,800$", "Kia", "Sportage"},
//     {++autonum, "2023", "31,500$", "Mazda", "CX-5"}
//   };

//   for (Car& c : sampleCars) {
//     list.insertLast(c);
//   }
// }

int main()
{

    // seedCars(availableCars, autonum); //DO NOT STUDY

    int autonum = 0;
    CarsList availableCars;

    cout << "Welcome to Al-Moasassa Dealership! \n";
    cout << "\n";

    int infiniteLoopPrevention = 0;
    while (true)
    {
        // avoid infinite loops (safety) will put in func later
        infiniteLoopPrevention++;
        if (infiniteLoopPrevention > 50)
        {
            cout << "\n---Infinite Loop Prevented--- ";
            break;
        }

        // main menu
        cout << "\n1).Add car\n"
                "2).Browse Available\n"
                "3).Delete By ID\n"
                "4).Search By Make\n"
                "\n"
                "Press any key to exit program..\n";

        int choice;
        cout << "Choose service: ";
        cin >> choice;
        cout << "\n";

        if (choice == 1)
        { // Add Car
            Car newCar;
            autonum++; // generate car id
            newCar.id = autonum;

            cout << "Enter Car Info:- \n";

            cin.ignore();
            cout << "Make: ";
            getline(cin, newCar.make);

            cout << "Model: ";
            getline(cin, newCar.model);

            cout << "Year: ";
            cin >> newCar.year;

            cout << "Price: ";
            cin >> newCar.price;

            availableCars.insertLast(newCar);
            cout << "Car Added! \n";
        }
        else if (choice == 2)
        {
            availableCars.display();
        }
        else if (choice == 3)
        {
            int idToDelete;
            cout << "Enter ID of the car: ";
            cin >> idToDelete;
            availableCars.deleteById(idToDelete);
            cout << "Car deleted.\n";
        }
        else if (choice == 4)
        { // search by make
            string make;
            cout << "Enter Make: ";
            cin.ignore();       //---------------------->delete if words come out missing the first letter
            getline(cin, make); //----------------------> and switch with normal cin>> make;
            availableCars.searchByMake(make);
        }
        else
        {
            break;
        }
    }

    return 0;
}