#include "database.h"
#include "validation.h"
#include <iostream>

using namespace std;

static string columnText(sqlite3_stmt* stmt, int col)
{
    const unsigned char* value = sqlite3_column_text(stmt, col);
    return value ? reinterpret_cast<const char*>(value) : "";
}

Database::Database() : db(nullptr) {}
Database::~Database() { closeDatabase(); }

bool Database::connectDatabase()
{
    if (sqlite3_open("blooddonor.db", &db) != SQLITE_OK) {
        cerr << "Database connection failed: " << sqlite3_errmsg(db) << '\n';
        closeDatabase();
        return false;
    }
    cout << "Database connected successfully!\n";
    return true;
}

void Database::closeDatabase()
{
    if (db) {
        sqlite3_close(db);
        db = nullptr;
    }
}

bool Database::createTables()
{
    const char* sql =
        "CREATE TABLE IF NOT EXISTS Donors("
        "donor_id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "name TEXT NOT NULL, age INTEGER, gender TEXT, blood_group TEXT NOT NULL,"
        "phone TEXT, city TEXT, last_donation_date TEXT, status TEXT DEFAULT 'ACTIVE');"
        "CREATE TABLE IF NOT EXISTS BloodRequests("
        "request_id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "patient_name TEXT NOT NULL, blood_group TEXT NOT NULL, units_required INTEGER,"
        "hospital_name TEXT, city TEXT, contact TEXT, request_date TEXT,"
        "status TEXT DEFAULT 'PENDING');";
    char* error = nullptr;
    if (sqlite3_exec(db, sql, nullptr, nullptr, &error) != SQLITE_OK) {
        cerr << "Table creation error: " << (error ? error : "unknown") << '\n';
        sqlite3_free(error);
        return false;
    }
    return true;
}

