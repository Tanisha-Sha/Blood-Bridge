#include "request.h"
#include "validation.h"
#include <iostream>

BloodRequest::BloodRequest() : requestId(0), unitsRequired(0), status("PENDING") {}

void BloodRequest::inputRequestDetails()
{
    patientName = readPersonName("Enter Patient Name: ");
    bloodGroup = readBloodGroup("Enter Required Blood Group: ");
    unitsRequired = readInteger("Enter Units Required (1-100): ", 1, 100);
    hospitalName = readHospitalName();
    city = readCity("Enter City: ");
    contact = readPhone("Enter 10-digit Contact Number: ");
    requestDate = readDate("Enter Request Date (DD-MM-YYYY): ");
    status = "PENDING";
}

void BloodRequest::displayRequestDetails() const
{
    std::cout << "\n-----------------------------\n"
              << "Request ID: " << requestId << "\nPatient: " << patientName
              << "\nBlood Group: " << bloodGroup << "\nUnits: " << unitsRequired
              << "\nHospital: " << hospitalName << "\nCity: " << city
              << "\nContact: " << contact << "\nRequest Date: " << requestDate
              << "\nStatus: " << status << "\n-----------------------------\n";
}
