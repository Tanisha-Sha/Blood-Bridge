#include "donor.h"
#include "validation.h"
#include <iostream>

Donor::Donor() : id(0), age(0), status("ACTIVE") {}

void Donor::inputDonorDetails()
{
    name = readPersonName("Enter Donor Name: ");
    age = readInteger("Enter Age (18-65): ", 18, 65);
    gender = readGender();
    bloodGroup = readBloodGroup("Enter Blood Group: ");
    phone = readPhone("Enter 10-digit Contact Number: ");
    city = readCity("Enter City: ");
    lastDonationDate = readDate("Enter Last Donation Date (DD-MM-YYYY): ");
    status = "ACTIVE";
}

void Donor::displayDonorDetails() const
{
    std::cout << "\n-----------------------------\n"
              << "Donor ID: " << id << "\nName: " << name
              << "\nAge: " << age << "\nGender: " << gender
              << "\nBlood Group: " << bloodGroup << "\nPhone: " << phone
              << "\nCity: " << city << "\nLast Donation Date: " << lastDonationDate
              << "\nStatus: " << status << "\n-----------------------------\n";
}