bool Database::addDonor(Donor& d)
{
    const char* sql = "INSERT INTO Donors(name,age,gender,blood_group,phone,city,last_donation_date,status) VALUES(?,?,?,?,?,?,?,?);";
    sqlite3_stmt* st = nullptr;
    if (sqlite3_prepare_v2(db, sql, -1, &st, nullptr) != SQLITE_OK) return false;
    sqlite3_bind_text(st,1,d.name.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_int(st,2,d.age);
    sqlite3_bind_text(st,3,d.gender.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,4,d.bloodGroup.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,5,d.phone.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,6,d.city.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,7,d.lastDonationDate.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,8,d.status.c_str(),-1,SQLITE_TRANSIENT);
    bool ok = sqlite3_step(st) == SQLITE_DONE;
    if (ok) cout << "Donor added successfully! Donor ID: " << sqlite3_last_insert_rowid(db) << '\n';
    else cerr << "Could not add donor: " << sqlite3_errmsg(db) << '\n';
    sqlite3_finalize(st);
    return ok;
}

void Database::viewAllDonors()
{
    const char* sql = "SELECT donor_id,name,age,gender,blood_group,phone,city,last_donation_date,status FROM Donors ORDER BY donor_id;";
    sqlite3_stmt* st = nullptr;
    if (sqlite3_prepare_v2(db,sql,-1,&st,nullptr) != SQLITE_OK) { cout << "Could not read donors.\n"; return; }
    bool found = false;
    while (sqlite3_step(st) == SQLITE_ROW) {
        found = true; Donor d;
        d.id=sqlite3_column_int(st,0); d.name=columnText(st,1); d.age=sqlite3_column_int(st,2);
        d.gender=columnText(st,3); d.bloodGroup=columnText(st,4); d.phone=columnText(st,5);
        d.city=columnText(st,6); d.lastDonationDate=columnText(st,7); d.status=columnText(st,8);
        d.displayDonorDetails();
    }
    if (!found) cout << "No donors registered yet.\n";
    sqlite3_finalize(st);
}

void Database::searchDonors()
{
    string group = readBloodGroup("Enter Blood Group to Search: ");
    string city = readCity("Enter City to Search: ");
    const char* sql = "SELECT donor_id,name,age,gender,blood_group,phone,city,last_donation_date,status FROM Donors WHERE blood_group=? COLLATE NOCASE AND city=? COLLATE NOCASE AND status='ACTIVE';";
    sqlite3_stmt* st = nullptr;
    if (sqlite3_prepare_v2(db,sql,-1,&st,nullptr) != SQLITE_OK) { cout << "Search failed.\n"; return; }
    sqlite3_bind_text(st,1,group.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,2,city.c_str(),-1,SQLITE_TRANSIENT);
    bool found=false;
    while (sqlite3_step(st)==SQLITE_ROW) {
        found=true; Donor d;
        d.id=sqlite3_column_int(st,0); d.name=columnText(st,1); d.age=sqlite3_column_int(st,2);
        d.gender=columnText(st,3); d.bloodGroup=columnText(st,4); d.phone=columnText(st,5);
        d.city=columnText(st,6); d.lastDonationDate=columnText(st,7); d.status=columnText(st,8);
        d.displayDonorDetails();
    }
    if (!found) cout << "No matching active donors found.\n";
    sqlite3_finalize(st);
}

void Database::updateDonor()
{
    int id = readInteger("Enter Donor ID to Update: ",1,2147483647);
    Donor d;
    cout << "\nEnter the donor's updated details:\n";
    d.inputDonorDetails();
    const char* sql = "UPDATE Donors SET name=?,age=?,gender=?,blood_group=?,phone=?,city=?,last_donation_date=?,status=? WHERE donor_id=?;";
    sqlite3_stmt* st=nullptr;
    if (sqlite3_prepare_v2(db,sql,-1,&st,nullptr)!=SQLITE_OK) { cout << "Update failed.\n"; return; }
    sqlite3_bind_text(st,1,d.name.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_int(st,2,d.age);
    sqlite3_bind_text(st,3,d.gender.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,4,d.bloodGroup.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,5,d.phone.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,6,d.city.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,7,d.lastDonationDate.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,8,d.status.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_int(st,9,id);
    if (sqlite3_step(st)==SQLITE_DONE) {
        if (sqlite3_changes(db)>0) cout << "Donor updated successfully!\n";
        else cout << "No donor found with that ID.\n";
    } else cout << "Update failed: " << sqlite3_errmsg(db) << '\n';
    sqlite3_finalize(st);
}

void Database::deleteDonor(int id)
{
    sqlite3_stmt* st=nullptr;
    if (sqlite3_prepare_v2(db,"DELETE FROM Donors WHERE donor_id=?;",-1,&st,nullptr)!=SQLITE_OK) { cout << "Delete failed.\n"; return; }
    sqlite3_bind_int(st,1,id);
    if (sqlite3_step(st)==SQLITE_DONE) {
        if (sqlite3_changes(db)>0) cout << "Donor deleted successfully!\n";
        else cout << "No donor found with that ID.\n";
    } else cout << "Delete failed: " << sqlite3_errmsg(db) << '\n';
    sqlite3_finalize(st);
}

bool Database::addBloodRequest(BloodRequest& r)
{
    const char* sql="INSERT INTO BloodRequests(patient_name,blood_group,units_required,hospital_name,city,contact,request_date,status) VALUES(?,?,?,?,?,?,?,?);";
    sqlite3_stmt* st=nullptr;
    if (sqlite3_prepare_v2(db,sql,-1,&st,nullptr)!=SQLITE_OK) return false;
    sqlite3_bind_text(st,1,r.patientName.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,2,r.bloodGroup.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_int(st,3,r.unitsRequired);
    sqlite3_bind_text(st,4,r.hospitalName.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,5,r.city.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,6,r.contact.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,7,r.requestDate.c_str(),-1,SQLITE_TRANSIENT);
    sqlite3_bind_text(st,8,r.status.c_str(),-1,SQLITE_TRANSIENT);
    bool ok=sqlite3_step(st)==SQLITE_DONE;
    if(ok) cout << "Blood request registered successfully! Request ID: " << sqlite3_last_insert_rowid(db) << '\n';
    else cerr << "Could not register request: " << sqlite3_errmsg(db) << '\n';
    sqlite3_finalize(st);
    return ok;
}

void Database::viewAllRequests()
{
    const char* sql="SELECT request_id,patient_name,blood_group,units_required,hospital_name,city,contact,request_date,status FROM BloodRequests ORDER BY request_id;";
    sqlite3_stmt* st=nullptr;
    if(sqlite3_prepare_v2(db,sql,-1,&st,nullptr)!=SQLITE_OK) { cout << "Could not read requests.\n"; return; }
    bool found=false;
    while(sqlite3_step(st)==SQLITE_ROW) {
        found=true; BloodRequest r;
        r.requestId=sqlite3_column_int(st,0); r.patientName=columnText(st,1);
        r.bloodGroup=columnText(st,2); r.unitsRequired=sqlite3_column_int(st,3);
        r.hospitalName=columnText(st,4); r.city=columnText(st,5);
        r.contact=columnText(st,6); r.requestDate=columnText(st,7); r.status=columnText(st,8);
        r.displayRequestDetails();
    }
    if(!found) cout << "No blood requests registered yet.\n";
    sqlite3_finalize(st);
}
