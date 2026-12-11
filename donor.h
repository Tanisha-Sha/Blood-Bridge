#ifndef DONOR_H
#define DONOR_H
#include <string>

class Donor {
public:
    int id;
    std::string name, gender, bloodGroup, phone, city, lastDonationDate, status;
    int age;

    Donor();
    void inputDonorDetails();
    void displayDonorDetails() const;
};
#endif
