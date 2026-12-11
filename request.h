#ifndef REQUEST_H
#define REQUEST_H
#include <string>

class BloodRequest {
public:
    int requestId, unitsRequired;
    std::string patientName, bloodGroup, hospitalName, city, contact, requestDate, status;

    BloodRequest();
    void inputRequestDetails();
    void displayRequestDetails() const;
};
#endif
