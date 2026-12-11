#include <iostream>
#include "donor.h"
#include "request.h"
#include "database.h"
#include "validation.h"

using namespace std;

int main()
{
    Database database;
    if (!database.connectDatabase()) {
        cout << "Unable to start application!\n";
        return 1;
    }
    if (!database.createTables()) {
        cout << "Unable to create database tables!\n";
        return 1;
    }

    int choice = 0;
    do {
        cout << "\n================================\n"
             << "       BLOOD DONOR FINDER\n"
             << "================================\n"
             << "1. Add New Donor\n"
             << "2. View All Donors\n"
             << "3. Search Donors\n"
             << "4. Update Donor Details\n"
             << "5. Delete Donor\n"
             << "6. Register Blood Request\n"
             << "7. View Blood Requests\n"
             << "8. Exit\n"
             << "================================\n";

        choice = readInteger("Enter your choice (1-8): ",1,8);

        switch(choice) {
        case 1: {
            Donor donor;
            cout << "\n--- ADD NEW DONOR ---\n";
            donor.inputDonorDetails();
            database.addDonor(donor);
            break;
        }
        case 2:
            cout << "\n--- ALL REGISTERED DONORS ---\n";
            database.viewAllDonors();
            break;
        case 3:
            cout << "\n--- SEARCH DONORS ---\n";
            database.searchDonors();
            break;
        case 4:
            cout << "\n--- UPDATE DONOR DETAILS ---\n";
            database.updateDonor();
            break;
        case 5: {
            int id = readInteger("Enter Donor ID to Delete: ",1,2147483647);
            string confirm = readLine("Are you sure you want to delete this donor? (Y/N): ");
            if (confirm == "Y" || confirm == "y") database.deleteDonor(id);
            else if (confirm == "N" || confirm == "n") cout << "Deletion cancelled.\n";
            else cout << "Invalid confirmation. Deletion cancelled.\n";
            break;
        }
        case 6: {
            BloodRequest request;
            cout << "\n--- REGISTER BLOOD REQUEST ---\n";
            request.inputRequestDetails();
            database.addBloodRequest(request);
            break;
        }
        case 7:
            cout << "\n--- ALL BLOOD REQUESTS ---\n";
            database.viewAllRequests();
            break;
        case 8:
            cout << "\nThank you for using Blood Donor Finder!\nExiting application...\n";
            break;
        }
    } while (choice != 8);

    database.closeDatabase();
    return 0;
}
