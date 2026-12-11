#ifndef DATABASE_H
#define DATABASE_H
#include "sqlite3.h"
#include "donor.h"
#include "request.h"

class Database {
private:
    sqlite3* db;
public:
    Database();
    ~Database();
    bool connectDatabase();
    void closeDatabase();
    bool createTables();
    bool addDonor(Donor& donor);
    void viewAllDonors();
    void searchDonors();
    void updateDonor();
    void deleteDonor(int id);
    bool addBloodRequest(BloodRequest& request);
    void viewAllRequests();
};
#endif
